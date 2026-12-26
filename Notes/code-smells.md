# Code smells

Code that gives the right result today but breaks quietly when something changes, or is harder
to read and change than it needs to be (unclean, or clever rather than simple), found by agents
(and people) outside the task at hand. A wrong result today is a bug: it goes in
[discovered-issues.md](discovered-issues.md) instead. Every agent may add to this file and mark
entries fixed, **only through the script**:

```bash
python .claude/skills/code-smells/smells.py list --status open           # what's known
python .claude/skills/code-smells/smells.py add --kind <kind> --title "..." --area <agent or area> \
    --where "<path:line>" --by <your name> --details "<the smell, why it's fragile, the fix>"
python .claude/skills/code-smells/smells.py update CS-007 --status fixed --commit <hash> --by <your name>
```

Kinds: `getattr-probe`, `two-shapes`, `untyped-param`, `swallowed-exception`, `string-for-name`,
`duplication`, `unclean-code`, `clever-not-simple`, `other`. The script locks the file, so several agents can write at the same time.
Don't edit entries with Edit/Write. The `code-smells` skill has the rules for when to add, fix or
close one.

## Open

### CS-004 · The stat block's ability sections (traits, actions, ...) are listed by field name in eight places
- **Status:** open
- **Kind:** duplication
- **Area:** combat-simulator
- **Where:** `engine/creatures/combatants.py:245`, `engine/creatures/monster_stat_text.py:121`, `combat/fight/monster_actions.py:33`, `combat/fight/monster_actions.py:220`, `combat/arena/arena.py:678`, `combat/ui/dialogs_mixin.py:626`, `sheets/creature_stat_blocks.py:315`, `combat/WildShape.py:51`
- **Effort:** medium
- **Criticality:** medium

What: ExtendedCombatantData's ability lists (traits, actions, bonus_actions, reactions, legendary_actions, lair_actions, mythic_actions) are written out as string tuples in each place that walks them: Combatants.__attrs_post_init__ (setattr None -> []), MonsterStatText.SPELLCASTING_SECTIONS, monster_actions.ACTION_SECTIONS and ABILITY_SECTIONS, arena._STAT_BLOCK_SECTIONS, dialogs_mixin._MONSTER_ABILITY_SECTIONS (with titles), CreatureStatBlocks (getattr(monster, attribute_name) over (name, label) pairs, also for the three damage_* lists at :292) and WildShape._STAT_BLOCK_KEYS. Some are deliberate subsets (the turn panel shows no traits; reach only reads attacks), but nothing says which are subsets and which are meant to be all of them.

Why fragile: add a section (a 'Villain Actions' list) or rename one, and every copy that should have it silently skips it: its abilities give no picker row, no reach, no spellcasting text, no info-panel section, no Wild Shape copy. The names are strings fed to getattr/char.get, so pyright and rename tools don't see them, and guard test G doesn't list a computed-name getattr.

Fix: one table next to ExtendedCombatantData, e.g. ABILITY_SECTIONS: tuple[tuple[str, str], ...] = (('traits', 'Traits'), ('actions', 'Actions'), ...) plus named subsets derived from it (ACTION_SECTIONS = sections minus traits/lair/mythic), and a method monster.ability_sections() -> list[tuple[str, list[MonsterAbility]]] that reads the fields directly. CreatureStatBlocks then loops `for label, entries in (("Vulnerabilities", monster.damage_vulnerabilities), ...)` with plain attribute reads instead of getattr by name.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-05 code-smell-hunter: WildShape._STAT_BLOCK_KEYS also mirrors the non-ability keys combatant_from_stat_block (combat/PlayerCombatant.py:75) copies (speeds, senses, ac_note, cr), so a new stat-block field must be added to both; and tools/monsters/generate_monster_cr_distributions.py:53 _ACTION_LIKE_FIELDS is another copy of the section names.
- 2026-12-13 main-session: Wild Shape's copy (_STAT_BLOCK_KEYS) gone: wild_shape and combatant_from_stat_block share new_combatant.stat_block_statistics (clean-code loose step 8). Seven copies left.
- 2026-12-13 main-session: combat/tools' copy (_ACTION_LIKE_FIELDS, read with getattr) is gone: monster_stats._action_like_abilities reads the action-like sections as fields, a subset pyright checks (clean-code Tools step 4). Six copies left.
- 2026-12-22 main-session: 2026-12-22 recheck: still open. arena.py's copy moved to combat/arena/reach.py:28 (_STAT_BLOCK_SECTIONS); others now at combatants.py:231, monster_stat_text.py:118, monster_actions.py:27 and :222, dialogs_mixin.py:629 (also read by player_view.py:271), creature_stat_blocks.py:324/:342.
- 2026-12-23 main session (Claude Opus 5.5): effort medium; criticality medium

### CS-006 · A logged event's action and value are untyped: each Action's payload shape lives only in its writer and in apply_replay_action
- **Status:** open
- **Kind:** untyped-param
- **Area:** combat-simulator
- **Where:** `combat/ui/logging_mixin.py:111`, `combat/ui/state.py:755`, `combat/fight/log.py:214`
- **Effort:** large
- **Criticality:** high

What: _log_event(text, ..., action=None, value=None) takes the Action and its payload untyped, and apply_replay_action(char, action: str, value) reads the payload back by literal keys per action (value["hp_delta"], value["temp_delta"], value["dmg"], value.get("knockout"), value["heal"], ...). The writers (combat/fight/damage.py:293, cascade.py:210, ...) build those dicts by hand. `action` is typed `str` on the reader although every writer passes the Action enum. The value is a dict for some actions, a name string for others (REGAIN_FEATURE_CHARGE gets the feature name).

Why fragile: these dicts are written into the player log on disk and replayed on every later run. Renaming or adding a key in one writer isn't seen by pyright; the replay then raises KeyError on the next start (for []) or silently drops the effect (for .get), far from the change, and old logs keep the old shape forever.

Fix: one small frozen record per action that carries data (DamageLogged(hp_delta, temp_delta, dmg, damage_type, knockout), Healed(heal), ...) with to_dict/from_dict, a typed `action: Action` and `value: LoggedValue | str | None` on _log_event, and apply_replay_action dispatching on the record type. The JSON stays the same, so old logs still load.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-05 code-smell-hunter: Also combat/fight/logger.py:17 (the Logger Protocol and LoggedLine type action: str | None, value: Any) and the payload readers in combat/fight/stats.py:81-125 and :204-228 (counted, newly_dead, source_name, dmg, heal, amount, condition, spell_name, each with an old-log non-dict branch).
- 2026-12-22 main-session: 2026-12-22 recheck: still open. apply_replay_action moved from combat/fight/log.py to combat/fight/replay.py:35 (still action: str, untyped value); _log_event now logging_mixin.py:115 and state.py:762.
- 2026-12-23 main session (Claude Opus 5.5): effort large; criticality high

### CS-008 · Six hand-written attrs-to-JSON codecs with different rules, and a field-name type table for modifiers
- **Status:** open
- **Kind:** duplication
- **Area:** character-engine-dev
- **Where:** `combat_effects/area.py:191`, `combat_effects/gates.py:234`, `combat_effects/modifiers.py:902`, `combat_effects/modifiers.py:859`, `combat_effects/triggers.py:258`, `combat_effects/combat_effect.py:844`, `engine/creatures/monster_abilities.py:162`
- **Effort:** large
- **Criticality:** high

What: each combat model class writes its own 'fields not at their default, enums as values' encoder: CombatArea.to_dict and _gate_to_dict turn a tuple into [item.value ...] (so a tuple of anything but enums breaks), modifier_to_dict also knows Dice, CombatTrigger.to_dict knows neither Dice nor nested records, CombatEffect._compact knows all of them, MonsterAbilities._plain knows MonsterCast. Exceptions are keyed by field-name strings (`field.name != "gives"`, `!= "event"`, `== "combat_effects"`, `== "cantrip"`). On the way back, modifier_from_dict validates through hand-written _PLAIN/_ENUMS/_ENUM_LISTS tables that map ~50 field names to types, a second copy of the attrs annotations (MonsterAbility.from_dict already uses typing.get_type_hints instead).

Why fragile: add a Dice field to CombatTrigger or a tuple-of-records field to CombatArea and to_dict writes an object json can't encode: the fight fails when it saves, not when the field is added. Add a field to any modifier and saving works, but loading a saved fight raises KeyError from `_PLAIN[name]` (not even the ValueError the function promises). No test checks _PLAIN against the modifier classes.

Fix: one shared encoder in one module (CombatEffect._compact's rules: Dice -> str, Enum -> value, tuple -> list, attrs record -> dict without defaults) with an `always=` set of field names to keep, used by all six; and decode modifiers from typing.get_type_hints(cls) the way MonsterAbility.from_dict does, deleting the three tables. A round-trip test over every class (to_dict then from_dict equals the original) catches the next field.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-07 main session: Lean logs phase 3 deleted MonsterAbility.to_dict/from_dict and MonsterAbilities._plain: five codecs left (CombatArea, gates, modifiers, CombatTrigger, CombatEffect).
- 2026-12-23 main session (Claude Opus 5.5): effort large; criticality high

### CS-020 · Spell cards recover a subclass's name by regex-parsing feature origin labels, with FeatureCards' private pattern
- **Status:** open
- **Kind:** string-for-name
- **Area:** character-engine-dev
- **Where:** `sheets/spell_cards.py:38`, `sheets/spell_cards.py:4`, `sheets/feature_cards.py:25`, `engine/records/grant_stamp.py:43`
- **Effort:** medium
- **Criticality:** low

What: _subclass_label finds 'Light Domain Cleric' by scanning the character's subclass features, matching each origin against FeatureCards._LEVEL_LABEL (imported across modules though private) and checking `match.group(1).endswith(class_name)`; failing that, it turns GrantStamp.granted_by (the class as text) back into a CharacterClass with try/except ValueError and builds '<subclass> <class>'. Feature cards use the same regex to rewrite origins (_label_for).

Why fragile: origin is the player-facing label (CLAUDE.md: a category, not data), but here it is the only source of the subclass's display name. Reword an origin ('Light Domain (Cleric) Level 3'), or give a subclass whose name doesn't end with the class name, and spell cards quietly fall back to the short name; the two cards for one subclass then disagree. A granted_by that isn't a class value is silently None.

Fix: give the subclass its display name as data (the subclass enum or the builder records 'Light Domain Cleric' once, e.g. a ClassLevels.subclass_label(character_class)) and read it in both card modules; GrantStamp.granted_by for a class grant can carry the CharacterClass. Then _LEVEL_LABEL is only FeatureCards' own label rewriting.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-05 character-engine-dev: marked in-progress
- 2026-12-05 character-engine-dev: marked open; Stopped: no structured subclass display name exists. 'Light Domain Cleric' is only in feature origin text and the names are irregular ('Path Of The Elements Barbarian', 'Aberrant Sorcerer' vs 'Lunar Sorcery Sorcerer', Monk Shadow shows 'Shadow Monk' in 2 builds and 'Warrior of Shadow Monk' in 1). Recording it needs ClassBuilder._grant_levels/Model/Grants.py (stamp) and a per-subclass label (ClassLevels or subclass builders), all outside this task's scope
- 2026-12-05 code-smell-hunter: Two more places make their own subclass display name: tools/scrapers/generate_class_handouts.py:947 and :1124 hand-write one per subclass ('Path of the Berserker', 'Way of the Kensei'), and the Character Creator derives one from the module stem (character_creator/ui.py:1839 strips the class prefix and a hard-coded 'PathOfThe'). A structured subclass label would serve all three (see CS-037, CS-041).
- 2026-12-22 main-session: 2026-12-22 recheck: still open. The private-import part is gone (the pattern is now the public LEVEL_LABEL in engine/features/feature_labels.py); spell_cards._subclass_label (sheets/spell_cards.py:39) still parses origin labels.
- 2026-12-23 main session (Claude Opus 5.5): effort medium; criticality low

### CS-029 · BuildSpec's expression fields are listed by hand in the loader and the codegen, two of the lists as attribute-name strings
- **Status:** open
- **Kind:** duplication
- **Area:** character-creator-gui
- **Where:** `character_creator/loader.py:123`, `character_creator/code_gen.py:220`, `character_creator/loader.py:304`, `character_creator/loader.py:334`
- **Effort:** small
- **Criticality:** medium

What: Loader._carry_unknown_imports and CodeGen._imports_source each build "every expression in the spec" with the same 15 hand-written lines (origin_feat_expr, armor_exprs, weapon_exprs, starter_args_extra, extra_starter_kwargs, species_params, the two level-param dicts, replace_spells_expr, items_expr, tool_proficiencies_expr). Loader._parse_starter_call then maps build keywords to spec fields through name tuples, `getattr(spec, "armor_exprs")` and `setattr(spec, "items_expr", ...)`.

Why fragile: add an expression field to BuildSpec (say `multiclass_exprs`) and update only one list: the codegen leaves out the import for a name only that field uses, or the loader drops the custom import line, and the generated build fails with NameError. Rename `items_expr` and the setattr silently creates a stray attribute on the dataclass; the loaded value never reaches the editor.

Fix: one method on BuildSpec, `def expressions(self) -> list[str]`, used by both; and plain assignments in the loader (`spec.items_expr = seg(node)` per keyword) so pyright checks the names.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-23 main session (Claude Opus 5.5): effort small; criticality medium

### CS-030 · The Creator builds a 'label + editor' parameter row in three places; the species copy lacks the enum-hint rule
- **Status:** open
- **Kind:** duplication
- **Area:** character-creator-gui
- **Where:** `character_creator/ui.py:1231`, `character_creator/ui.py:2001`, `character_creator/ui.py:1932`
- **Effort:** medium
- **Criticality:** medium

What: ClassPickerEditor._rebuild_params, the add_param_rows closure inside CreatorApp.rebuild_levels and CreatorApp.rebuild_species_params each write the same row: a QWidget with a 160px 'secondary' QLabel aligned top, then an editor chosen by the same rule (an enum_param_hints match on a STR/RAW annotation gives an EnumEditor, or an OptionalEditor of one when not required; else make_editor). rebuild_species_params skips the enum-hint branch.

Why fragile: a change to how a parameter's editor is chosen (a new hint, a new EditorKind special case) has to be made three times; it already differs, so a species builder parameter typed str that holds an enum gets a free-text box where the same parameter on a feat gets a dropdown. The closure inside rebuild_levels also makes that 164-line method harder to read.

Fix: one module function `param_row(name, annotation, required, context, enum_hints) -> tuple[QWidget, Editor]` used by all three, with rebuild_levels keeping only its caching and section logic.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-23 main session (Claude Opus 5.5): effort medium; criticality medium

### CS-031 · The Creator names ability-score modes, editor-row kinds and the six abilities with text copied across its modules
- **Status:** open
- **Kind:** string-for-name
- **Area:** character-creator-gui
- **Where:** `character_creator/ui.py:1501`, `character_creator/ui.py:2211`, `character_creator/ui.py:2344`, `character_creator/code_gen.py:13`, `character_creator/loader.py:264`, `character_creator/build_spec.py:31`, `character_creator/ui.py:65`, `character_creator/code_gen.py:107`
- **Effort:** medium
- **Criticality:** low

What: (1) BuildSpec.ability_score_mode is the text 'standard_array' / 'point_buy' / 'manual', compared by literal in Ui.to_spec and _update_point_buy_label, CodeGen (_ABILITIES_CLASS_BY_MODE and the comment branch) and set by Loader from the AbilityScores class name prefix. (2) The level editors are keyed by tuples whose first item is 'base', 'sub' or 'args' (rebuild_levels, to_spec, apply_spec); the comment on self.level_editors still lists only 'base'|'sub'. (3) The six lowercase ability names are written out in Ui.ABILITY_NAMES, CodeGen._starter_builder_source and BuildSpec's default dict.

Why fragile: a typo in any one literal ('point-buy', 'subclass') is a branch that never runs: point-buy validation silently stops, or a level choice is written into neither params dict and vanishes from the generated build. Nothing ties the three ability lists to Ability.

Fix: a small StrEnum for the mode (its member can carry the AbilityScores class name, replacing _ABILITIES_CLASS_BY_MODE and the loader's startswith chain) and one for the row kind (BASE, SUBCLASS, STARTER_ARGS); key abilities by Ability (or derive the names from `[a.name.lower() for a in Ability]` once in Model.py).

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-23 main session (Claude Opus 5.5): effort medium; criticality low

### CS-032 · The Creator infers skill pools, enum choices and granted spells by parsing content classes' source code
- **Status:** open
- **Kind:** clever-not-simple
- **Area:** character-creator-gui
- **Where:** `character_creator/registry.py:247`, `character_creator/registry.py:288`, `character_creator/registry.py:226`, `character_creator/registry.py:112`
- **Effort:** large
- **Criticality:** medium

What: Registry.skill_pool_hints reads a level class's source with inspect.getsource + ast, finds calls that pass self.<param>, resolves the called feature class, and treats every `Skill.X` written anywhere in that feature's source as the parameter's choice pool. enum_param_hints does the same to decide that a str-annotated parameter holds members of whatever enum class appears in the same call. granted_member_names collects `Spells.X` literals passed to add_spell/add_cantrip/FeatureSpell in a module and the feature modules it imports.

Why fragile: the hints follow how the content is written, not what it means. Move a feature's pool into a module constant (`POOL = [Skill.ARCANA, ...]`), build it from Lists or a table, mention a Skill in a description helper, or pass the spell through a local variable, and the Creator's defaults change (wrong default picks, an unrestricted skill dropdown, a duplicate default spell the sheet rejects) with no error. A reader of the content class can't tell that its exact source shape is load-bearing.

Fix: declare the facts where they live and read them: a skill choice field annotated like spell choices are (`Annotated[Skill, SkillPool(...)]`, read by resolve_annotation the way choice_list is), an enum-typed parameter instead of str (as CS-003 did for spells), and the spells a feature grants from Feature.granted_spells() on an instance. Then the three AST walkers go.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-23 main session (Claude Opus 5.5): effort large; criticality medium

### CS-033 · The Character Creator package is almost untyped (187 of 201 parameters bare), with types given in comments and a string-keyed context dict
- **Status:** open
- **Kind:** untyped-param
- **Area:** character-creator-gui
- **Where:** `character_creator/ui.py:1786`, `character_creator/ui.py:1360`, `character_creator/registry.py:35`, `character_creator/registry.py:618`, `character_creator/build_spec.py:19`, `character_creator/loader.py:224`, `character_creator/code_gen.py:78`
- **Effort:** large
- **Criticality:** medium

What: in Ui.py 107 of 111 parameters have no annotation, Loader.py 35 of 35, Registry.py 30 of 33, CodeGen.py 15 of 20. ClassInfo/SubclassInfo/SpeciesInfo/SkillsBlockInfo give their field types in trailing comments (`# dict[int, type]`); BuildSpec's fields are bare `dict`/`list` with the shape in a comment. The editor `context` is a plain dict passed through make_editor, _default_enum_expr and ClassPickerEditor with four string keys ('level', 'enum_used', 'preferred_skills', 'skill_pool'); preferred_skills is built as 'Skill.X' text and split back with rsplit('.') to get the member name.

Why fragile: pyright checks none of it, so renaming a ClassInfo field, passing a SubclassInfo where a ClassInfo is expected, or misspelling a context key ('skill_pools') is found only by clicking through the GUI. DI-144 (a display name passed where a registry key was wanted) is the kind of mix-up types catch.

Fix: annotate the package (the info classes as attrs/dataclasses with typed fields, BuildSpec with dict[int, dict[str, str]] and the like), and replace the context dict with a small dataclass `EditorContext(level: int, enum_used: set[str], preferred_skills: list[Skill], skill_pool: list[Skill] | None)` so preferred skills stay Skill members.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-23 main session (Claude Opus 5.5): effort large; criticality medium

### CS-034 · CreatorApp.to_spec both reads the widgets and validates the build, so the build checks exist only behind the window
- **Status:** open
- **Kind:** unclean-code
- **Area:** character-creator-gui
- **Where:** `character_creator/ui.py:2119`, `character_creator/ui.py:2222`
- **Effort:** medium
- **Criticality:** low

What: to_spec (152 lines) reads every widget into a BuildSpec and, interleaved with that, validates it: the standard-array and point-buy rules, the class skill count and duplicates, background skill count, a missing origin feat, required level parameters and required starter arguments (the last two re-walk the registry's level classes and signature_params). It returns (spec, problems).

Why it's a problem: the rules about a valid build live in a GUI method, so nothing else can run them: a loaded build (Loader -> BuildSpec -> CodeGen) or a round-trip test generates without them. The required-parameter check repeats the section walk rebuild_levels already does, with its own 'base'/'sub' selection, so a change to which levels apply must be made twice.

Fix: `to_spec()` only reads widgets; a plain `validate(spec: BuildSpec, registry: Registry) -> list[str]` in Model.py or CodeGen.py holds the checks, and on_generate/on_preview call both. The validation can then be unit-tested without Qt.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-23 main session (Claude Opus 5.5): effort medium; criticality low

### CS-035 · Loading a build sets each editor without the lossless check, so values an editor can't show are silently replaced
- **Status:** open
- **Kind:** other
- **Area:** character-creator-gui
- **Where:** `character_creator/ui.py:2052`, `character_creator/ui.py:1950`, `character_creator/ui.py:823`, `character_creator/ui.py:907`, `character_creator/ui.py:690`
- **Effort:** small
- **Criticality:** high

What: _lossless_set (set_expr, then check get_expr gives the same value back, else raise) exists, but only ExprListEditor and TupleEditor use it; ClassPickerEditor keeps unparseable text as raw code. The level rows (`editor.set_expr(self._level_cache[key])`), the species rows and the starter-argument rows call set_expr directly. There, SkillListEditor.set_expr ignores anything that isn't a literal list of attributes, AbilityBonusListEditor.set_expr swallows a SyntaxError and shows no rows, and IntEditor clamps to its range.

Why fragile: a hand-written build that passes a skill list or bonuses through a name (`skills=MY_SKILLS`), or any value one of these editors can't represent, loads without a warning and is then regenerated with the editor's default or empty value. The user sees a normal-looking form; the change shows up only in a diff of the generated file.

Fix: one place that sets a loaded value: `_set_loaded(editor, expr)` tries _lossless_set and, on ValueError, swaps in a RawEditor holding the text (or adds a load warning), used by the level, species and starter-argument rows.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-23 main session (Claude Opus 5.5): effort small; criticality high

### CS-040 · The spell converter's import table maps ~80 class names to modules by hand; a class missing from it gets no import
- **Status:** open
- **Kind:** string-for-name
- **Area:** character-engine-dev
- **Where:** `tools/spell_class_converter.py:85`, `tools/spell_class_converter.py:537`, `tools/spell_class_converter.py:590`
- **Effort:** medium
- **Criticality:** low

What: _IMPORTS is a hand-written {class name: module} table of everything generated spell code may name (enums, SpellFields, the combat model, every CombatModifiers class). _names_used keeps only names found in that table, and module_with writes imports for those alone. source_of meanwhile writes each value as `type(value).__name__(...)`, so it knows each class's real module (`type(value).__module__`) when it writes the call.

Why fragile: add a modifier class to combat_effects/modifiers.py and give it to a spell's combat effects: the converter writes the call but no import. The new module imports (the name is used only inside combat_effects()), so the failure shows as the converter's generic 'the classes don't import'/'combat_effects differ' and all files are rolled back, or, for a hand-run `module_with` with no classes, as a NameError later. Move a class to another module and the table keeps pointing at the old one. The 'Resistance' modifier vs the Resistance cantrip collision is handled by a comment.

Fix: have source_of record `type(value).__module__` for each class it writes (return the names with the text, or fill a set passed in), and build _IMPORTS for the remaining hand-written names from the modules themselves (every public class of combat_effects.modifiers, ...), like the Creator's name_to_import does; a test can check every name used in SpellClasses resolves.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-23 main session (Claude Opus 5.5): effort medium; criticality low

### CS-045 · What each logged event adds to a combatant's stats is written three times: live, on replay, and for lifetime stats; they already disagree
- **Status:** open
- **Kind:** duplication
- **Area:** combat-simulator
- **Where:** `combat/fight/damage.py:120`, `combat/fight/conditions.py:56`, `combat/fight/resources.py:155`, `combat/fight/health.py:64`, `combat/fight/log.py:214`, `combat/fight/stats.py:157`
- **Effort:** large
- **Criticality:** high

What: the fight counts stats as it goes (take_damage writes damage_taken/damage_dealt/times_downed/knockouts into char["stats"], conditions.py conditions_given/received, resources.count_feature_use features_enabled, health.py healing). log.apply_replay_action counts the same things again from a logged (action, value) when a player log is replayed, and stats.compute_player_log_stats counts them a third time for the lifetime tabs and the report. Only the source side is shared (credit_source). Each copy also handles the old-log value shapes on its own.

They have drifted already: compute_player_log_stats has no Action.ENABLE_FEATURE branch, so lifetime features_enabled / features_enabled_by_name are always 0 (nothing shows them yet); for an old log's bare-int ADD_TEMP_HP, compute_player_log_stats counts temp_hp_received and apply_replay_action doesn't; deaths are counted from death_saves_fail reaching 3 on replay but from death_save_fail_kills(value) in the lifetime stats. stats.py's docstring still points at "logging_mixin.py's _apply_replay_action", which moved to combat/fight/log.py.

Why fragile: a stat rule change (damage soaked by Temporary Hit Points not counted, a new stat, a new Action) has to be made in three places in three styles; the one missed shows a different number in the encounter tab, the reopened fight and the lifetime tab, with no test comparing them.

Fix: one function in stats.py, count_event(stats_of: Callable[[str], dict], character: str | None, action: Action, value) that applies a logged event's target and source stats (credit_source folded in). compute_player_log_stats and apply_replay_action call it for every event; the live writers stop touching "stats" and the window logger calls count_event for each line it logs (the line carries the same action and value). Then the three numbers agree by construction; a test can replay a recorded fight and compare.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-22 main-session: 2026-12-22 recheck: still open. The replay copy is now combat/fight/replay.py:35; stats.py still has no ENABLE_FEATURE branch, and its docstring (stats.py:160) still points at logging_mixin's _apply_replay_action.
- 2026-12-23 main session (Claude Opus 5.5): effort large; criticality high

### CS-049 · Trigger records type their payloads `object`: HitFiring.outcome beside its own Outcome union, TriggerRow.option, PendingAttack.rider and .step
- **Status:** open
- **Kind:** untyped-param
- **Area:** combat-simulator
- **Where:** `combat/lasting_effects/triggers.py:386`, `combat/lasting_effects/triggers.py:337`, `combat/lasting_effects/triggers.py:312`, `combat/lasting_effects/triggers.py:316`, `combat/fight/trigger_rows.py:20`, `combat/ui/damage_mixin.py:427`
- **Effort:** medium
- **Criticality:** medium

What: HitFiring.outcome is `object` though the same file defines Outcome (the union of eight outcome classes) a few hundred lines down; HitFiring.question then isinstance-checks each event's outcome class, including DropOutcome and ComingDamage, which aren't in Outcome. TriggerRow.option is always an EffectOption (effect_options.triggered_rows builds every TriggerRow), PendingAttack.rider is a CustomEffect and PendingAttack.step a Step, all typed `object` because combat/lasting_effects can't import combat/Fight. Readers do `row.option if isinstance(row.option, EffectOption) else None` and `if isinstance(attack.rider, CustomEffect)`.

Why fragile: anything else is silently treated as 'no option' / 'no rider': pass the firing's row or a logged dict by mistake and the free casting isn't preferred, or a monster button's Prone never lands, with no error. Renaming EffectOption.spell_name or CustomEffect fields isn't checked at the sites that read them through the isinstance.

Fix: (1) HitFiring.outcome: Outcome | DropOutcome | ComingDamage | None (or add the two to Outcome); (2) PendingAttack is only used by the combat window: move it out of combat/lasting_effects (to combat/fight beside Step) and type rider: CustomEffect | None, step: Step | None; (3) TriggerRow.option: the picker's row could wrap the trigger row instead (a Fight-side record holding TriggerRow plus EffectOption), or EffectOption/CustomEffect move to a records module triggers.py may import. Not `if TYPE_CHECKING:` (tests/codebase/test_layering.py forbids it).

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-09 claude: part (1) done in clean-code plan Effects Step 4: HitFiring.outcome is a required TriggerOutcome (the base of all ten outcome records); PendingAttack and TriggerRow.option remain (Step 5)
- 2026-12-14 main-session: Location moved (clean-code Picker step 1): combat/fight/trigger_rows.py:20 is now combat/fight/picker/trigger_rows.py:191 (option_of's isinstance).
- 2026-12-22 main-session: 2026-12-22 recheck: still open. PendingAttack (step/rider: object) and TriggerRow.option: object moved to combat/lasting_effects/firings.py:55-71 and :100.
- 2026-12-23 main session (Claude Opus 5.5): effort medium; criticality medium

### CS-054 · Walking a log's rounds in order is re-implemented in five places, each re-deciding what to do with an old log's plain-text events
- **Status:** open
- **Kind:** duplication
- **Area:** combat-simulator
- **Where:** `combat/fight/stats.py:169`, `combat/fight/log.py:189`, `combat/ui/logging_mixin.py:421`, `combat/ui/log_feed.py:30`, `combat/fight/public_log.py:170`, `combat/Summons.py:235`, `combat/PlayerLog.py:80`
- **Effort:** medium
- **Criticality:** medium

What: PlayerLog.is_round_key exists, but stats.compute_player_log_stats, log.replay_player_log and logging_mixin each inline the same `k.startswith("round_") and k.split("_", 1)[1].isdigit()` and sort by `int(k.split("_", 1)[1])`; log_feed and public_log rebuild the sorted numbers and re-index data[f"round_{number}"]; Summons.dismissed walks the keys unsorted. Each then filters events itself: `isinstance(entry, dict) and "action" in entry`, EncounterLogs.event_text(event) for an old log's bare string, `isinstance(event, dict) and event.get(PUBLIC_KEY)`.

Why fragile: a change to how rounds are stored (a between-encounters key, a 'round_0' for pre-combat, events moved under a "rounds" list) or to the old-text case has to be made in each copy; the one missed silently drops a round or an event from the stats, the replay or the player link. A reader sees five slightly different loops and can't tell whether the differences (sorted or not, text events skipped or shown) are meant.

Fix: one generator in combat/PlayerLog.py, rounds(data) -> Iterator[tuple[int, list[LogEvent]]] in order, with old plain-text lines turned into {"text": line} once there (so every event is a dict); and events(data) for the flat walk. The five callers loop over it and keep only their own filter (has an action, is public).

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-13 main-session: combat/logs and summoning done in 19562b50: player_log.rounds(data) gives Round records in order, read by round_events, has_round_events and summoning.dismissed. Fight/stats.py, Fight/log.py, Fight/public_log.py, logging_mixin and log_feed still walk the keys themselves: their own areas.
- 2026-12-22 main-session: 2026-12-22 recheck: still open. is_round_key now combat/logs/player_log.py:96; the inline copies are at combat/fight/log.py:215, combat/fight/stats.py:173, combat/ui/logging_mixin.py:433; log_feed.py:30 still rebuilds the sorted numbers.
- 2026-12-23 main session (Claude Opus 5.5): effort medium; criticality medium

### CS-055 · generate_monsters.py writes text fields into generated code inside hand-typed quotes instead of repr()
- **Status:** open
- **Kind:** other
- **Area:** combat-simulator
- **Where:** `tools/monsters/generate_monsters.py:154`, `tools/monsters/generate_monsters.py:162`, `tools/monsters/generate_monsters.py:167`, `tools/monsters/generate_monsters.py:178`
- **Effort:** small
- **Criticality:** medium

What: generate_monster_class builds each class's source with an f-string. Some text fields go through !r (monster_type_note, description, speed_special_rules), but combatant_type, cr, ac_note, hp_formula, senses and languages are pasted between literal double quotes: `senses="{monster.get('senses', '')}"`. No value in today's monsters_raw.json has a quote or a backslash (checked), so the output is right today.

Why fragile: the next scrape that brings a `"` (a quoted alias in languages, an ac_note like 'natural armor, "Shield"') makes every generated CR_*/monsters.py fail to import, and a backslash is silently read as an escape (\n in a sense becomes a newline). The failure shows up in an unrelated import, and the mix of !r and hand quotes makes it look deliberate.

Fix: use !r for every text field (`combatant_type={monster.get('name', '')!r}`, and the same for cr, ac_note, hp_formula, senses, languages); the generated files stay byte-identical for today's data apart from quote style where a value has an apostrophe, which a regenerate shows.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-13 main-session: Left open by the clean-code Tools area (closed 2026-12-13): it waits for DI-156, since fixing the quoting means regenerating, and today's generator doesn't reproduce the committed CR_*/monsters.py. The hand-quoted fields are still in generate_monster_class's f-string (combatant_type, cr, ac_note, hp_formula, senses, languages).
- 2026-12-23 main session (Claude Opus 5.5): effort small; criticality medium

### CS-064 · MonsterType and CreatureType are two copies of the Monster Manual's creature types
- **Status:** open
- **Kind:** duplication
- **Area:** character-engine-dev
- **Where:** `engine/creatures/combatants.py:37`, `combat_effects/gates.py:34`, `combat/fight/gates.py:45`
- **Effort:** medium
- **Criticality:** low

What: engine/creatures/combatants.py's MonsterType (str, Enum) and combat_effects/gates.py's CreatureType (StrEnum) list the same 14 creature types with the same values; CreatureType's docstring says CombatGates can't import Combatants. gates.creature_type_of converts one into the other by value (CreatureType(monster_type.value)).

Why fragile: adding a type to one and not the other (a 2014-only type, a homebrew one) makes creature_type_of raise ValueError for every monster of that type, at the first save gate checked against it. P13: one rule, one place.

Fix: one enum in the lower layer (CreatureType in model/content, or core/definitions beside CreatureSize); ExtendedCombatantData.monster_type typed with it and MonsterType deleted (generate_monsters.py writes MonsterType.X into generated CR_*/monsters.py, so regenerate or keep MonsterType as an alias there); creature_type_of then reads the field directly.

**History**
- 2026-12-15 main-session: found
- 2026-12-23 main session (Claude Opus 5.5): effort medium; criticality low

### CS-065 · Each condition's rule is written twice: ConditionRule's glossary text and CONDITION_RULES' modifiers and Notes
- **Status:** open
- **Kind:** duplication
- **Area:** combat-simulator
- **Where:** `combat/definitions.py:80`, `combat_effects/rules_conditions.py:40`
- **Effort:** medium
- **Criticality:** low

ConditionRule (combat/definitions.py) stores each condition's Rules Glossary heading and text for the combat UI to show; CONDITION_RULES (rules_conditions.py) states the same rules as modifiers, with Note sentences that rephrase the glossary text (Blinded's 'Can't See', Charmed's two paragraphs). When an errata or a fix changes one, nothing makes the other follow: the dialog can show a rule the fight no longer applies. Fix: keep the glossary text with the condition's data (e.g. a heading and text on each CONDITION_RULES entry, or read from SourceTexts/RulesGlossary/Conditions/), and have ConditionRule's users read it from there. Found while preparing Notes/done/folder-structure-plan.md Step 4, which only moves.

**History**
- 2026-12-20 main-session: found
- 2026-12-22 main-session: 2026-12-22 recheck: still open. combat/definitions.py is gone; ConditionRule now lives at combat/statuses.py:23.
- 2026-12-23 main session (Claude Opus 5.5): effort medium; criticality low

### CS-067 · A combatant's active_spells entries are untyped dicts read with .get()
- **Status:** open
- **Kind:** two-shapes
- **Area:** combat-simulator
- **Where:** `combat/fight/cascade.py:424`, `combat/arena/lasting.py:73`
- **Effort:** small
- **Criticality:** medium

char.get('active_spells') or [] and e.get('concentration') read a list of plain dicts with no TypedDict, so a missing or misspelled key reads as None or False instead of failing (P4, P8). The summon-framework plan's S4.4 would add a 'summoned' key to the same dicts. Fix: an ActiveSpell TypedDict (as combat/fight/combatant.py does for other state) with required keys read with [], and S4.4 adds summoned as a field of it.

**History**
- 2026-12-23 main session (Claude Opus 5.5): found
- 2026-12-23 main session (Claude Opus 5.5): effort small; criticality medium

### CS-068 · The 'max HP 0 = Hit Points not set yet' rule is written out three times
- **Status:** open
- **Kind:** duplication
- **Area:** combat-simulator
- **Where:** `combat/fight/health.py:27`, `combat/lasting_effects/triggers.py:149`, `combat/ui/turns_mixin.py:406`
- **Effort:** small
- **Criticality:** low

A summon whose stat block leaves its HP to the spell (max HP 0) is tested as char.get('max_hp', 1) <= 0 in death_state, as char['max_hp'] <= 0 in triggers.py, and in TurnsMixin._hp_not_set. Change one (e.g. treat None as unset) and the others drift. Fix: one hit_points_unset(char) in combat/lasting_effects (below both), called by all three; the simulator's setup will need it too to refuse such a combatant.

**History**
- 2026-12-25 main-session: found

### CS-069 · combatant_from_character hands out a non-caster's own slot table, so a fight could write into the Character
- **Status:** open
- **Kind:** other
- **Area:** combat-simulator
- **Where:** `combat/fight/new_combatant.py:182`
- **Effort:** small
- **Criticality:** low

For a character without spellcasting, character.spell_slots returns the sheet's stored fixed_spell_slots dict itself, and combatant_from_character puts it in the dict as is. A write into char['spell_slots'] would change the Character and every later dict made from it (P16: readers don't change state). The window is safe only because log._join replaces the table with slots_by_level; the simulator copies it the same way (combat/simulation/setup.py). No core path writes into an empty table today. Fix: combatant_from_character copies both tables (dict(...)), or Spellcasting.spell_slots returns a copy.

**History**
- 2026-12-25 code-reviewer: found
- 2026-12-26 main-session: The monster path has it too: combatant_from_stat_block puts combatant.spell_slots (the stat block's own dict) in char['spell_slots'] (combat/fight/new_combatant.py:102), so spend_slot writes into the stat block. Copy it with dict(...) there as well.

### CS-070 · Every combatant builder's caller sets char['stats'] = _default_stats(), a private name imported across modules
- **Status:** open
- **Kind:** duplication
- **Area:** combat-simulator
- **Where:** `combat/fight/stats.py:49`, `combat/ui/app.py:199`, `combat/fight/rebuild.py:141`, `combat/simulation/setup.py`
- **Effort:** small
- **Criticality:** low

combatant_from_character and combatant_from_stat_block leave 'stats' out, so the window, rebuild.py and the simulator each add it by importing the underscore-private _default_stats. A new caller that forgets gets a dict without stats. Fix: a public new_stats() in stats.py, or better the builders give a new combatant its stats, and the callers stop setting it.

**History**
- 2026-12-25 code-reviewer: found

### CS-071 · Which party allies take part is filtered in two places; a monster line's name is written out three times
- **Status:** open
- **Kind:** duplication
- **Area:** combat-simulator
- **Where:** `combat/encounters/scenario.py:95`, `combat/simulation/setup.py`, `combat/encounters/config.py`
- **Effort:** small
- **Criticality:** low

CombatScenario.build_party_allies and the simulator's fresh_combatants both build each party ally spec and keep those whose name is taking part (zip(spec.build(), spec.names()) if name in ...). And line.name or line.monster.__name__ is in CombatantSpec.names, CombatantSpec.summary and setup.py's line_name. Fix: a public party_allies_named(specs, names) in combat/encounters/ that both call, and a CombatantSpec.line_name property.

**History**
- 2026-12-25 code-reviewer: found

### CS-072 · Instant Death ends summons and Concentration by hand, not through end_with_death
- **Status:** open
- **Kind:** duplication
- **Area:** combat-simulator
- **Where:** `combat/fight/damage.py:565`
- **Effort:** small
- **Criticality:** low

die_outright calls summons_die_with itself, and the knockout branch (damage.py:256-258) ends Concentration, while death_saves.py's end_with_death is what death ends everywhere else. A change to end_with_death (another effect ending on death) would miss Instant Death. Switching changes the log order (summons first today), so it's its own commit, with the recorded-calls probe.

**History**
- 2026-12-25 code-reviewer: found

### CS-073 · The same-side test on_party_side(a) == on_party_side(b) is written in four places
- **Status:** open
- **Kind:** duplication
- **Area:** combat-simulator
- **Where:** `combat/fight/auras.py:50`, `combat/fight/roll_plans.py:365`, `combat/simulation/tactics.py`
- **Effort:** small
- **Criticality:** low

auras.py's private _allies, inline in roll_plans.py, and twice in the simulator's tactics (heal_dying_ally, weakest_enemy). A public same_side(a, b) in combat/lasting_effects/sides.py, used by all of them, keeps the rule in one place (its own commit).

**History**
- 2026-12-25 code-reviewer: found

### CS-074 · DamageSettings.players_roll_concentration is its only defaulted field: the window's behaviour rests on leaving it out
- **Status:** open
- **Kind:** other
- **Area:** combat-simulator
- **Where:** `combat/fight/damage.py:312`, `combat/ui/window_apply_hooks.py:54`
- **Effort:** small
- **Criticality:** low

Added with the simulator's player Concentration saves while combat/ui/ was out of scope. Every other DamageSettings field must be given; this one defaults to False, so a new headless caller that forgets it silently leaves a player's save owed on the card. Fix: have window_apply_hooks.damage_settings() pass players_roll_concentration=False and drop the default.

**History**
- 2026-12-25 main-session: found

### CS-075 · Melee or ranged sits in two AttackOutcome fields: kind (the window's monster button) and delivery (the core)
- **Status:** open
- **Kind:** two-shapes
- **Area:** combat-simulator
- **Where:** `combat/ui/turn_panel_mixin.py:423`, `combat/fight/picked.py:47`
- **Effort:** small
- **Criticality:** low

The window's monster action button builds AttackOutcome(kind=action.attack_kind), putting MELEE or RANGED in kind. The core's attack_made_with leaves kind None for a monster row and puts MELEE or RANGED in delivery. kind_fits gives the same answer either way today, but one fact has two homes, so a new reader of kind or delivery will miss half the cases. Fix: have the button pass delivery=action.attack_kind and leave kind None, like the core.

**History**
- 2026-12-26 main-session: found

### CS-076 · Four fight-core checks spell out "Concentrating" in a conditions list instead of asking is_concentrating
- **Status:** open
- **Kind:** string-for-name
- **Area:** combat-simulator
- **Where:** `combat/fight/cascade.py:108`, `combat/fight/damage.py:256`, `combat/fight/death_saves.py:93`, `combat/fight/concentration_saves.py:86`
- **Effort:** small
- **Criticality:** low

cascade.py has is_concentrating(char) (CombatStatus.CONCENTRATING.value in its conditions), which clear_concentration_if_unused, hold_concentration and remove_from_fight use. These four still test the literal "Concentrating" against char.get("conditions", []) themselves, so renaming the status or changing how it is stored leaves them behind silently. Fix: ask is_concentrating(char) in each (concentration_saves.py keeps its .remove).

**History**
- 2026-12-26 code-reviewer: found

## Fixed

### CS-001 · CombatEffect's _is_rules_condition duplicates modifiers.py's rules_condition
- **Status:** fixed · 2026-11-21 · uncommitted
- **Kind:** duplication
- **Area:** combat-simulator
- **Where:** `combat_effects/combat_effect.py:93 _is_rules_condition`, `combat/lasting_effects/modifiers.py:62 rules_condition`

Found in review of plan step 3.3. CombatCondition refuses modifiers on a rules condition and needs the same name rule the simulator uses, but Model can't import combat, so the rule is written twice. If one changes (e.g. how a longer name is matched), the two disagree. Fix: move rules_condition into combat_effects/rules_conditions.py (beside CONDITION_RULES) and have both import it; that touches RulesConditions.py, which was off-limits for 3.3.

**History**
- 2026-11-10 combat-simulator: found
- 2026-11-21 main session (Claude Opus 5.5): marked fixed; rules_condition moved to combat_effects/rules_conditions.py; CombatCondition uses it and combat/lasting_effects/modifiers.py re-exports it, so existing imports still work
- 2026-12-05 main session (Claude Opus 5.5): moved here from DI-072

### CS-002 · Feature hooks get None where a CharacterView is declared
- **Status:** fixed · 2026-12-04 · uncommitted
- **Kind:** two-shapes
- **Area:** combat-simulator
- **Where:** `combat/lasting_effects/always_on.py:79`, `combat/fight/attack_action.py:29`, `combat/fight/auras.py:72`

combat_modifiers, attacks_per_attack_action and aura (engine/features/feature.py) are typed to take a CharacterView, but the combat code passes char.get('_stat_block'), which is None for a combatant with features and no sheet (tests build those; in the app only players have _feature_objects, always with a Character sheet). The old getattr probes hid this from pyright; Phase 1.1 of Notes/active/getattr-cleanup-plan.md made the calls plain and pyright now reports 3 reportArgumentType errors. Fragile because a feature override that reads its character crashes on None with no type warning. Fix options: hooks take CharacterView | None; or features_of yields (sheet, features) and skips hooks without a sheet, with the tests giving their fakes a sheet.

**History**
- 2026-12-02 claude-main-session: found
- 2026-12-02 claude-main-session: marked in-progress; In getattr-cleanup-plan.md, phase 2 (step 2.6)
- 2026-12-04 claude-main-session: marked fixed; Q7 as suggested: combat_modifiers, attacks_per_attack_action and aura take CharacterView | None on Feature and its 23 overrides; Aura of Protection gives no aura without a sheet. Pyright: the 3 errors are gone (getattr-cleanup-plan R5)
- 2026-12-05 main session (Claude Opus 5.5): moved here from DI-133

### CS-003 · Feat spell choices typed str instead of the spell enums they allow
- **Status:** fixed · 2026-12-04 · uncommitted
- **Kind:** string-for-name
- **Area:** character-engine-dev
- **Where:** `content/feats/origin_feats.py:330`, `content/feats/general_feats.py:3500`, `content/feats/epic_boons.py:402`

Feats that let a player choose a spell (Magic Initiate and its per-class subclasses, Aberrant Dragonmark-style feats, Epic Boon of Spell Recall, ...) take spell: str / cantrip_1: str and check or convert by hand (_resolve_spell_enum, 'in list(Enum)'). Fragile: pyright can't check a build's pick, and the Character Creator shows a free-text box (EditorKind.STR). Fix, as done for Fey Touched and Shadow Touched (getattr-cleanup-plan R3): type the parameter as the StrEnum(s) it allows (a module alias like FeyTouchedSpell = DivinationLevel1Spells | EnchantmentLevel1Spells), check with isinstance, and the creator offers a dropdown. Check each feat's builds still pass enum members first.

**History**
- 2026-12-02 claude-main-session: found
- 2026-12-02 claude-main-session: marked in-progress; In getattr-cleanup-plan.md, phase 3 (step 3.4)
- 2026-12-04 claude-main-session: marked fixed; Every feat spell choice is an Annotated[SpellPick, LIST] checked with LIST.pick() (spell-identity-plan steps 4-6). Magic Connoisseur, the last one typed str, now picks from (CLERIC | DRUID | WIZARD)[1] and [2].
- 2026-12-05 main session (Claude Opus 5.5): moved here from DI-135

### CS-005 · Roll mode is the text 'Neutral'/'Advantage'/'Disadvantage' across the combat code, not DiceRollCondition
- **Status:** fixed · 2026-12-05 · uncommitted
- **Kind:** string-for-name
- **Area:** combat-simulator
- **Where:** `combat/ui/rolls_mixin.py:13`, `combat/fight/saves.py:389`, `combat/fight/saves.py:50`, `combat/ui/use_cast/form.py:255`, `combat/ui/use_cast/dialog.py:697`, `combat/ui/window_mixin.py:521`, `combat/ui/cards_mixin.py:352`

What: a d20 mode travels as a bare string: RollPlan.mode and FormValues.mode are `str = "Neutral"`, saves.ROLL_MODES is a tuple of the three words, the window's combo box adds them by text, and readers compare `mode == "Advantage"`, `plan.mode != "Neutral"` (about 15 sites in combat/ui and combat/fight). core.definitions.DiceRollCondition already has exactly these three values (and the model's RollMode enum says the same thing for modifiers).

Why fragile: a typo or a changed label ('Adv.', 'advantage') is never reported: saves._roll_d20 falls through to `first`, so Advantage silently becomes a straight roll, and rolls_mixin._roll_d20 treats anything not 'Neutral' or 'Advantage' as Disadvantage. Renaming the combo's display text would change the rules.

Fix: type mode as DiceRollCondition everywhere (RollPlan.mode, FormValues.mode, _roll_d20(mode: DiceRollCondition)); the combo stores the enum as item data (addItem(c.value, c)) and reads currentData(); comparisons become `is DiceRollCondition.ADVANTAGE`. It's a str enum, so the log text and labels stay the same.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-05 combat-simulator: marked in-progress
- 2026-12-05 combat-simulator: marked fixed; Roll modes are DiceRollCondition throughout (combat/lasting_effects/roll_modes.py: ROLL_MODES, mode_of, saved_mode, combine_modes); combo boxes hold the enum as item data (CombatUIQt/roll_mode_box.py); repeat-save records stay text, read via saved_mode

### CS-007 · FeatureUses' rest cadence is free text ('long rest', 'short or long rest') that the code parses and matches back
- **Status:** fixed · 2026-12-05 · uncommitted
- **Kind:** string-for-name
- **Area:** character-engine-dev
- **Where:** `engine/features/feature.py:45`, `engine/features/feature.py:175`, `combat/fight/rests.py:38`, `combat/ui/rest.py:115`

What: FeatureUses.regain_all_on is display text ('long rest' 211 times, 'short or long rest' 40, also '1d4 long rests', 'Wild Shape use') and regain_x_on is (count, text). regained_on_from_uses turns the text into a RegainedOn by substring search ('short' in cadence -> SHORT_REST, 'initiative' -> INITIATIVE_ROLL), and the combat UI's short rest matches regain_x_on[1] against the log note it happens to write: rests.regain_feature_uses(..., rest="short rest") compares `partial[1] == rest`, with rest.py passing note="short rest".

Why fragile: the card label is also the rule. Write regain_x_on=(1, "Short Rest") or (1, "short rest or when you roll Initiative") and the short rest quietly gives back every use instead of one; a label like 'a Short Rest (not a Long one)' parses as SHORT_OR_LONG_REST. Changing the log note's wording changes which features regain. Nothing reports any of it.

Fix: give FeatureUses a RegainedOn (regain_all_on: RegainedOn | None, regain_x_on: tuple[int, RegainedOn] | None) plus an optional free-text label for the odd cadences ('1d4 long rests'), render the card text from the enum, and have regain_feature_uses compare RegainedOn values instead of the note text. regained_on_from_uses then disappears.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-05 character-engine-dev: marked in-progress
- 2026-12-05 character-engine-dev: marked fixed; FeatureUses takes regain_all: RegainedOn, regain_some: (int, RegainedOn), cadence_label for odd text; regain_all_on/regain_x_on are now derived card-text properties for Presentation; regained_on_from_uses removed; rests compare RegainedOn; 115 content files converted by script

### CS-009 · Weapons and armor build themselves before Item.__init__ runs, then pass their own fields back to it
- **Status:** fixed · 2026-12-05 · uncommitted
- **Kind:** unclean-code
- **Area:** equipment-inventory
- **Where:** `engine/items/weapon.py:68`, `engine/items/armor.py:46`, `engine/items/item.py:56`, `engine/items/item.py:76`

What: AbstractWeapon.__init__ and AbstractArmor.__init__ each set seven Item defaults themselves (description_text, weight, value, is_homebrew = False, rarity, requires_attunement, character_improvements), run base_stats() and the item improvements, and only then call Item.__init__ with self.name, self.weight, self.value, ..., which assigns them all again and runs Feature.__init__. Item.__init__ only declares character_improvements (annotation, no value) because the subclasses need it before Item.__init__ exists, so add_character_improvement raises AttributeError on a plain Item. Item's own default is is_homebrew=True while the weapon/armor default is False.

Why fragile: the init order is backwards. Anything Feature.__init__ or Item.__init__ starts setting (a new default, `self.dice = []`, a normalized name) silently overwrites what base_stats() or an ItemImprovement (Reskin, SetItemName) already set, and a new Item field has to be added in three places with the same default or weapons and armor disagree with other items. A reader can't tell which of the two assignments wins.

Fix: Item.__init__ first with the defaults (including character_improvements = []), then base_stats(), then the improvements, then the derived slots: `super().__init__(name=type(self).__name__, category=...)`, `self.base_stats()`, apply improvements, set self.slots. The duplicated default blocks in Weapon and Armor go away.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-05 equipment-inventory: marked in-progress
- 2026-12-05 equipment-inventory: marked fixed; Item.__init__ now runs first in AbstractWeapon/AbstractArmor (owns character_improvements=[] and all item defaults, is_homebrew=False passed), then base_stats(), improvements, then self.slots; duplicated default blocks removed; Item.apply applies character_improvements then improvements (same order as before).

### CS-010 · ItemImprovement.apply(item) is untyped, so its subclasses write attributes pyright can't check
- **Status:** fixed · 2026-12-05 · uncommitted
- **Kind:** untyped-param
- **Area:** equipment-inventory
- **Where:** `engine/features/improvements.py:786`, `engine/features/improvements.py:806`, `engine/features/improvements.py:857`

What: the base `def apply(self, item, /) -> None` leaves item bare, and SetItemName, AddItemDescription, SetItemDescription, SetItemValue, SetItemHomebrew and Reskin assign item.name, item.description_text, item.value, item.is_homebrew on it. The base docstring lists the attribute names it relies on as text. (The engine-simplification plan's step 15 named this override mismatch; the base is still untyped.)

Why fragile: an assignment through an untyped parameter is worse than a read: a typo (`item.descripton_text = ...`) or a rename of description_text on Item creates a new attribute silently, and the card keeps the old text. Nothing fails.

Fix: type it. engine/items/item.py already imports Improvements, so use a small Protocol in Improvements.py (class Improvable(Protocol): name: str; description_text: str; value: float | None; is_homebrew: bool) for the base and these six, or a TYPE_CHECKING import of Item; WeaponImprovement/ArmorImprovement keep their narrower AbstractWeapon/AbstractArmor.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-05 equipment-inventory: marked in-progress
- 2026-12-05 equipment-inventory: marked fixed; ItemImprovement is Generic[ItemT] (contravariant, bound Item via TYPE_CHECKING); the six generic ones are ItemImprovement[Item] with apply(item: Item, /); Item.add_improvement takes ItemImprovement[Self], add_weapon/armor_improvement take ItemImprovement[AbstractWeapon/AbstractArmor]. CharacterContent base classes follow-up logged separately.
- 2026-12-05 main session (Claude Opus 5.5): Follow-up: the TYPE_CHECKING import of Item (test_layering forbids it) removed by moving ItemImprovement into engine/items/item.py and SetItemName..Reskin into new engine/items/item_improvements.py

### CS-011 · CombatAdjustments types the sheet and the feature as object or a bare Iterable, and AdjustContext.character is never read
- **Status:** fixed · 2026-12-05 · uncommitted
- **Kind:** untyped-param
- **Area:** character-engine-dev
- **Where:** `engine/features/combat_adjustments.py:167`, `engine/features/combat_adjustments.py:482`, `engine/features/combat_adjustments.py:520`, `engine/features/combat_adjustments.py:123`

What: AdjustContext.character is `object` and no Change reads it (only context.source and context.by are used); EffectSource.feature is `object | None`; the _Sheet Protocol says iter_features_with_extensions() -> Iterable and extensions_of(self, feature) -> list, so every feature adjusted() walks is Unknown, and Applies.match(self, source, adjuster, sheet, effect) leaves adjuster and sheet bare.

Why fragile: adjusted() calls feature.combat_adjustments(sheet), feature.name and adjustment.applies.match(...) on Unknown values, so renaming Feature.combat_adjustments or Adjustment.applies breaks the picker's adjusted rows with no pyright error (it shows up as an AttributeError only when a character with such a feature opens the picker). A future Change that wants the character finds a field typed object and reaches for a getattr.

Fix: `from typing import TYPE_CHECKING` and import Feature and CharacterView under it (Feature.py imports this module, so only at type-check time); _Sheet becomes `iter_features_with_extensions(self) -> Iterable[Feature]`, `extensions_of(self, feature: Feature) -> list[Feature]`; EffectSource.feature: Feature | None; annotate match(); and drop AdjustContext.character until a change needs it.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-05 character-engine-dev: marked in-progress
- 2026-12-05 character-engine-dev: marked fixed; AdjustingFeature Protocol (Feature imports this module) + generic _Sheet(CharacterView, Protocol[_F]), EffectSource/AdjustContext generic over the feature, match() annotated, unused AdjustContext.character dropped; test fake sheet is now a typed FakeView

### CS-012 · The area-targeting request is a dict built with two different key sets, read with [] or .get by key
- **Status:** fixed · 2026-12-05 · uncommitted
- **Kind:** two-shapes
- **Area:** combat-simulator
- **Where:** `combat/ui/arena_mixin.py:440`, `combat/ui/arena_mixin.py:631`, `combat/ui/arena_mixin.py:674`, `combat/ui/arena_mixin.py:771`

What: self._area_targeting: dict | None is built in two places: placing an area (pick, source, what, read, range, about, rules, ends, wall_ft, ring_ft, side_ft, ...) and moving a kept one (pick, source, what, read, range, about, move, from). About 25 readers in arena_mixin.py use request["range"] for keys both have and request.get("move"), request.get("rules"), request.get("side_ft"), request.get("from") for keys only one has, and mutate it (`self._area_targeting["ends"] = []`).

Why fragile: which keys exist depends on which of the two builders ran, and the only record of that is the .get calls. Add a key to one builder and read it with [] in shared code, and the other mode raises KeyError mid-click; misspell a key in a .get and it's silently None (a move treated as a placement). The combatant dict has a TypedDict schema and a test; this one has neither.

Fix: an @dataclass AreaRequest(pick, source, what, read, range_ft, about) with a `move: MoveRequest | None` (key, from_cell) and the wall fields as typed optionals (or two subclasses, PlaceArea and MoveArea, branched with isinstance). Readers use attributes; pyright then checks every one.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-05 combat-simulator: marked in-progress
- 2026-12-05 combat-simulator: marked fixed; _area_targeting is an AreaRequest dataclass (new combat/ui/area_request.py) with typed wall fields and move: AreaMove | None; readers use attributes, test reads request.move.key

### CS-013 · `answers` is typed object on the trigger-row apply path, though it is always an Outcome or None
- **Status:** fixed · 2026-12-05 · uncommitted
- **Kind:** untyped-param
- **Area:** combat-simulator
- **Where:** `combat/ui/conditions_mixin.py:522`, `combat/ui/state.py:403`, `combat/fight/picked.py:100`

What: _apply_row(..., answers: object = None) (and its state.py stub) passes firing.outcome through to picked_effect(..., answers: object = None), which checks `isinstance(answers, AttackOutcome)` and otherwise drops it. The only caller (turn_panel_mixin.py:1051) passes a Firing's outcome, which is combat.lasting_effects.triggers.Outcome (a union of eight outcome classes). getattr-cleanup-plan step 2.4 asked for the real type here; the isinstance went in but the annotation stayed object.

Why fragile: anything can be passed and is silently ignored: pass the Firing itself, or a dict from a log, and a Critical Hit's Sneak Attack rolls its dice once, with no error. Renaming AttackOutcome.critical or .attacker isn't checked at the call sites that build the value.

Fix: `answers: Outcome | None = None` on all three (import Outcome from combat.lasting_effects.triggers under TYPE_CHECKING if the import cycles); the isinstance check for AttackOutcome stays, since only an attack outcome counts.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-05 combat-simulator: marked in-progress
- 2026-12-05 combat-simulator: marked fixed; answers: Outcome | None on ConditionsMixin._apply_row, its state.py stub and picked_effect; the AttackOutcome isinstance stays

### CS-014 · A player's feature description that raises is swallowed by `except Exception: pass` in the info panel; its stat-block parameter is untyped
- **Status:** fixed · 2026-12-05 · uncommitted
- **Kind:** swallowed-exception
- **Area:** combat-simulator
- **Where:** `combat/ui/dialogs_mixin.py:609`, `combat/ui/dialogs_mixin.py:593`, `combat/ui/dialogs_mixin.py:438`, `combat/ui/dialogs_mixin.py:477`, `combat/ui/dialogs_mixin.py:546`, `combat/ui/dialogs_mixin.py:555`

What: _add_player_features calls feature.get_description(sb) inside `try: ... except Exception: pass`, and on any error lists the feature by name only. sb (the player's Character) is a bare parameter here and in _add_player_skill_table, _add_spellcasting_numbers, _add_player_weapons and _weapon_details; _weapon_details' weapon is bare too. It's the only broad except left in the scope.

Why fragile: a real bug in a feature's get_description (an AttributeError after a rename, a KeyError in a table) shows up in the combat UI as a feature with no description, which looks like 'not described yet', far from its cause. The character sheet would raise on the same feature, so the two disagree about whether it's broken. With sb untyped, pyright can't catch a renamed Character method in these five helpers either.

Fix: annotate sb: Character (and weapon: AbstractWeapon), drop the try/except so the error surfaces (get_description returning None already means 'no description'), or catch only a named error if some feature is known to need a missing view and log it.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-05 combat-simulator: marked in-progress
- 2026-12-05 combat-simulator: marked fixed; sb: Character / weapon: AbstractWeapon annotated; the except Exception is gone, so a raising description surfaces via the app's error hook (all 168 campaign party features checked: none raise); more_info golden drops the Broken Feature bullet, new test pins the raise

### CS-015 · A scenario's unmatched `players` entry is a KeyError the encounter list and map painter swallow into an empty roster
- **Status:** fixed · 2026-12-05 · uncommitted
- **Kind:** swallowed-exception
- **Area:** combat-simulator
- **Where:** `combat/ui/encounters_mixin.py:118`, `combat/ui/map_painter.py:864`

What: CombatScenario.members_taking_part raises KeyError for a `players` entry that matches no party member or several. _encounter_players catches it and falls back to the log's list; the map painter's roster catches it and shows no players at all. Neither tells the GM.

Why fragile: KeyError is also what any dict lookup raises, so a bug inside members_taking_part or split_taking_part (a missing key) is swallowed the same way, and a misspelled name in a scenario config produces a map with no player start cells and no message. The cause (the config) and the symptom (an empty painter) are far apart.

Fix: raise a named error (class UnknownMember(ValueError) in combat/Scenario.py) and catch only that, showing its text in the status line; or validate the scenario's players once when the campaign loads, so these call sites never see the error.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-05 combat-simulator: marked in-progress
- 2026-12-05 combat-simulator: marked open; Not fixed: the named error must be raised by combat/EncounterConfig.py resolve_players (or Scenario.py), both outside this run's scope; UI sites unchanged
- 2026-12-05 main session (Claude Opus 5.5): marked fixed; resolve_players/_ally_matches raise UnknownPlayer(KeyError); encounters_mixin and map_painter catch only that and show it in the status line

### CS-016 · Each combat view re-derives ability modifiers and save bonuses from the combatant dict; one looks Dexterity up under four spellings
- **Status:** fixed · 2026-12-05 · uncommitted
- **Kind:** duplication
- **Area:** combat-simulator
- **Where:** `combat/ui/cards_mixin.py:806`, `combat/ui/dialogs_mixin.py:362`, `combat/ui/player_view.py:224`, `combat/ui/turns_mixin.py:203`, `combat/fight/saves.py:379`

What: combat/fight/saves.save_modifier(char, ability) is the rule the rolls use (the listed saving throw, else the ability modifier of the score). The creature card (_add_ability_rows: `saving_throws.get(name, mod)`, `name[:3].upper()`), the info panel (_add_ability_score_table: `saves.get(key, mod)`) and the Player Screen (_ability_scores_text) each re-implement it, and TurnsMixin._dex_mod tries the keys "DEXTERITY", "Dexterity", "Dex", "DEX" although BasicCombatantData normalizes every key to the short name ("DEX") and raises on anything else.

Why fragile: change how a save bonus is found (a badge's save bonus, proficiency kept elsewhere, a Wild Shape form's own saves) in save_modifier and the cards, the panel and the Player Screen keep showing the old number while the roll uses the new one. _dex_mod's extra spellings suggest shapes that can't occur, so a reader 'fixes' new code the same way.

Fix: an ability_modifier_of(char, ability) next to save_modifier in combat/fight/saves.py, used by all four views and by initiative (`ability_modifier_of(char, "DEX")`), and delete _dex_mod's key loop.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-05 combat-simulator: marked in-progress
- 2026-12-05 combat-simulator: marked fixed; Added saves.ability_modifier_of next to save_modifier; the creature card, info panel, Player Screen and initiative call them; _dex_mod and its four-spelling loop are gone (every saved log already uses the short keys)

### CS-017 · The save DC formula 8 + modifier + Proficiency Bonus is written by hand about 40 times; only the spell DC uses SPELL_SAVE_DC_BASE
- **Status:** fixed · 2026-12-14 · 3f82aafe
- **Kind:** duplication
- **Area:** character-engine-dev
- **Where:** `engine/items/weapon_mastery_effects.py:135`, `engine/items/unarmed_strike_effects.py:66`, `rules/numbers.py:103`

What: rules/numbers.py has SPELL_SAVE_DC_BASE = 8 and the Spellcasting ledger uses it, but every other save DC is spelled out: Topple's `dc=8 + modifier + character.get_proficiency_bonus()`, unarmed_strike_dc's `8 + weapon.attack_ability_modifier(character) + character.get_proficiency_bonus()` (the same formula twice in model/content), and about 40 more `8 + ... + proficiency_bonus` in CharacterContent (27 files: feats, maneuvers, species breath weapons, subclass features).

Why fragile: the house rule is 'core/rules constants instead of magic numbers', and the formula is one rule written 40 ways. A rule change (a homebrew DC bonus, an item that raises all your save DCs as some do for spell DCs) has to find every copy; the ones missed keep the old DC on the sheet and in the combat picker with nothing to flag them.

Fix: `def save_dc(modifier: int, proficiency_bonus: int) -> int: return SAVE_DC_BASE + modifier + proficiency_bonus` in rules/numbers.py (rename the constant SAVE_DC_BASE, keep SPELL_SAVE_DC_BASE as an alias if wanted), used by Topple and unarmed_strike_dc first; the CharacterContent copies can move over in one mechanical pass checked by the build snapshots (no output change).

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-14 main-session: marked in-progress
- 2026-12-14 main-session: marked fixed; rules/numbers.py has save_dc(ability_modifier, proficiency_bonus), and SPELL_SAVE_DC_BASE is renamed SAVE_DC_BASE (5 users). The 38 hand-written formulas in 25 files (CharacterContent, Topple, unarmed_strike_dc) call save_dc. Elements' 'dc = 8 + attack_bonus' and FeatureText.dc_formula's text use SAVE_DC_BASE. Rules text as written still says '8 + ...'. Snapshots are unchanged.
- 2026-12-14 main-session: marked fixed in 3f82aafe

### CS-018 · The sheet writer unpacks the character into 20 locals and passes them positionally to page writers with up to 23 parameters
- **Status:** fixed · 2026-12-05 · uncommitted
- **Kind:** unclean-code
- **Area:** character-engine-dev
- **Where:** `sheets/character_sheet_writers.py:1442`, `sheets/character_sheet_writers.py:1641`, `sheets/character_sheet_writers.py:1837`, `sheets/character_sheet_writers.py:1997`

What: write_character_sheet reads armors, weapons, weapon_masteries, fighting_styles, invocations, spells, equipment entries, proficiencies, name, class, subclass, gold and size off the Character into locals (from both `data` and `character`, which are the same object: character = data.validate() returns self), then calls _write_full_page with 23 positional arguments, _write_character_page with 15 and _write_items_page with 12, each of which could read the same values from the Character it is also given.

Why fragile: neighbours of the same type are swapped silently: `weapons, weapon_masteries` are both list[AbstractWeapon], `armor_proficiencies, weapon_proficiencies` are both collections; swap two in one call and a page shows mastery weapons in the attack list with no type error. Adding a section means threading a new value through three signatures and three call sites in the right position. Two names for one object make a reader look for a difference that isn't there.

Fix: drop `data` (use `character` throughout), and let each page writer take (path, page_path, pages, character, options) and read what it needs from character; keep only the values computed here (text_features, the per-level buckets) as keyword arguments.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-05 character-engine-dev: marked in-progress
- 2026-12-05 character-engine-dev: marked fixed; write_character_sheet takes character (no data alias); page writers take (path, page_path, pages, character, *, options/level buckets) and read the rest from character; _write_overview/_write_items too

### CS-019 · The [BOXES:]/[RESET:]/[CURRENT:] text-sentinel path is dead but still runs on every description and duplicates render_slot_boxes
- **Status:** fixed · 2026-12-05 · uncommitted
- **Kind:** unclean-code
- **Area:** character-engine-dev
- **Where:** `sheets/html.py:56`, `sheets/html.py:48`, `sheets/html.py:268`, `utils/string_utils.py:71`

What: utils/string_utils.add_boxes, which wrote '[BOXES:n]' lines into description text, has no callers, and no content or data file contains a sentinel. Yet Html.boxes_to_html (97 lines with three nested parsers) is still called on six kinds of text (feature, invocation, armor, weapon property/mastery/notes, spell and tool descriptions), bold_lead_ins keeps a special case for reset sentinel lines (_is_reset_sentinel_line), and add_boxes and render_slot_boxes each carry their own copy of the regain_x_on validation and the 'regain N boxes on a ..., all on a ...' label text.

Why fragile: a reader changing how uses render has to work out that one of the two paths is dead; a fix to the label wording or validation lands in one copy and not the other. And a description line that happens to read '[RESET:...]' or '[CURRENT:...]' is dropped from the card (boxes_to_html skips bare sentinel lines).

Fix: delete add_boxes, the BOXES_/RESET_/CURRENT_ constants, boxes_to_html and _is_reset_sentinel_line, and replace the six boxes_to_html(x) calls with x; render_slot_boxes stays the one renderer. The build snapshots should be byte-identical.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-05 character-engine-dev: marked in-progress
- 2026-12-05 character-engine-dev: marked in-progress; In-scope part done: add_boxes, the sentinel constants, the parsers and _is_reset_sentinel_line are gone; boxes_to_html is now a documented no-op. Left: drop its 13 calls in sheets/armor_cards.py, CharacterSheetWriters.py, FeatureCards.py, SpellCards.py, WeaponCards.py (outside this task's scope), then delete it
- 2026-12-05 main session (Claude Opus 5.5): marked fixed; Finished: the 15 Html.boxes_to_html calls in ArmorCards, CharacterSheetWriters, FeatureCards, SpellCards, WeaponCards unwrapped and the no-op function deleted

### CS-021 · Hit-chance tables (the three roll modes, the AC 10-25 range, the 5% colour bucket) are written out three times
- **Status:** fixed · 2026-12-05 · uncommitted
- **Kind:** duplication
- **Area:** character-engine-dev
- **Where:** `sheets/weapon_cards.py:360`, `sheets/character_sheet_writers.py:549`, `sheets/character_sheet_writers.py:563`, `engine/items/weapon.py:373`, `sheets/html.py:1153`

What: the weapon card's 'Hit % by AC' table, the save-DC failure table and the spell-attack table each build their own rows: the weapon and spell-attack tables each define the ('Normal', NEUTRAL), ('Adv.', ADVANTAGE), ('Disadv.', DISADVANTAGE) list, `range(10, 26)` is in Weapon.calculate_hit_probabilities and again in the spell table, and all three write the `round(pct / 5) * 5` bucket into data-pct, which has to match the data-pct="100"..."0" selectors in Html.py's CSS.

Why fragile: change the AC range or the rounding in one table and the others drift (the weapon and spell tables then cover different ACs on the same sheet); change the bucket size and the cells lose their colour because the CSS lists only multiples of 5, with no error.

Fix: Presentation helpers `hit_table_html(rows: list[tuple[str, list[float]]], acs)` and `pct_cell(prob) -> str` (one place for the bucket, next to the CSS that reads it), plus ROLL_MODE_LABELS and AC_RANGE constants shared with Weapon.calculate_hit_probabilities.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-05 character-engine-dev: marked in-progress
- 2026-12-05 character-engine-dev: marked fixed; HIT_TABLE_ACS/HIT_TABLE_ROLL_MODES/hit_probabilities() in engine/items/weapon.py; Html.pct_cell + ROLL_MODE_LABELS + PCT_BUCKET_SIZE beside the CSS; weapon card and spell tables use them; tests/sheets/test_hit_tables.py pins bucket vs CSS

### CS-022 · Slot tables are indexed by level - 1, so a caster at level 0 silently gets the level-20 row
- **Status:** fixed · 2026-12-05 · uncommitted
- **Kind:** other
- **Area:** character-engine-dev
- **Where:** `rules/spellcasting.py:152`, `rules/spellcasting.py:164`, `rules/spellcasting.py:107`, `rules/spellcasting.py:101`

What: calculate_spell_slots reads _WARLOCK_SLOTS[warlock_level - 1] and _THIRD_CASTER_SLOTS[third_caster_level - 1] with `level_per_class.get(cls, 0)`, so a registered caster with no levels indexes [-1], the level-20 row. calculate_slot_progression avoids it by filtering casters first (its comment explains the trap), but calculate_spell_slots itself, called directly by the Spellcasting ledger, has no guard; get_spell_slots_for_level does check 1..20. The half-caster rounding `(level + 1) // 2` is written in both get_spell_slots_for_level and _compute_effective_caster_level, whose parameters are bare dicts.

Why fragile: today every registered caster has levels, so it's right; a builder change that registers a caster before its first level (a multiclass plan, the Character Creator's empty character, a feature that registers a class's casting) gives 4 Pact slots of level 5 or 4 third-caster slots instead of none, with no error.

Fix: one `_row(table, level)` helper that returns all zeros for level < 1 and raises above 20, used by all three tables; one `half_caster_level(level)`; type the dicts as dict[CharacterClass, CasterType] / dict[CharacterClass, int].

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-05 character-engine-dev: marked in-progress
- 2026-12-05 character-engine-dev: marked fixed; One _row(table, level) for all three tables (level 0 -> no slots, outside 0..MAX_LEVEL raises), calculate_spell_slots drops 0-level casters itself and rejects class levels past MAX_LEVEL, one half_caster_level(); dicts typed as Mappings; tests added in test_spell_slots.py

### CS-023 · BasicCombatantData.as_dict is dead, takes an unused `character`, and is a stale copy of the combatant dict PlayerCombatant builds
- **Status:** fixed · 2026-12-05 · uncommitted
- **Kind:** unclean-code
- **Area:** combat-simulator
- **Where:** `engine/creatures/combatants.py:139`, `combat/PlayerCombatant.py:47`

What: as_dict(self, character=None) has no callers (the as_dict calls in EncounterDifficulty.py are on a different class), its `character` parameter is never used, and it builds a combatant dict that differs from the real one in combat/PlayerCombatant.py: no '<name> (<type>)' naming, conditions as enums instead of their values, no death-save keys, no initiative_group/hidden flags.

Why fragile: it looks like the way to turn a stat block into a combatant, so the next person who needs one (a test, a summon path) calls it and gets a dict the fight half-understands: enum conditions where text is expected, missing keys that combat/fight/combatant.py's TypedDict marks Required. Its redundant `x if x is not None else []` also contradicts __attrs_post_init__, which already makes them lists.

Fix: delete as_dict; anything that needs a combatant dict calls PlayerCombatant's builder.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-05 combat-simulator: marked in-progress
- 2026-12-05 combat-simulator: marked fixed; Deleted the dead BasicCombatantData.as_dict; combatant_from_stat_block in PlayerCombatant.py stays the one builder

### CS-024 · Dense comprehensions in the Use / Cast dialog: a walrus inside a two-level generator, a three-level one with a nested all()
- **Status:** fixed · 2026-12-05 · uncommitted
- **Kind:** clever-not-simple
- **Area:** combat-simulator
- **Where:** `combat/ui/use_cast/dialog.py:1090`, `combat/ui/use_cast/dialog.py:1803`

What: the start pick is `next((category.child(i) for category in self.category_items.values() for i in range(category.childCount()) if (option := self.option_of(category.child(i))) is not None and self.pick in (option.name, option.row_name)), None)`, and show_maximum_box builds dice with `[m.amount for _, modifiers in (option.badge_modifiers if option else ()) for m in modifiers if isinstance(m, HitPointMaximum) and not all(d.is_flat for d in (m.amount, m.upcast) if d is not None)]`.

Why hard: each packs a loop, a filter, a None check and a rule into one expression; the reader has to unparse the clause order to see that the maximum box shows only when some HitPointMaximum has dice in amount or upcast, and the walrus makes the first one's condition depend on an assignment inside the iteration. Adding one more condition (skip hidden rows, a second modifier type) means rewriting the expression.

Fix: plain loops or a named helper: `def _first_row_named(self, name) -> QTreeWidgetItem | None: for category in ...: for i in ...: item = category.child(i); option = self.option_of(item); if option and name in (option.name, option.row_name): return item; return None`, and `def _rolled_maximum(option) -> Dice | None` that loops the modifiers and returns the first with dice.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-05 combat-simulator: marked in-progress
- 2026-12-05 combat-simulator: marked fixed; UseCastDialog.first_row_named (plain loops) for the start pick; show_maximum_box uses rolled_maximum() in new use_cast/hit_point_maximum.py

### CS-025 · Character._validate_sources validates by evaluating properties as bare statements for their side effect
- **Status:** fixed · 2026-12-05 · uncommitted
- **Kind:** clever-not-simple
- **Area:** character-engine-dev
- **Where:** `engine/character/character.py:404`

What: _validate_sources starts with the bare expressions `self._extensions` and `self.spells`, evaluated only so that building the extension tree and resolving the spell grants raise if something is wrong (a missing parent, an unknown spell); the docstring mentions the checks but the lines say nothing.

Why hard: a bare attribute read looks like dead code: linters flag it ('statement has no effect'), and a cleanup that deletes the two lines removes two validations with no test failing until a broken build gets through. Making either property lazy or cached differently changes the validation silently.

Fix: say it in code: `self._check_extensions()` / `self._check_spells()` methods that build and discard the results (or `_ = self._extensions  # raises on an extension without its parent`), so the intent survives a cleanup.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-05 character-engine-dev: marked in-progress
- 2026-12-05 character-engine-dev: marked fixed; _validate_sources calls _validate_extensions() / _validate_spells(), named methods with docstrings saying what resolving raises on

### CS-026 · The statistics dialog's column key is a string or a (dict, name) tuple, and categories are lambdas that ignore their arguments
- **Status:** fixed · 2026-12-05 · uncommitted
- **Kind:** clever-not-simple
- **Area:** combat-simulator
- **Where:** `combat/ui/dialogs_mixin.py:1065`, `combat/ui/dialogs_mixin.py:1090`, `combat/ui/dialogs_mixin.py:1143`, `combat/ui/dialogs_mixin.py:1151`

What: in _show_statistics a column is (header, key) where key is either a flat stats key or a (dict_key, name) tuple, decoded by _column_value's isinstance(key, tuple); categories are (label, columns_fn) where three columns_fn are `lambda *_: damage_columns` ignoring both arguments; _stats_for(characters, stats_dict_or_none, char) never reads `characters`.

Why hard: the reader has to find _column_value to learn the key has two shapes, and the lambdas hide that most categories are fixed lists; adding a column kind (a per-damage-type healing column, a ratio) means a third key shape and another isinstance. The refactor plan's step 7 will move this dialog; this is what to simplify when it does.

Fix: a small `@dataclass(frozen=True) class StatColumn: header: str; key: str; name: str | None = None` with a value(stats) method, categories as (label, list[StatColumn] | Callable[[list[dict], dict | None], list[StatColumn]]) where only Conditions and Spells are callables, and drop the unused parameter.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-05 combat-simulator: marked in-progress
- 2026-12-05 combat-simulator: marked fixed; StatColumn dataclass (new combat/ui/stat_columns.py) with value(stats); categories are built per tab by _categories() (no lambdas); _stats_for drops the unused characters param; dialog labels identical to HEAD

### CS-027 · WeaponImprovement/ArmorImprovement subclass bare ItemImprovement, so their item type is Unknown
- **Status:** fixed · 2026-12-05 · uncommitted
- **Kind:** untyped-param
- **Area:** equipment-inventory
- **Where:** `content/items/weapons/improvements.py:20`, `content/items/armor/improvements.py:8`

What: since CS-010, ItemImprovement is Generic[ItemT] (contravariant, bound Item) and AbstractWeapon.add_weapon_improvement / AbstractArmor.add_armor_improvement take ItemImprovement[AbstractWeapon] / ItemImprovement[AbstractArmor]. WeaponImprovement and ArmorImprovement still subclass the bare ItemImprovement, i.e. ItemImprovement[Unknown]. Why fragile: pyright accepts any WeaponImprovement wherever any item improvement is expected (e.g. armor_improvements=[AddDamageBonus(1)] or a plain Item.add_improvement) and only fails at runtime with an AttributeError on the armor. Fix: class WeaponImprovement(ItemImprovement[AbstractWeapon]) and class ArmorImprovement(ItemImprovement[AbstractArmor]) (two lines, outside CS-010's scope), then run pyright on content/items and Builds.

**History**
- 2026-12-05 equipment-inventory: found
- 2026-12-05 main session (Claude Opus 5.5): marked fixed; WeaponImprovement and ArmorImprovement now subclass ItemImprovement[AbstractWeapon] / [AbstractArmor]

### CS-028 · The Character Creator's registry skips any class, subclass, species or feature module that fails to import, with no message
- **Status:** fixed · 2026-12-14 · uncommitted
- **Kind:** swallowed-exception
- **Area:** character-creator-gui
- **Where:** `character_creator/registry.py:344`, `character_creator/registry.py:399`, `character_creator/registry.py:454`, `character_creator/registry.py:555`, `character_creator/registry.py:575`, `character_creator/registry.py:590`, `character_creator/registry.py:713`, `character_creator/ui.py:416`

What: Registry.classes(), subclasses() and species() wrap each importlib.import_module in `except Exception: continue`; name_to_import() does the same per feature module and `except Exception: pass` for the invocations module; level_params() and signature_params() turn a failing typing.get_type_hints into `hints = {}`. Ui._instantiate_from_expr returns None on any import or constructor error.

Why fragile: a new subclass with a typo, a circular import or a module-level error doesn't fail anywhere: it is just missing from the subclass dropdown (or a whole class from the class dropdown). A feature module that fails drops out of name_to_import, so the codegen writes a build that uses e.g. `Maneuvers.PrecisionAttack()` without importing it, and the generated file fails with NameError when it's built, far from the cause. A failing get_type_hints leaves string annotations, so resolve_annotation falls back to a raw text editor instead of a dropdown, again silently.

Fix: let import errors raise (the Creator can't offer a coherent choice list with a broken content module anyway), or collect them into a `registry.load_errors: list[str]` that the window shows once at startup and the round-trip test asserts is empty. Same for get_type_hints: let it raise; an unresolvable annotation is a bug in the content class.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-14 main-session: marked in-progress
- 2026-12-14 main-session: marked fixed; Registry.classes/subclasses/species/name_to_import import their modules without a catch, and level_params/signature_params let get_type_hints raise (checked first: every CharacterContent module imports and every content class's hints resolve; the only __init__ hints that don't are six internal Model attrs classes the Creator never offers). Ui._instantiate_from_expr lets import errors raise, catches only SyntaxError on parse, and keeps the constructor catch with a comment: the description updates while parameters are half-filled.

### CS-036 · Each scraper has its own copy of the fetch-with-retry loop; the copies have drifted and none sets a request timeout
- **Status:** fixed · 2026-12-14 · uncommitted
- **Kind:** duplication
- **Area:** content-scraper
- **Where:** `tools/scrapers/aidedd_spell_scraper.py:161`, `tools/scrapers/dnd2024_spell_scraper.py:343`, `tools/scrapers/dnd5e_spell_scraper.py:325`, `tools/scrapers/wikidot_class_scraper.py:101`, `tools/scrapers/wikidot_subclass_scraper_2014.py:229`, `tools/scrapers/wikidot_subclass_scraper_2024.py:89`, `tools/scrapers/dnd2024_spell_scraper.py:123`

What: six scrapers write the same `for attempt in range(max_retries): try: parser.fetch() ... except (...): time.sleep(2**attempt)` function, the same ThreadPoolExecutor/tqdm __main__ loop, and (four of them) the same _get_text/_clean_field helpers. They already differ: only DnD2024SpellScraper raises HTTPError for a 5xx so it is retried; the others treat a server error as a parse failure. Every `requests.get(...)` in tools/scrapers/ is called without `timeout=`, so the `requests.exceptions.Timeout` all six catch is never raised.

Why fragile: a fix to one scraper's networking (the 5xx retry, a timeout, a User-Agent) doesn't reach the others, and a stalled connection hangs a worker thread for good instead of being retried, so a full re-scrape can stop near the end with no error.

Fix: a tools/scrapers/_http.py with `get_page(url, *, retries=3, timeout=30) -> BeautifulSoup` (5xx and connection errors retried with backoff, 404 raised as-is) and `run_parallel(names, fetch, workers=4) -> (results, failed)`, used by every scraper; the shared text helpers go there too.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-14 main-session: marked in-progress
- 2026-12-14 main-session: marked fixed; tools/scrapers/scraper_tools.py holds get_page (30 s timeout; connection errors, timeouts and 5xx retried after 1 s and 2 s, then raised; other statuses returned), fetch_all (the 4-thread tqdm loop, returning results and failures), report_failures, and element_text/labelled_value. All eight scrapers use them; each fetch_* is now a plain call, and DnD2024's own 5xx check is gone. Checked offline with a stubbed requests.get; the content-scraper agent's fetch notes point to the module.

### CS-037 · Class handouts keep a hand-written roster of every class and subclass that the content folders already define
- **Status:** fixed · 2026-12-23 · uncommitted
- **Kind:** duplication
- **Area:** content-scraper
- **Where:** `tools/scrapers/generate_class_handouts.py:917`, `tools/scrapers/generate_class_handouts.py:947`, `tools/scrapers/generate_class_handouts.py:1124`, `tools/scrapers/generate_class_handouts.py:1554`, `tools/scrapers/generate_class_handouts.py:1592`
- **Effort:** medium
- **Criticality:** low

What: GenerateClassHandouts lists every 2024 subclass in _SUBCLASS_RAW and every 2014 one in LEGACY_2014_SUBCLASSES as (module stem, display name, flavor-text file), and every class in CLASSES with a spellcasting ability; the feature module is then built from the stem as text (`f"...SubClassFeatures.{info.name}.{sub.py_stem}Features"`). The 2024 and 2014 subclass sections of build_class_page are two copies of the same ~30 lines (anchor, flavor, summary block, section HTML) differing in the package and badge.

Why fragile: a new subclass is silently absent from the handouts until someone remembers this file; the roster and the folders already disagree (SubClasses2014/MonkAstralSelf.py has no handout entry, and nothing says whether that is deliberate). A renamed feature module is found only when the script crashes on import. A change to the section layout has to be made twice.

Fix: walk the subclass modules the way the Creator's Registry.subclasses() does (or share that discovery), keep only the data that isn't in code (flavor-text file, summary) keyed by the subclass, and render both editions with one `subclass_section(sub, package, edition)` function. Subclass display names belong with CS-020's structured subclass label.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-23 content-scraper: marked in-progress; Step 7b of explicit-over-implicit plan: handouts read the catalog and build_with_defaults
- 2026-12-23 main session (Claude Opus 5.5): effort medium; criticality low
- 2026-12-23 content-scraper: marked fixed; Explicit-over-implicit Step 7b: handouts read content.classes.catalog and build_with_defaults; roster is SUBCLASS_TEXTS[class][subclass] text only; one subclass_section() for both editions

### CS-038 · Class handouts build each feature by guessing constructor arguments, retrying every Skill permutation under except Exception
- **Status:** fixed · 2026-12-23 · uncommitted
- **Kind:** clever-not-simple
- **Area:** content-scraper
- **Where:** `tools/scrapers/generate_class_handouts.py:1317`, `tools/scrapers/generate_class_handouts.py:1295`, `tools/scrapers/generate_class_handouts.py:1351`, `tools/scrapers/generate_class_handouts.py:1402`, `tools/scrapers/generate_class_handouts.py:1421`
- **Effort:** medium
- **Criticality:** low

What: _instantiate_feature fills required arguments by type (_auto_fill_args: the first enum member, a generic Skill), and when the constructor raises anything, retries with every permutation of Skill for the skill parameters (18P3 = 4896 constructions for three), each under `except Exception: continue`. collect_features and render_feature_card then catch Exception again and print '[skip]'/'[render-fail]' or emit a 'Could not render' card. The feature's level is parsed from its origin text with `Level\s+(\d+)` (999 if absent), and two Druid features get hand-written HTML keyed by (module path string, class name string).

Why fragile: a real bug in a feature's constructor or description looks the same as a wrong guess: the feature is skipped or rendered as a placeholder and the run still ends normally. Renaming WildShape silently drops its manual card. Rewording an origin (CLAUDE.md: origin is a label, not data) moves the feature to the end of the page.

Fix: give features that take choices a documented example (a `handout_example()` classmethod, or a small table of example kwargs per class keyed by the class object), construct each once and let an error propagate with the feature's name; take the level from the grant (the base/subclass level class that adds it) rather than origin text; key MANUAL_FEATURE_HTML by the class object.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-23 main session (Claude Opus 5.5): effort medium; criticality low
- 2026-12-23 content-scraper: marked fixed; Obsolete after Step 7b: features are granted instances or made by DefaultChoices, so _auto_fill_args/_instantiate_feature lost their callers and were deleted

### CS-039 · Each class's spellcasting ability and caster type are written twice in its base file, and its multiclass builder sets self.subclass twice
- **Status:** fixed · 2026-12-14 · fe8e51b9
- **Kind:** duplication
- **Area:** character-engine-dev
- **Where:** `content/classes/cleric/cleric.py:333`, `content/classes/cleric/cleric.py:355`, `content/classes/wizard/wizard.py:285`, `content/classes/wizard/wizard.py:307`, `content/classes/paladin/paladin.py:267`, `content/classes/paladin/paladin.py:288`, `content/classes/fighter/fighter.py:257`

What: every caster's <Class>CustomStarterClassArgs and <Class>MulticlassBuilder both pass `spell_casting_ability=Ability.X, caster_type=SpellSlots.CasterType.Y` (Artificer, Bard, Cleric, Druid, Paladin, Ranger, Sorcerer, Warlock, Wizard), and Fighter/Rogue repeat `Ability.INTELLIGENCE if caster_type is not None else None` in both. Meanwhile saving throws, skill pools and multiclass proficiencies are already one table per fact keyed by CharacterClass in ClassProficiencies.py. 12 of the 13 multiclass builders (all but Paladin) also do `self.subclass = subclass` right before `super().__init__(subclass=subclass, ...)`, which sets it again.

Why fragile: correct a class's casting ability or caster type (a homebrew tweak, a 2014/2024 difference) in one constructor and the character is right as a starting class but wrong when multiclassed into, with nothing failing. The dead self.subclass line suggests to a reader that ClassBuilder doesn't store the subclass.

Fix: one table next to the others, e.g. `CLASS_SPELLCASTING: dict[CharacterClass, tuple[Ability, CasterType]]` (Fighter/Rogue keep their opt-in caster_type), read by both ClassBuilder subclasses from base_class; delete the 12 `self.subclass = subclass` lines.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-14 main-session: marked fixed; rules/spellcasting.py holds CLASS_SPELLCASTING_ABILITY and CLASS_CASTER_TYPES. ClassBuilder._grant_spellcasting reads them for both the starter and multiclass builders. caster_type stays a parameter only for a subclass's own (Eldritch Knight, Mystic Arts, Arcane Trickster). The 12 redundant self.subclass lines are deleted. Snapshots are unchanged. Side effect: a non-casting Monk multiclass no longer sets the spellcasting ability to WIS (it did before; no build hits it).
- 2026-12-14 main-session: marked fixed in fe8e51b9

### CS-041 · The Creator links subclasses to classes by file-name prefix and finds their args class by a name suffix
- **Status:** fixed · 2026-12-21 · uncommitted
- **Kind:** string-for-name
- **Area:** character-creator-gui
- **Where:** `character_creator/registry.py:338`, `character_creator/registry.py:383`, `character_creator/registry.py:403`, `character_creator/registry.py:409`, `character_creator/ui.py:1839`, `character_creator/code_gen.py:254`

What: Registry.classes() makes the class key from the file stem ('ClericBase.py' -> 'Cleric') and turns it back into a CharacterClass with CharacterClass(key); subclasses() gives each module the class whose key its file stem starts with (longest first) and takes the first class whose name ends with 'CustomStarterClassArgs'; it also scans a 'SubClasses' folder that no longer exists. CodeGen writes `from content.classes.base_classes.{class_key}Base import ...`; Ui._subclass_display_name strips the class prefix and a hard-coded 'PathOfThe' to make a label.

Why fragile: a subclass file named another way ('BladesingerWizard.py'), or a helper class whose name happens to end in CustomStarterClassArgs, is silently dropped or attached to the wrong class; a new class whose file stem differs from its enum value loses its skill block. None of it errors.

Fix: read the link from the code: give each <X>CustomStarterClassArgs a class attribute `base_class: ClassVar[CharacterClass]` (it is passed to super().__init__ today) and key ClassInfo by CharacterClass; drop the 'SubClasses' path. Display names belong with CS-020's structured subclass label.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-21 main-session: marked fixed; explicit-over-implicit Step 6: classes and subclasses come from content/classes/catalog.py entries, keyed by CharacterClass / Subclass; the loader matches the args class name exactly; labels show the enum value.

### CS-042 · RunCombatSimulator's main block holds the encounter-difficulty report, including an ally-XP rule EncounterDifficulty doesn't know
- **Status:** fixed · 2026-12-14 · c7b46590
- **Kind:** unclean-code
- **Area:** combat-simulator
- **Where:** `run_combat_simulator.py:117`, `run_combat_simulator.py:158`

What: the script's single `if __name__ == "__main__":` block (about 180 lines) parses arguments, picks the campaign, applies rests, and for --difficulty works out which players take part, evaluates the encounter and prints the report inline. The rule that friendly NPCs offset the monsters (`ally_xp = sum(cr_to_xp(combatant_cr(a)) for a in allies)`, net XP re-classified with classify_difficulty) exists only in these print lines.

Why it's a problem: anything else that rates an encounter (a GUI difficulty label, a test, the encounter list) calls combat/EncounterDifficulty.py and gets a different difficulty for an encounter with allies, because the rule isn't there. A reader of EncounterDifficulty can't see it either.

Fix: move the ally offset into EncounterDifficulty (e.g. `evaluate_encounter_combatants(levels, monsters, allies=...)` returning the net figures), and split main into `parse_args()`, `run_rest(...)`, `print_difficulty(scenario, campaign)` and `launch(...)`.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-10 main session (loose Step 6): The ally offset is in combat/encounters/difficulty.py now (evaluate_encounter_combatants(levels, monsters, allies); result.net_xp, .difficulty, .monsters_difficulty); the report prints from it. Open for splitting the script's main block.
- 2026-12-13 main-session: The ally offset is in Encounters/difficulty.py since 0a101b0d (evaluate_encounter_combatants(allies=...), net_xp, difficulty on the net); RunCombatSimulator prints from the result. Splitting the main block remains.
- 2026-12-14 main-session: marked fixed; The ally-XP offset had already moved into combat/encounters/difficulty.py (ally_xp, net_xp). RunCombatSimulator's main block is now main() calling make_parser, pick_campaign, run_rest, print_difficulty and launch. Checked: --difficulty output is identical to the old script for all 18 scenarios (yellow_capes_patrol still crashes, DI-153).
- 2026-12-14 main-session: marked fixed in c7b46590

### CS-043 · utils.string_utils.wrap_text is unused and its `html` flag does nothing
- **Status:** fixed · 2026-12-14 · 712eacb1
- **Kind:** unclean-code
- **Area:** character-engine-dev
- **Where:** `utils/string_utils.py:4`

What: wrap_text(description, max_sentence_length, html=False) has no caller in the repo (only compress_level_progression in StringUtils is used), and its `html` parameter is never read.

Why it's a problem: a reader looking for how descriptions are wrapped for the sheet finds this and assumes it is the path (and that `html=True` changes something); a later change may 'fix' it to no effect.

Fix: delete wrap_text (StringUtils keeps compress_level_progression). utils/damage_calculator's calculate_average_damage and damage_report are likewise used only by its own __main__; delete them too if nobody runs it, keeping probability_of_success, which the combat dialogs import.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-14 main-session: marked in-progress
- 2026-12-14 main-session: marked fixed; Deleted wrap_text. Kept utils/damage_calculator's calculate_average_damage and damage_report: HOWTO.md documents 'python -m rules.odds' as a script.
- 2026-12-14 main-session: marked fixed in 712eacb1

### CS-044 · A combatant's "ac" is a number for a monster but the card's text for a player, which every attack parses back with a regex
- **Status:** fixed · 2026-12-13 · 6146c930
- **Kind:** two-shapes
- **Area:** combat-simulator
- **Where:** `combat/PlayerCombatant.py:142`, `combat/fight/combatant.py:45`, `combat/fight/attack_rolls.py:95`, `combat/fight/attacks.py:115`, `combat/fight/monster_actions.py:333`

What: combatant_from_character stores "ac" as _armor_class_text(character), the display sentence "18 (with Shield) and 16 (without Shield)" / "15 (no Shield)"; a monster's and a Wild Shape form's "ac" is an int. The Combatant TypedDict declares it int | str | None. stored_armor (attack_rolls.py) and check_attack's note (attacks.py) recover the number with monster_actions.first_number, a regex for the first digits of str(value); armor_text shows str(char["ac"]) as is. The number itself (character.calculate_armor_class()) is thrown away at the builder.

Why fragile: the card's wording is the rule. Reword the sentence so it doesn't start with the AC ("With Shield: 18, without: 16", "AC 18 ...") and first_number returns None: stored_armor says "no AC", armor_in_use is None, and every attack against that player is logged as unchecked instead of hit or miss, with no error. A reader of "ac" must also remember it may be text in any new code (a sum, a comparison), and pyright can't help since the key is int | str. CLAUDE.md: text is for display, not a value the code splits.

Fix: store the number, "ac": character.calculate_armor_class() (int, like a monster's), keep AC_WITHOUT_SHIELD_KEY as it is, and build the shown sentence where it's shown (armor_text: from "ac" and "ac_without_shield"). Narrow the TypedDict to "ac": Required[int | None]; first_number then only reads old logs, in combatant_from_log / the player upgrade path, once.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-13 main-session: marked fixed in 6146c930; A player's "ac" is calculate_armor_class(); armor_text builds the card's sentence; first_number gone (clean-code loose step 7).

### CS-046 · Three action-economy enums (ActionType, CastingTimeType, ActionCost) are mapped to each other by their text, and the cost is typed str
- **Status:** fixed · 2026-12-14 · uncommitted
- **Kind:** string-for-name
- **Area:** combat-simulator
- **Where:** `combat/fight/effect_options.py:109`, `combat/fight/effect_options.py:590`, `combat/fight/effect_options.py:599`, `combat/fight/saves.py:115`, `combat/fight/saves.py:205`, `combat/fight/resources.py:39`, `combat/fight/cascade.py:349`

What: a feature's cost is Model's ActionType ("bonus_action"), a spell's is CastingTimeType ("Bonus Action"), and the fight counts ActionCost ("Bonus Action"). FEATURE_ACTION_COSTS maps ActionType by its .value text ("action" -> ActionCost.ACTION), and casting_time_cost keeps `spell.casting_time_type.value` only if that text is `in ACTION_COSTS`, i.e. relies on CastingTimeType's values being spelled exactly like ActionCost's. CustomEffect.action_cost, EffectOption.action_cost, action_lack/use_action/spend_action(action_type) and StepResult.spent are typed str although every writer passes an ActionCost.

Why fragile: rename a value in one enum (CastingTimeType.BONUS_ACTION = "Bonus action", ActionType.BONUS_ACTION = "bonus") and every such spell or feature silently costs no action: casting_time_cost returns None and FEATURE_ACTION_COSTS.get returns None, so nothing is spent and no 'already used' warning appears. With str annotations pyright can't flag a plain string passed where a cost is meant.

Fix: key the maps by member, not text: FEATURE_ACTION_COSTS: dict[ActionType, ActionCost] = {ActionType.ACTION: ActionCost.ACTION, ...} read with .get(action_type), and CASTING_TIME_COSTS: dict[CastingTimeType, ActionCost] likewise; annotate action_cost / action_type as ActionCost | None throughout (it's a StrEnum, so logs and action_uses keys stay the same text).

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-13 main-session: Picker half done (clean-code Picker step 3): FEATURE_ACTION_COSTS and CASTING_TIME_COSTS keyed by member in combat/fight/picker/costs.py, the cost functions and EffectOption.action_cost typed ActionCost | None. Left: CustomEffect.action_cost, resources.py's action_type, StepResult.spent (the Fight area).
- 2026-12-14 main-session: Picker area closed (clean-code Picker step 9): its effect_options.py lines now live in combat/fight/picker/costs.py, keyed by member. All that is left is in the Fight area: CustomEffect.action_cost, resources.py's action_type and StepResult.spent are still typed str.
- 2026-12-14 main-session: Where, now: combat/fight/picker/costs.py:15 and :22 (the member-keyed maps). The effect_options.py lines in Where are gone.
- 2026-12-14 main-session: marked fixed; Fight area done (uncommitted): CustomEffect.action_cost, FormValues.action_cost, Firing.action, OpportunityAttack.action, action_lack/counted_action_lack/use_action/spend_action, StepResult.spent, the window's _add_action_use/_remove_action_use/_action_lack/_show_custom_condition_dialog and ACTION_ECONOMY_TYPES are typed ActionCost. Qt item data stays text, read back with use_cast/form.py action_cost_of and ActionCost(currentText()).
- 2026-12-14 main-session: Committed and pushed

### CS-047 · EffectOption's kind, roll and amount_kind are text constants, and the picker compares CombatEffect.roll with 'save'/'attack' literals
- **Status:** fixed · 2026-12-15 · uncommitted
- **Kind:** string-for-name
- **Area:** combat-simulator
- **Where:** `combat/fight/saves.py:55`, `combat/fight/saves.py:63`, `combat/fight/saves.py:69`, `combat/fight/saves.py:183`, `combat/fight/effect_options.py:1353`, `combat/fight/effect_options.py:725`, `combat/fight/effect_options.py:913`

What: saves.py defines three enum-like vocabularies as module strings: SAVING_THROW/ATTACK_ROLL ("Saving throw"/"Attack roll") for EffectOption.roll and the Custom dialog, DAMAGE_AMOUNT/HEALING/TEMP_HP for amount_kind, and MONSTER_ACTION/WEAPON/SPELL/FEATURE/STANDARD_ACTION for kind; the fields are typed str. Meanwhile Model's CombatEffect.roll is the EffectRoll StrEnum (save/attack/none), and effect_options compares it with the literals `effect.roll == "save"` / `== "attack"` (lines 725, 726, 913, 1121, 1353, 1354) while monster_actions.py compares the same field with EffectRoll.SAVE. _described_option then translates EffectRoll into the second vocabulary (ATTACK_ROLL if is_attack else SAVING_THROW).

Why fragile: about 80 comparisons on kind/roll/amount_kind, all against str. A typo ("Attack Roll", "spells") or a renamed EffectRoll value is never reported: the comparison is just False, so an attack is treated as a save or a spell's use isn't counted as a cast. Two names for one idea (EffectRoll.ATTACK and ATTACK_ROLL) invite a reader to compare the wrong one.

Fix: StrEnums in saves.py: OptionKind (MONSTER_ACTION, WEAPON, SPELL, FEATURE, STANDARD_ACTION) and AmountKind (DAMAGE, HEALING, TEMP_HP); type EffectOption.roll / CustomEffect's roll choice as EffectRoll (one vocabulary; the dialog shows its own label for each). Replace the "save"/"attack" literals with EffectRoll.SAVE/ATTACK. Values can keep today's text so the dialog and logs don't change.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-13 main-session: The picker's literal 'save'/'attack' comparisons are EffectRoll members now (clean-code Picker step 2). Left: EffectOption.kind/roll/amount_kind as enums (the Fight area).
- 2026-12-14 main-session: Picker area closed (clean-code Picker step 9): no 'save'/'attack' literals are left in combat/fight/picker/, and its effect_options.py lines moved there in step 1. All that is left is in the Fight area: EffectOption.kind, roll and amount_kind become enums in saves.py.
- 2026-12-14 main-session: Where, now: combat/fight/picker/described.py:132 (EffectRoll translated to ATTACK_ROLL/SAVING_THROW). The effect_options.py lines in Where are gone.
- 2026-12-15 main-session: marked in-progress; OptionKind and AmountKind StrEnums in saves.py; EffectOption.roll and the Custom dialog's roll as EffectRoll
- 2026-12-15 main-session: marked fixed; Fight area done: saves.py's OptionKind (EffectOption.kind) and AmountKind (EffectOption.amount_kind, FormValues.amount_kind, the described row's kind, roll_summary/amount_text) are StrEnums with the old text as values; EffectOption.roll, FormValues.roll and the Custom dialog's roll_kind are EffectRoll (NONE replaces the dialog's NO_ROLL). SAVING_THROW/ATTACK_ROLL, the amount and kind constants and AMOUNT_KINDS are gone. The picker goldens' roll field reads save/attack instead of Saving throw/Attack roll; nothing else in them changed. Logs don't store these fields.

### CS-048 · An effect's duration is an untyped dict in four key sets (two requested, two stored), told apart by probing for 'seconds' or 'time_left'
- **Status:** fixed · 2026-12-15 · uncommitted
- **Kind:** two-shapes
- **Area:** combat-simulator
- **Where:** `combat/lasting_effects/active_effects.py:85`, `combat/lasting_effects/active_effects.py:274`, `combat/lasting_effects/active_effects.py:344`, `combat/fight/saves.py:103`, `combat/fight/saves.py:204`, `combat/fight/effects_given.py:526`

What: a requested duration (CustomEffect.duration, EffectOption.duration_for) is {"seconds": n} or {"until": "start"|"end", "of": "source"|"target"|"current"}; EffectOption.until is the same pair as tuple[str, str]. duration_entry turns it into the stored ActiveEffect["duration"], which is {"time_left", "duration", "ticks_on"} or {"until", "of" (now a name), "turns_left", "text"}. ActiveEffect is a TypedDict but types both duration and repeat_save as bare `dict`, so readers (tick, timers, effects_given.hold_concentration's "until" in duration, the cards and use_cast dialog) tell the shapes apart with `"seconds" in duration` / `"time_left" in duration` and read keys by literal. Note "of" means a role ("source") in the request and a combatant's name in the record.

Why fragile: a misspelt key or a third shape (a duration "until the end of the source's next turn or 1 minute") is a KeyError at the turn the timer ticks, far from where the dict was built, or a silent fall into the other branch. A combatant literally named "source" or "current" would be read as a role. Pyright checks none of it.

Fix: keep the JSON shape (undo and logs copy it), but declare it: TypedDicts TimerDuration and TurnDuration with ActiveEffect.duration: TimerDuration | TurnDuration | None and a RepeatSaveRecord TypedDict; for the request side, a small frozen record (Duration with seconds: int | None, until: TurnEdge | None, of: DurationOf StrEnum SOURCE/TARGET/CURRENT) instead of a dict or a (str, str) tuple. A `kind` key or a helper is_timer(duration) replaces the scattered `in` probes.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-09 claude: stored side done in clean-code plan Effects step 9: TimerDuration | TurnDuration and RepeatSaveRecord TypedDicts on ActiveEffect; the request side ({'seconds'}/{'until','of'} and EffectOption.until) is the plan's Q8
- 2026-12-15 main-session: marked in-progress; Request side: a typed duration request instead of {'seconds'}/{'until','of'} dicts and EffectOption.until tuples
- 2026-12-15 main-session: marked fixed; Request side done (the plan's Q8): combat/lasting_effects/active_effects.py has frozen ForSeconds(seconds) and UntilTurn(edge: TurnEdge, of: TurnOf), DurationRequest = ForSeconds | UntilTurn, and longest_seconds. CustomEffect.duration, FormValues.duration, add_custom_condition, duration_entry, EffectOption.until/condition_untils/duration_for and the dialog's CUSTOM_CONDITION_DURATIONS use them; the text parsers (effect_text._until_a_turn, monster_effect_text's riders) read a turn into an UntilTurn once, and described rows convert a CombatCondition's pair in one helper. No 'seconds'/'until' key probes are left on the request side. Nothing is logged (undo snapshots state), so logs are unchanged; the picker goldens are byte-identical.

### CS-050 · Whose rows an outcome fires, and against whom, is a separate isinstance chain in _owner_of, _firing and HitFiring.question
- **Status:** fixed · 2026-12-09 · uncommitted
- **Kind:** duplication
- **Area:** combat-simulator
- **Where:** `combat/lasting_effects/triggers.py:679`, `combat/lasting_effects/triggers.py:951`, `combat/lasting_effects/triggers.py:402`

What: each outcome class (DamageOutcome, KnockoutOutcome, BloodiedOutcome, UsesOutcome, FailedSaveOutcome, AttackRollOutcome, InitiativeOutcome, AttackOutcome) has an owner, a target and the TriggerEvent it answers. _owner_of picks the owner with one isinstance chain, _firing picks owner and target again with a second chain that also checks the event (141 lines, the chain being its first 45), _OWN lists the self-targeted ones, and HitFiring.question has a third chain keyed by event that re-reads each outcome's fields for the prompt text.

Why fragile: adding an outcome (a new TriggerEvent such as 'when a creature casts a spell') means extending the Outcome union, _owner_of, _firing, _OWN and question in step; miss _owner_of and its rows are looked up on the wrong creature (the fall-through returns outcome.attacker, which raises AttributeError only if the class has none); miss _firing and the rows never fire; miss question and the prompt says '<owner> hits <target>'. A reader must compare the chains to see they agree (they do today, apart from HIT_BY's before_damage case).

Fix: give each outcome class the three facts as properties or fields: owner, target, events (frozenset of TriggerEvent it answers) and a describe() for the question head. _owner_of becomes outcome.owner, the top of _firing becomes `if event not in outcome.events: return None; owner, target = outcome.owner, outcome.target` plus the few per-class gates (taken > 0, after == row), and question calls outcome.describe(...). A new outcome is then one class.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-09 claude: marked fixed; clean-code plan Effects Step 4: each outcome class says rows_owner, sides(trigger), question_head, prompt_note; _owner_of, _OWN and _firing's chain are gone

### CS-051 · The map settles 'can see' modifiers by matching their `when` text verbatim against _SIGHT_WHENS, then getattr(sight, 'attacker'/'target')
- **Status:** fixed · 2026-12-09 · uncommitted
- **Kind:** string-for-name
- **Area:** combat-simulator
- **Where:** `combat/lasting_effects/modifiers.py:459`, `combat/lasting_effects/modifiers.py:507`, `combat_effects/rules_conditions.py:96`, `content/spells/spell_classes/level1.py:1158`

What: _settled_by_sight looks up a modifier's free-text `when` in _SIGHT_WHENS ("the attacker can't see it" -> ("attacker", False), ...) and reads the Sight with getattr(sight, side[0]). The phrases are written by hand in RulesConditions (Invisible, Blinded) and in spells (Faerie Fire's "the attacker can see it"), plus _TARGET_SEES built in _as_seen. Notes/active/explicit-attributes-plan.md Phase 2 turned the distance `when`s into within_ft / farther_than_ft fields and gave triggers `sees: bool`, but sight on modifiers stayed text.

Why fragile: reword one `when` ("the attacker can't see the target", a trailing period, "it" -> "them") and the map silently stops settling it: the roll falls back to asking the GM, so Advantage the rules give automatically becomes a manual note. A new content author has no way to know which exact phrases the map understands. The getattr hides the two Sight fields from rename tools.

Fix: a field on the modifiers that can have it (D20Mode, AttacksAgainst): `sight: SightGate | None`, with SightGate(whose: an enum ATTACKER/TARGET, sees: bool), set in RulesConditions and the spells; `when` keeps only what's left for the GM. _settled_by_sight reads modifier.sight and `sight.attacker if gate.whose is ATTACKER else sight.target`; _SIGHT_WHENS and the getattr go.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-09 claude: marked fixed; clean-code plan Effects step 8: D20Mode/AttacksAgainst.sight is a SightGate enum; _SIGHT_WHENS, _TARGET_SEES and the getattr are gone; old logs' phrase maps to it in modifier_from_dict

### CS-052 · A save's ability is its short-name text, and saves.ABILITIES is a hand copy of Core's Ability enum looked up with next() and dict()
- **Status:** fixed · 2026-12-14 · uncommitted
- **Kind:** duplication
- **Area:** combat-simulator
- **Where:** `combat/fight/saves.py:44`, `combat/fight/repeat_saves.py:31`, `combat/fight/effect_options.py:105`, `combat/ui/conditions_mixin.py:688`, `combat/lasting_effects/modifiers.py:233`

What: saves.ABILITIES is (("Strength", "STR"), ...), the same table as core.definitions.Ability (value = full name, .short_name = "STR"). CustomEffect.ability, EffectOption.ability, the repeat-save record and FailedSaveOutcome carry the short name as text; to get the full name back, repeat_saves and conditions_mixin do `next(full for full, short in ABILITIES if short == ...)`, and effect_options builds _ABILITY_SHORT_NAMES = dict(ABILITIES) to go the other way. modifiers._applies compares `a.short_name == ability` against the text.

Why fragile: an ability text that isn't one of the six short names (a log written with "Wis", as the active_effects docstring's own example has it, or a full name) raises StopIteration out of a generator in the repeat-save prompt, or KeyError in the picker, far from where the text was made; a typo in a comparison is never reported. Two tables for the six abilities must stay in the same order and spelling.

Fix: carry Ability (the enum) in CustomEffect.ability, EffectOption.ability and the in-memory records, converting at the dialog and at log load (Ability.from_short_name, or a dict built from the enum: {a.short_name: a for a in Ability}); display uses ability.value / ability.short_name. Delete saves.ABILITIES and _ABILITY_SHORT_NAMES; the combo boxes iterate Ability.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-14 main-session: Location moved (clean-code Picker step 1): combat/fight/effect_options.py:105 is now combat/fight/picker/effect_text.py:22 (_ABILITY_SHORT_NAMES = dict(ABILITIES)).
- 2026-12-14 main-session: marked in-progress
- 2026-12-14 main-session: marked open; Half done: saves.ABILITIES and effect_text's _ABILITY_SHORT_NAMES are deleted. Ability.from_short_name (core/definitions.py) replaces the next(...) lookups in repeat_saves and conditions_mixin (a ValueError naming the text, no bare StopIteration). The Custom dialog's combo and chips iterate Ability. Left: carry Ability itself in CustomEffect.ability, EffectOption.ability and the repeat-save records, converting at the dialog and at log load; modifiers._applies still compares short_name text.
- 2026-12-14 main-session: First slice committed in 87cd07dc (users) and 3f82aafe (saves.ABILITIES deleted).
- 2026-12-14 main-session: marked fixed; Second half done (uncommitted): CustomEffect.ability, EffectOption.ability, RollNumbers.ability, EffectText.ability, FormValues.ability, FailedSaveOutcome.ability, save_modifier/roll_save/save_reminder/save_plan and set_repeat_save carry Ability; roll_plans._applies and evades compare members. Text stays only where it is stored: Qt item data (form.py save_ability_of), the repeat-save record (short name, read with Ability.from_short_name) and the stat dicts' keys.
- 2026-12-14 main-session: Committed and pushed

### CS-053 · The combatant dict's size, monster_type and alignment are an enum when built and text after a log or Wild Shape; readers convert with try/except
- **Status:** fixed · 2026-12-15 · uncommitted
- **Kind:** two-shapes
- **Area:** combat-simulator
- **Where:** `combat/fight/combatant.py:62`, `combat/PlayerCombatant.py:83`, `combat/PlayerCombatant.py:171`, `combat/WildShape.py:189`, `combat/fight/log.py:114`, `combat/fight/gates.py:45`, `combat/lasting_effects/modifiers.py:953`

What: combatant_from_stat_block stores the CreatureSize / MonsterType / Alignment members; combatant_from_character stores character.size.value (text), assume_form stores form.size.value, and combatant_from_log restores ability and damage objects but not these, so after a reload they are text. The TypedDict says MonsterType | str, Alignment | str, CreatureSize | str. Readers each convert: gates.creature_type does CreatureType(stated) in try/except ValueError, modifiers._stored_size CreatureSize(char["size"]) in try/except ValueError, dialogs_mixin/_display and player_view handle both for display. Notes/active/getattr-cleanup-plan.md Phase 3.2 ("restore the enum as the log loads") is marked done, but these three keys still arrive as text.

Why fragile: a new reader that compares `char["size"] is CreatureSize.LARGE` or reads `.value` works for a fresh monster and fails for a player, a Wild Shape form or any reloaded fight. The try/except turns a misspelt size into 'size unknown', so a size gate quietly asks the GM instead of deciding.

Fix: one shape on the dict, the enum: PlayerCombatant and WildShape store the member (character.size, form.size), combatant_from_log converts the three keys once (CreatureSize(text) etc., where an unknown text is a load error, or None with a log line), the TypedDict loses `| str`, and gates/_stored_size read the field directly. These are StrEnums or str enums, so the JSON written to logs doesn't change.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-07 main session: Lean logs phase 3: combatant_from_log is gone and a reopened fight rebuilds its monsters from the code, so a monster's size/monster_type/alignment are enums after a reload too. Players (combatant_from_character) and Wild Shape forms still store text, so the smell remains for them.
- 2026-12-13 main-session: Size done in 6146c930 (players and Wild Shape forms store CreatureSize; Combatant's size has no | str; _stored_size's try/except gone). monster_type and alignment are still MonsterType | str and Alignment | str: left for the Fight area.
- 2026-12-15 main-session: marked in-progress; monster_type and alignment as the enum on every combatant
- 2026-12-15 main-session: marked fixed; monster_type and alignment done: Combatant's TypedDict says MonsterType | None and Alignment | None (only combatant_from_stat_block writes them, from ExtendedCombatantData's Optional enums; players and Wild Shape forms don't set them, and a reopened fight rebuilds monsters from code). gates.creature_type_of converts the member with no try/except; More Info reads .value; test_save_gates sets MonsterType members, not text.

### CS-056 · 'Down at 0 Hit Points' / 'out of the fight' is written out separately in arena, ranges and cover, guarding an int hp with isinstance
- **Status:** fixed · 2026-12-09 · uncommitted
- **Kind:** duplication
- **Area:** combat-simulator
- **Where:** `combat/arena/arena.py:239`, `combat/arena/ranges.py:190`, `combat/arena/cover.py:99`, `combat/lasting_effects/triggers.py:611`

What: arena._out_of_the_fight is 'Incapacitated, or hp <= 0'; ranges' close-combat check (Disadvantage for a ranged attack with an enemy within 5 feet) inlines the same two tests rather than calling it; cover._in_the_way repeats the hp half. All three guard with `isinstance(hp, (int, float)) and hp <= 0` although the Combatant TypedDict has "hp": Required[int]. triggers.is_down is a different rule (dead: 0 HP and not making death saves, or three failures) with a similar name.

Why fragile: change who blocks or threatens (a creature at 0 HP that is Stable, an Unconscious one that's already Incapacitated, a petrified statue as cover) in one copy and the others keep the old rule: a creature might block movement but not impose ranged Disadvantage. The isinstance guard suggests hp can be missing or text, which sends the next reader looking for a case that can't occur.

Fix: one helper next to has_condition in combat/lasting_effects/modifiers.py, e.g. out_of_the_fight(char) -> bool (Incapacitated or char["hp"] <= 0), used by arena, ranges and, for the hp half, cover (or cover uses it too if the rule is the same); drop the isinstance guards.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-09 main session (Claude Opus 5.5): marked fixed; Clean-code Arena step 2: arena.at_0_hp and out_of_the_fight read char['hp'] once; movement, reach, ranges' close combat and cover call them. triggers.is_down became has_died in Effects step 3.

### CS-057 · picker_names takes 'a combat dict or a stat block' and probes the stat block by computed getattr, but no caller passes one
- **Status:** fixed · 2026-12-14 · 0f9e7cd6
- **Kind:** two-shapes
- **Area:** combat-simulator
- **Where:** `combat/fight/monster_actions.py:231`, `combat/fight/monster_effect_text.py:515`

What: picker_names(char) (untyped) has an inner get(key) that does char.get(key) for a dict and getattr(char, key, None) otherwise, over ACTION_SECTIONS names; read_ability_fields(char, ...) passes its untyped char through with the same 'combat dict or a stat block' docstring. Both callers (monster_actions.upgrade_ability_keys and combat/tools/monster_enum_format via _with_abilities) pass a dict, so the stat-block branch is dead.

Why fragile: the dead branch is a getattr over computed names that the reflection guard doesn't list, and the docstring tells the next caller a stat block is fine; when one does pass an ExtendedCombatantData whose sections are renamed (CS-004), it silently gets no names and the ability readers miss cross-references ('uses its Rend') with no error.

Fix: annotate char: dict in both, delete the getattr branch and the 'or a stat block' wording; if a stat-block caller ever appears, give it its own small function reading the declared fields.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-14 main-session: marked in-progress
- 2026-12-14 main-session: marked open; Premise is wrong: the stat-block branch is live. tests/content/monsters/test_ability_text.py:166 passes an ExtendedCombatantData to read_ability_fields. The fix needs a typed route for that caller (e.g. one function reading the declared section fields), not just deleting the branch.
- 2026-12-14 main-session: marked in-progress
- 2026-12-14 main-session: marked fixed; picker_names and read_ability_fields take the combat dict (char: dict), and the stat-block getattr branch is gone. The one stat-block caller, test_monster_ability_text, now passes combatant_from_stat_block(monster) and reads its sections from that dict.
- 2026-12-14 main-session: marked fixed in 0f9e7cd6

### CS-058 · generate_monster_cr_distributions reads declared stat-block fields with getattr by literal and computed name (combat/tools is outside the guard)
- **Status:** fixed · 2026-12-13 · uncommitted
- **Kind:** getattr-probe
- **Area:** combat-simulator
- **Where:** `tools/monsters/generate_monster_cr_distributions.py:212`, `tools/monsters/generate_monster_cr_distributions.py:53`, `tools/monsters/generate_monster_cr_distributions.py:120`

What: extract_module does `getattr(instance, "hp_formula", "") or ""` on an ExtendedCombatantData, whose hp_formula: str = "" is declared; _avg_ability_value walks _ACTION_LIKE_FIELDS (a seventh hand copy of the section names, see CS-004) with getattr(instance, field, None). tests/codebase/test_reflection_sites.py skips combat/tools/, so neither is listed anywhere.

Why fragile: rename hp_formula (or a section) and the CR distribution report quietly treats every monster as a scaling summon with no fixed HP (or no actions), skewing the averages the balance work relies on, with no error.

Fix: instance.hp_formula directly; the section walk uses the shared section table / ability_sections() method CS-004 proposes.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-13 main-session: marked fixed; Both reads are now fields: _fixed_hp reads block.hp_formula, and monster_stats._action_like_abilities reads the six action-like sections as block.actions, block.bonus_actions, ... (pyright sees them), so _ACTION_LIKE_FIELDS and its getattr are gone (clean-code Tools step 4).

### CS-059 · Effects/modifiers._ability_bonus re-derives an ability modifier from the combatant dict beside Fight/saves.ability_modifier_of
- **Status:** fixed · 2026-12-08 · 69676af5
- **Kind:** duplication
- **Area:** combat-simulator
- **Where:** `combat/lasting_effects/modifiers.py:749`, `combat/fight/saves.py:381`

What: _ability_bonus (an ArmorClassBase's added ability modifiers) reads char['Ability Scores'][ability.short_name] and converts it itself, with an isinstance(int) guard; saves.ability_modifier_of (CS-016) does the same for the views and saves. Why fragile: a change to where a score comes from (a Wild Shape form's, a badge's) has to be made twice. saves.py imports modifiers.py, so modifiers can't import it back. Fix: move ability_modifier_of down into combat/lasting_effects (a small module of its own; modifiers.py is at its LONG_FILES cap) and have both modifiers._ability_bonus and saves.save_modifier use it.

**History**
- 2026-12-05 combat-simulator: found
- 2026-12-08 main session: marked in-progress; clean-code plan, Effects Step 3: ability_modifier_of moves down to combat/lasting_effects/ability_scores.py
- 2026-12-08 main session: marked fixed in 69676af5; ability_modifier_of in combat/lasting_effects/ability_scores.py, used by armor_class.py and Fight/saves.py

### CS-060 · The standard actions are text constants, and Movement.after is a str naming one
- **Status:** fixed · 2026-12-14 · 3f82aafe
- **Kind:** string-for-name
- **Area:** character-engine-dev
- **Where:** `combat_effects/standard_action_effects.py:50`, `combat_effects/modifiers.py:448`, `combat/arena/movement.py:52`

DODGE, DASH, DISENGAGE, ... are plain text constants, and Movement.after: str = "" names the action a Movement counts after (Charger's Dash, the Disengage feat). Arena step 4 made both feats and movement._in_force use the DASH/DISENGAGE constants instead of literals, but nothing stops a typo like after="Dashed": the Movement then never counts, silently. Fix: a StandardAction StrEnum in StandardActions.py (values unchanged, so logs and stored text still compare equal), Movement.after: StandardAction | None, and the constants' users moved to it.

**History**
- 2026-12-09 main session (clean-code Arena step 4): found
- 2026-12-14 main-session: marked in-progress
- 2026-12-14 main-session: marked fixed; StandardAction StrEnum in combat_effects/standard_action.py (its own module, as StandardActions imports CombatModifiers). Movement.after is StandardAction | None, decoded through _ENUMS, and MOVEMENT_AFTER is built from members. take_actions, STANDARD_ACTION_RULES and _action take members, and every user moved off the text constants. CombatCondition keeps a StandardAction as its text, as it does a Condition. HIDDEN stays a text constant: it's a badge, not an action.
- 2026-12-14 main-session: marked fixed in 3f82aafe

### CS-061 · areas.side_name reads a wall's direction from cell coordinates, the one place outside geometry that does
- **Status:** fixed · 2026-12-14 · 8b455d5d
- **Kind:** duplication
- **Area:** combat-simulator
- **Where:** `combat/arena/areas.py:349`

side_name computes dx, dy = end.col - aim.col, end.row - aim.row to name the way a wall's damaging side faces. Everything else in combat/arena goes through geometry's GridShape (cell centres, crossed, neighbours), so a new grid shape (hex) needs no change there; this function would quietly name the wrong side on one. Found by the code-reviewer pass that closed the Arena clean-code area. Fix: work the direction out from shape.center(aim) and shape.center(end), as areas.py does for every other direction, so the screen direction it names is the one drawn.

**History**
- 2026-12-09 main session (Claude Opus 5.5): found
- 2026-12-14 main-session: marked fixed; side_name takes settings and reads the wall's direction from shape.center() of its ends, like side_of; the 'one exception' wording is gone from areas.py's and geometry.py's docstrings.
- 2026-12-14 main-session: marked fixed in 8b455d5d

### CS-062 · Character.character_name is Optional even on a validated Character, so every reader handles a None that can't happen
- **Status:** fixed · 2026-12-14 · e617d2c1
- **Kind:** other
- **Area:** character-engine-dev
- **Where:** `engine/character/character.py:95`, `combat/fight/summoning.py:333`, `combat/encounters/campaign.py`

A finished Character always has a name (_validate_sources requires it), but the property is Optional[str] because CharacterSources holds sources Optional while a build is in progress. Once Campaign.players was typed list[Character], pyright flagged each reader: Combat handles it with 'or ""' (summoning.py:333), a loud check (Campaign.member_names) or an 'is None' test (CurseOfTheLich/players.py). Fix: a validated Character exposes its name as str (the other _required sources too), so readers need no None handling.

**History**
- 2026-12-10 main session (combat clean-code plan, loose step 5): found
- 2026-12-13 main session: Campaigns Step 2 (ed8f5183): CurseOfTheLich/players.py no longer reads character_name; it leaves out Obmar's builder class. The other readers stay.
- 2026-12-14 main-session: marked fixed; Character.character_name is str: it reads through _required, so a character without a name raises MissingSource. Dropped the None handling in campaign.character_names, summoning.py ('or ""') and CharacterSheetWriters.get_output_folder. character_subclass and base_class stay Optional; the Creator's empty character may read them.
- 2026-12-14 main-session: marked fixed in e617d2c1

### CS-063 · FeatureActivation.action_type is typed 'ActionType or its text' though __post_init__ always makes it the member
- **Status:** fixed · 2026-12-14 · 712eacb1
- **Kind:** two-shapes
- **Area:** character-engine-dev
- **Where:** `engine/features/feature.py:283`

What: the dataclass field is annotated ActionType | Literal['action', 'bonus_action', 'reaction'] | None so features can write action_type="action"; __post_init__ converts the text to the member. Readers therefore see a union pyright can't narrow: combat/fight/picker/costs.py's feature_action_cost converts again with ActionType(...) only for the type checker. Why fragile: the declared type says text may reach readers; a reader that trusts it compares text, one that trusts the runtime compares members, and pyright can't tell which is right. Fix: an attrs field with converter=ActionType (or an InitVar), so the attribute's type is ActionType | None while the constructor still takes the text; then drop the conversion in costs.py.

**History**
- 2026-12-14 main-session: found
- 2026-12-14 main-session: marked in-progress
- 2026-12-14 main-session: marked fixed; FeatureActivation is an attr.define with converter=_to_action_type: it takes the text, and its action_type is ActionType | None. costs.py's feature_action_cost no longer converts it again, and FeatureCards._action_tag_html takes the member (_ACTION_LABELS is keyed by member).
- 2026-12-14 main-session: marked fixed in 712eacb1

### CS-066 · The Creator's registry puts the repo on sys.path and counts its own parents for REPO_ROOT
- **Status:** fixed · 2026-12-21 · uncommitted
- **Kind:** other
- **Area:** character-creator-gui
- **Where:** `character_creator/registry.py:19`, `character_creator/registry.py:22`

REPO_ROOT = Path(__file__).resolve().parent.parent counts folders up from the file, and ensure_repo_on_path() inserts it into sys.path at import time. A move changes the count silently: folder plan Step 7 moved builds/character_creator/ up one level and the count had to be fixed by hand (a wrong root would point GENERATED_DIR and the Load dialog at a folder outside the repo). The app is started from the repo root (run_character_creator_ui.py), so the sys.path insert does nothing there. Fix: drop ensure_repo_on_path, and take the root from a shared definition (or from the run script) instead of a parent count.

**History**
- 2026-12-20 main-session: found
- 2026-12-21 main-session: marked fixed; explicit-over-implicit Step 6: ensure_repo_on_path() and the validation subprocess's sys.path.insert went; the Creator runs from the repo root. REPO_ROOT keeps its parent count, as the tools' ROOT do (no shared definition exists).

## Won't fix

_None._
