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
- **Where:** `Model/Creatures/Combatants.py:245`, `Model/Creatures/MonsterStatText.py:121`, `Combat/Fight/monster_actions.py:33`, `Combat/Fight/monster_actions.py:220`, `Combat/Arena/arena.py:678`, `Combat/CombatUIQt/dialogs_mixin.py:626`, `Presentation/CreatureStatBlocks.py:315`, `Combat/WildShape.py:51`

What: ExtendedCombatantData's ability lists (traits, actions, bonus_actions, reactions, legendary_actions, lair_actions, mythic_actions) are written out as string tuples in each place that walks them: Combatants.__attrs_post_init__ (setattr None -> []), MonsterStatText.SPELLCASTING_SECTIONS, monster_actions.ACTION_SECTIONS and ABILITY_SECTIONS, arena._STAT_BLOCK_SECTIONS, dialogs_mixin._MONSTER_ABILITY_SECTIONS (with titles), CreatureStatBlocks (getattr(monster, attribute_name) over (name, label) pairs, also for the three damage_* lists at :292) and WildShape._STAT_BLOCK_KEYS. Some are deliberate subsets (the turn panel shows no traits; reach only reads attacks), but nothing says which are subsets and which are meant to be all of them.

Why fragile: add a section (a 'Villain Actions' list) or rename one, and every copy that should have it silently skips it: its abilities give no picker row, no reach, no spellcasting text, no info-panel section, no Wild Shape copy. The names are strings fed to getattr/char.get, so pyright and rename tools don't see them, and guard test G doesn't list a computed-name getattr.

Fix: one table next to ExtendedCombatantData, e.g. ABILITY_SECTIONS: tuple[tuple[str, str], ...] = (('traits', 'Traits'), ('actions', 'Actions'), ...) plus named subsets derived from it (ACTION_SECTIONS = sections minus traits/lair/mythic), and a method monster.ability_sections() -> list[tuple[str, list[MonsterAbility]]] that reads the fields directly. CreatureStatBlocks then loops `for label, entries in (("Vulnerabilities", monster.damage_vulnerabilities), ...)` with plain attribute reads instead of getattr by name.

**History**
- 2026-12-05 code-smell-hunter: found

### CS-005 · Roll mode is the text 'Neutral'/'Advantage'/'Disadvantage' across the combat code, not DiceRollCondition
- **Status:** open
- **Kind:** string-for-name
- **Area:** combat-simulator
- **Where:** `Combat/CombatUIQt/rolls_mixin.py:13`, `Combat/Fight/saves.py:389`, `Combat/Fight/saves.py:50`, `Combat/CombatUIQt/use_cast/form.py:255`, `Combat/CombatUIQt/use_cast/dialog.py:697`, `Combat/CombatUIQt/window_mixin.py:521`, `Combat/CombatUIQt/cards_mixin.py:352`

What: a d20 mode travels as a bare string: RollPlan.mode and FormValues.mode are `str = "Neutral"`, saves.ROLL_MODES is a tuple of the three words, the window's combo box adds them by text, and readers compare `mode == "Advantage"`, `plan.mode != "Neutral"` (about 15 sites in Combat/CombatUIQt and Combat/Fight). Core.Definitions.DiceRollCondition already has exactly these three values (and the model's RollMode enum says the same thing for modifiers).

Why fragile: a typo or a changed label ('Adv.', 'advantage') is never reported: saves._roll_d20 falls through to `first`, so Advantage silently becomes a straight roll, and rolls_mixin._roll_d20 treats anything not 'Neutral' or 'Advantage' as Disadvantage. Renaming the combo's display text would change the rules.

Fix: type mode as DiceRollCondition everywhere (RollPlan.mode, FormValues.mode, _roll_d20(mode: DiceRollCondition)); the combo stores the enum as item data (addItem(c.value, c)) and reads currentData(); comparisons become `is DiceRollCondition.ADVANTAGE`. It's a str enum, so the log text and labels stay the same.

**History**
- 2026-12-05 code-smell-hunter: found

### CS-006 · A logged event's action and value are untyped: each Action's payload shape lives only in its writer and in apply_replay_action
- **Status:** open
- **Kind:** untyped-param
- **Area:** combat-simulator
- **Where:** `Combat/CombatUIQt/logging_mixin.py:111`, `Combat/CombatUIQt/state.py:755`, `Combat/Fight/log.py:214`

What: _log_event(text, ..., action=None, value=None) takes the Action and its payload untyped, and apply_replay_action(char, action: str, value) reads the payload back by literal keys per action (value["hp_delta"], value["temp_delta"], value["dmg"], value.get("knockout"), value["heal"], ...). The writers (Combat/Fight/damage.py:293, cascade.py:210, ...) build those dicts by hand. `action` is typed `str` on the reader although every writer passes the Action enum. The value is a dict for some actions, a name string for others (REGAIN_FEATURE_CHARGE gets the feature name).

Why fragile: these dicts are written into the player log on disk and replayed on every later run. Renaming or adding a key in one writer isn't seen by pyright; the replay then raises KeyError on the next start (for []) or silently drops the effect (for .get), far from the change, and old logs keep the old shape forever.

Fix: one small frozen record per action that carries data (DamageLogged(hp_delta, temp_delta, dmg, damage_type, knockout), Healed(heal), ...) with to_dict/from_dict, a typed `action: Action` and `value: LoggedValue | str | None` on _log_event, and apply_replay_action dispatching on the record type. The JSON stays the same, so old logs still load.

**History**
- 2026-12-05 code-smell-hunter: found

### CS-007 · FeatureUses' rest cadence is free text ('long rest', 'short or long rest') that the code parses and matches back
- **Status:** open
- **Kind:** string-for-name
- **Area:** character-engine-dev
- **Where:** `Model/Content/Feature.py:45`, `Model/Content/Feature.py:175`, `Combat/Fight/rests.py:38`, `Combat/CombatUIQt/rest.py:115`

What: FeatureUses.regain_all_on is display text ('long rest' 211 times, 'short or long rest' 40, also '1d4 long rests', 'Wild Shape use') and regain_x_on is (count, text). regained_on_from_uses turns the text into a RegainedOn by substring search ('short' in cadence -> SHORT_REST, 'initiative' -> INITIATIVE_ROLL), and the combat UI's short rest matches regain_x_on[1] against the log note it happens to write: rests.regain_feature_uses(..., rest="short rest") compares `partial[1] == rest`, with rest.py passing note="short rest".

Why fragile: the card label is also the rule. Write regain_x_on=(1, "Short Rest") or (1, "short rest or when you roll Initiative") and the short rest quietly gives back every use instead of one; a label like 'a Short Rest (not a Long one)' parses as SHORT_OR_LONG_REST. Changing the log note's wording changes which features regain. Nothing reports any of it.

Fix: give FeatureUses a RegainedOn (regain_all_on: RegainedOn | None, regain_x_on: tuple[int, RegainedOn] | None) plus an optional free-text label for the odd cadences ('1d4 long rests'), render the card text from the enum, and have regain_feature_uses compare RegainedOn values instead of the note text. regained_on_from_uses then disappears.

**History**
- 2026-12-05 code-smell-hunter: found

### CS-008 · Six hand-written attrs-to-JSON codecs with different rules, and a field-name type table for modifiers
- **Status:** open
- **Kind:** duplication
- **Area:** character-engine-dev
- **Where:** `Model/Content/CombatArea.py:191`, `Model/Content/CombatGates.py:234`, `Model/Content/CombatModifiers.py:902`, `Model/Content/CombatModifiers.py:859`, `Model/Content/CombatTriggers.py:258`, `Model/Content/CombatEffect.py:844`, `Model/Creatures/MonsterAbilities.py:162`

What: each combat model class writes its own 'fields not at their default, enums as values' encoder: CombatArea.to_dict and _gate_to_dict turn a tuple into [item.value ...] (so a tuple of anything but enums breaks), modifier_to_dict also knows Dice, CombatTrigger.to_dict knows neither Dice nor nested records, CombatEffect._compact knows all of them, MonsterAbilities._plain knows MonsterCast. Exceptions are keyed by field-name strings (`field.name != "gives"`, `!= "event"`, `== "combat_effects"`, `== "cantrip"`). On the way back, modifier_from_dict validates through hand-written _PLAIN/_ENUMS/_ENUM_LISTS tables that map ~50 field names to types, a second copy of the attrs annotations (MonsterAbility.from_dict already uses typing.get_type_hints instead).

Why fragile: add a Dice field to CombatTrigger or a tuple-of-records field to CombatArea and to_dict writes an object json can't encode: the fight fails when it saves, not when the field is added. Add a field to any modifier and saving works, but loading a saved fight raises KeyError from `_PLAIN[name]` (not even the ValueError the function promises). No test checks _PLAIN against the modifier classes.

Fix: one shared encoder in one module (CombatEffect._compact's rules: Dice -> str, Enum -> value, tuple -> list, attrs record -> dict without defaults) with an `always=` set of field names to keep, used by all six; and decode modifiers from typing.get_type_hints(cls) the way MonsterAbility.from_dict does, deleting the three tables. A round-trip test over every class (to_dict then from_dict equals the original) catches the next field.

**History**
- 2026-12-05 code-smell-hunter: found

### CS-016 · Each combat view re-derives ability modifiers and save bonuses from the combatant dict; one looks Dexterity up under four spellings
- **Status:** open
- **Kind:** duplication
- **Area:** combat-simulator
- **Where:** `Combat/CombatUIQt/cards_mixin.py:806`, `Combat/CombatUIQt/dialogs_mixin.py:362`, `Combat/CombatUIQt/player_view.py:224`, `Combat/CombatUIQt/turns_mixin.py:203`, `Combat/Fight/saves.py:379`

What: Combat/Fight/saves.save_modifier(char, ability) is the rule the rolls use (the listed saving throw, else the ability modifier of the score). The creature card (_add_ability_rows: `saving_throws.get(name, mod)`, `name[:3].upper()`), the info panel (_add_ability_score_table: `saves.get(key, mod)`) and the Player Screen (_ability_scores_text) each re-implement it, and TurnsMixin._dex_mod tries the keys "DEXTERITY", "Dexterity", "Dex", "DEX" although BasicCombatantData normalizes every key to the short name ("DEX") and raises on anything else.

Why fragile: change how a save bonus is found (a badge's save bonus, proficiency kept elsewhere, a Wild Shape form's own saves) in save_modifier and the cards, the panel and the Player Screen keep showing the old number while the roll uses the new one. _dex_mod's extra spellings suggest shapes that can't occur, so a reader 'fixes' new code the same way.

Fix: an ability_modifier_of(char, ability) next to save_modifier in Combat/Fight/saves.py, used by all four views and by initiative (`ability_modifier_of(char, "DEX")`), and delete _dex_mod's key loop.

**History**
- 2026-12-05 code-smell-hunter: found

### CS-017 · The save DC formula 8 + modifier + Proficiency Bonus is written by hand about 40 times; only the spell DC uses SPELL_SAVE_DC_BASE
- **Status:** open
- **Kind:** duplication
- **Area:** character-engine-dev
- **Where:** `Model/Content/WeaponMasteryEffects.py:135`, `Model/Content/UnarmedStrikeEffects.py:66`, `Core/Rules.py:103`

What: Core/Rules.py has SPELL_SAVE_DC_BASE = 8 and the Spellcasting ledger uses it, but every other save DC is spelled out: Topple's `dc=8 + modifier + character.get_proficiency_bonus()`, unarmed_strike_dc's `8 + weapon.attack_ability_modifier(character) + character.get_proficiency_bonus()` (the same formula twice in Model/Content), and about 40 more `8 + ... + proficiency_bonus` in CharacterContent (27 files: feats, maneuvers, species breath weapons, subclass features).

Why fragile: the house rule is 'Core/Rules constants instead of magic numbers', and the formula is one rule written 40 ways. A rule change (a homebrew DC bonus, an item that raises all your save DCs as some do for spell DCs) has to find every copy; the ones missed keep the old DC on the sheet and in the combat picker with nothing to flag them.

Fix: `def save_dc(modifier: int, proficiency_bonus: int) -> int: return SAVE_DC_BASE + modifier + proficiency_bonus` in Core/Rules.py (rename the constant SAVE_DC_BASE, keep SPELL_SAVE_DC_BASE as an alias if wanted), used by Topple and unarmed_strike_dc first; the CharacterContent copies can move over in one mechanical pass checked by the build snapshots (no output change).

**History**
- 2026-12-05 code-smell-hunter: found

### CS-018 · The sheet writer unpacks the character into 20 locals and passes them positionally to page writers with up to 23 parameters
- **Status:** open
- **Kind:** unclean-code
- **Area:** character-engine-dev
- **Where:** `Presentation/CharacterSheetWriters.py:1442`, `Presentation/CharacterSheetWriters.py:1641`, `Presentation/CharacterSheetWriters.py:1837`, `Presentation/CharacterSheetWriters.py:1997`

What: write_character_sheet reads armors, weapons, weapon_masteries, fighting_styles, invocations, spells, equipment entries, proficiencies, name, class, subclass, gold and size off the Character into locals (from both `data` and `character`, which are the same object: character = data.validate() returns self), then calls _write_full_page with 23 positional arguments, _write_character_page with 15 and _write_items_page with 12, each of which could read the same values from the Character it is also given.

Why fragile: neighbours of the same type are swapped silently: `weapons, weapon_masteries` are both list[AbstractWeapon], `armor_proficiencies, weapon_proficiencies` are both collections; swap two in one call and a page shows mastery weapons in the attack list with no type error. Adding a section means threading a new value through three signatures and three call sites in the right position. Two names for one object make a reader look for a difference that isn't there.

Fix: drop `data` (use `character` throughout), and let each page writer take (path, page_path, pages, character, options) and read what it needs from character; keep only the values computed here (text_features, the per-level buckets) as keyword arguments.

**History**
- 2026-12-05 code-smell-hunter: found

### CS-020 · Spell cards recover a subclass's name by regex-parsing feature origin labels, with FeatureCards' private pattern
- **Status:** open
- **Kind:** string-for-name
- **Area:** character-engine-dev
- **Where:** `Presentation/SpellCards.py:38`, `Presentation/SpellCards.py:4`, `Presentation/FeatureCards.py:25`, `Model/Records/GrantStamp.py:43`

What: _subclass_label finds 'Light Domain Cleric' by scanning the character's subclass features, matching each origin against FeatureCards._LEVEL_LABEL (imported across modules though private) and checking `match.group(1).endswith(class_name)`; failing that, it turns GrantStamp.granted_by (the class as text) back into a CharacterClass with try/except ValueError and builds '<subclass> <class>'. Feature cards use the same regex to rewrite origins (_label_for).

Why fragile: origin is the player-facing label (CLAUDE.md: a category, not data), but here it is the only source of the subclass's display name. Reword an origin ('Light Domain (Cleric) Level 3'), or give a subclass whose name doesn't end with the class name, and spell cards quietly fall back to the short name; the two cards for one subclass then disagree. A granted_by that isn't a class value is silently None.

Fix: give the subclass its display name as data (the subclass enum or the builder records 'Light Domain Cleric' once, e.g. a ClassLevels.subclass_label(character_class)) and read it in both card modules; GrantStamp.granted_by for a class grant can carry the CharacterClass. Then _LEVEL_LABEL is only FeatureCards' own label rewriting.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-05 character-engine-dev: marked in-progress
- 2026-12-05 character-engine-dev: marked open; Stopped: no structured subclass display name exists. 'Light Domain Cleric' is only in feature origin text and the names are irregular ('Path Of The Elements Barbarian', 'Aberrant Sorcerer' vs 'Lunar Sorcery Sorcerer', Monk Shadow shows 'Shadow Monk' in 2 builds and 'Warrior of Shadow Monk' in 1). Recording it needs ClassBuilder._grant_levels/Model/Grants.py (stamp) and a per-subclass label (ClassLevels or subclass builders), all outside this task's scope

### CS-021 · Hit-chance tables (the three roll modes, the AC 10-25 range, the 5% colour bucket) are written out three times
- **Status:** open
- **Kind:** duplication
- **Area:** character-engine-dev
- **Where:** `Presentation/WeaponCards.py:360`, `Presentation/CharacterSheetWriters.py:549`, `Presentation/CharacterSheetWriters.py:563`, `Model/Content/Weapon.py:373`, `Presentation/Html.py:1153`

What: the weapon card's 'Hit % by AC' table, the save-DC failure table and the spell-attack table each build their own rows: the weapon and spell-attack tables each define the ('Normal', NEUTRAL), ('Adv.', ADVANTAGE), ('Disadv.', DISADVANTAGE) list, `range(10, 26)` is in Weapon.calculate_hit_probabilities and again in the spell table, and all three write the `round(pct / 5) * 5` bucket into data-pct, which has to match the data-pct="100"..."0" selectors in Html.py's CSS.

Why fragile: change the AC range or the rounding in one table and the others drift (the weapon and spell tables then cover different ACs on the same sheet); change the bucket size and the cells lose their colour because the CSS lists only multiples of 5, with no error.

Fix: Presentation helpers `hit_table_html(rows: list[tuple[str, list[float]]], acs)` and `pct_cell(prob) -> str` (one place for the bucket, next to the CSS that reads it), plus ROLL_MODE_LABELS and AC_RANGE constants shared with Weapon.calculate_hit_probabilities.

**History**
- 2026-12-05 code-smell-hunter: found

## Fixed

### CS-001 · CombatEffect's _is_rules_condition duplicates modifiers.py's rules_condition
- **Status:** fixed · 2026-11-21 · uncommitted
- **Kind:** duplication
- **Area:** combat-simulator
- **Where:** `Model/Content/CombatEffect.py:93 _is_rules_condition`, `Combat/Effects/modifiers.py:62 rules_condition`

Found in review of plan step 3.3. CombatCondition refuses modifiers on a rules condition and needs the same name rule the simulator uses, but Model can't import Combat, so the rule is written twice. If one changes (e.g. how a longer name is matched), the two disagree. Fix: move rules_condition into Model/Content/RulesConditions.py (beside CONDITION_RULES) and have both import it; that touches RulesConditions.py, which was off-limits for 3.3.

**History**
- 2026-11-10 combat-simulator: found
- 2026-11-21 main session (Claude Opus 5.5): marked fixed; rules_condition moved to Model/Content/RulesConditions.py; CombatCondition uses it and Combat/Effects/modifiers.py re-exports it, so existing imports still work
- 2026-12-05 main session (Claude Opus 5.5): moved here from DI-072

### CS-002 · Feature hooks get None where a CharacterView is declared
- **Status:** fixed · 2026-12-04 · uncommitted
- **Kind:** two-shapes
- **Area:** combat-simulator
- **Where:** `Combat/Effects/always_on.py:79`, `Combat/Fight/attack_action.py:29`, `Combat/Fight/auras.py:72`

combat_modifiers, attacks_per_attack_action and aura (Model/Content/Feature.py) are typed to take a CharacterView, but the combat code passes char.get('_stat_block'), which is None for a combatant with features and no sheet (tests build those; in the app only players have _feature_objects, always with a Character sheet). The old getattr probes hid this from pyright; Phase 1.1 of Notes/getattr-cleanup-plan.md made the calls plain and pyright now reports 3 reportArgumentType errors. Fragile because a feature override that reads its character crashes on None with no type warning. Fix options: hooks take CharacterView | None; or features_of yields (sheet, features) and skips hooks without a sheet, with the tests giving their fakes a sheet.

**History**
- 2026-12-02 claude-main-session: found
- 2026-12-02 claude-main-session: marked in-progress; In getattr-cleanup-plan.md, phase 2 (step 2.6)
- 2026-12-04 claude-main-session: marked fixed; Q7 as suggested: combat_modifiers, attacks_per_attack_action and aura take CharacterView | None on Feature and its 23 overrides; Aura of Protection gives no aura without a sheet. Pyright: the 3 errors are gone (getattr-cleanup-plan R5)
- 2026-12-05 main session (Claude Opus 5.5): moved here from DI-133

### CS-003 · Feat spell choices typed str instead of the spell enums they allow
- **Status:** fixed · 2026-12-04 · uncommitted
- **Kind:** string-for-name
- **Area:** character-engine-dev
- **Where:** `CharacterContent/Features/CharacterFeats/OriginFeats.py:330`, `CharacterContent/Features/CharacterFeats/GeneralFeats.py:3500`, `CharacterContent/Features/CharacterFeats/EpicBoon.py:402`

Feats that let a player choose a spell (Magic Initiate and its per-class subclasses, Aberrant Dragonmark-style feats, Epic Boon of Spell Recall, ...) take spell: str / cantrip_1: str and check or convert by hand (_resolve_spell_enum, 'in list(Enum)'). Fragile: pyright can't check a build's pick, and the Character Creator shows a free-text box (EditorKind.STR). Fix, as done for Fey Touched and Shadow Touched (getattr-cleanup-plan R3): type the parameter as the StrEnum(s) it allows (a module alias like FeyTouchedSpell = DivinationLevel1Spells | EnchantmentLevel1Spells), check with isinstance, and the creator offers a dropdown. Check each feat's builds still pass enum members first.

**History**
- 2026-12-02 claude-main-session: found
- 2026-12-02 claude-main-session: marked in-progress; In getattr-cleanup-plan.md, phase 3 (step 3.4)
- 2026-12-04 claude-main-session: marked fixed; Every feat spell choice is an Annotated[SpellPick, LIST] checked with LIST.pick() (spell-identity-plan steps 4-6). Magic Connoisseur, the last one typed str, now picks from (CLERIC | DRUID | WIZARD)[1] and [2].
- 2026-12-05 main session (Claude Opus 5.5): moved here from DI-135

### CS-009 · Weapons and armor build themselves before Item.__init__ runs, then pass their own fields back to it
- **Status:** fixed · 2026-12-05 · uncommitted
- **Kind:** unclean-code
- **Area:** equipment-inventory
- **Where:** `Model/Content/Weapon.py:68`, `Model/Content/Armor.py:46`, `Model/Content/Item.py:56`, `Model/Content/Item.py:76`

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
- **Where:** `Model/Content/Improvements.py:786`, `Model/Content/Improvements.py:806`, `Model/Content/Improvements.py:857`

What: the base `def apply(self, item, /) -> None` leaves item bare, and SetItemName, AddItemDescription, SetItemDescription, SetItemValue, SetItemHomebrew and Reskin assign item.name, item.description_text, item.value, item.is_homebrew on it. The base docstring lists the attribute names it relies on as text. (The engine-simplification plan's step 15 named this override mismatch; the base is still untyped.)

Why fragile: an assignment through an untyped parameter is worse than a read: a typo (`item.descripton_text = ...`) or a rename of description_text on Item creates a new attribute silently, and the card keeps the old text. Nothing fails.

Fix: type it. Model/Content/Item.py already imports Improvements, so use a small Protocol in Improvements.py (class Improvable(Protocol): name: str; description_text: str; value: float | None; is_homebrew: bool) for the base and these six, or a TYPE_CHECKING import of Item; WeaponImprovement/ArmorImprovement keep their narrower AbstractWeapon/AbstractArmor.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-05 equipment-inventory: marked in-progress
- 2026-12-05 equipment-inventory: marked fixed; ItemImprovement is Generic[ItemT] (contravariant, bound Item via TYPE_CHECKING); the six generic ones are ItemImprovement[Item] with apply(item: Item, /); Item.add_improvement takes ItemImprovement[Self], add_weapon/armor_improvement take ItemImprovement[AbstractWeapon/AbstractArmor]. CharacterContent base classes follow-up logged separately.
- 2026-12-05 main session (Claude Opus 5.5): Follow-up: the TYPE_CHECKING import of Item (test_layering forbids it) removed by moving ItemImprovement into Model/Content/Item.py and SetItemName..Reskin into new Model/Content/ItemImprovements.py

### CS-011 · CombatAdjustments types the sheet and the feature as object or a bare Iterable, and AdjustContext.character is never read
- **Status:** fixed · 2026-12-05 · uncommitted
- **Kind:** untyped-param
- **Area:** character-engine-dev
- **Where:** `Model/Content/CombatAdjustments.py:167`, `Model/Content/CombatAdjustments.py:482`, `Model/Content/CombatAdjustments.py:520`, `Model/Content/CombatAdjustments.py:123`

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
- **Where:** `Combat/CombatUIQt/arena_mixin.py:440`, `Combat/CombatUIQt/arena_mixin.py:631`, `Combat/CombatUIQt/arena_mixin.py:674`, `Combat/CombatUIQt/arena_mixin.py:771`

What: self._area_targeting: dict | None is built in two places: placing an area (pick, source, what, read, range, about, rules, ends, wall_ft, ring_ft, side_ft, ...) and moving a kept one (pick, source, what, read, range, about, move, from). About 25 readers in arena_mixin.py use request["range"] for keys both have and request.get("move"), request.get("rules"), request.get("side_ft"), request.get("from") for keys only one has, and mutate it (`self._area_targeting["ends"] = []`).

Why fragile: which keys exist depends on which of the two builders ran, and the only record of that is the .get calls. Add a key to one builder and read it with [] in shared code, and the other mode raises KeyError mid-click; misspell a key in a .get and it's silently None (a move treated as a placement). The combatant dict has a TypedDict schema and a test; this one has neither.

Fix: an @dataclass AreaRequest(pick, source, what, read, range_ft, about) with a `move: MoveRequest | None` (key, from_cell) and the wall fields as typed optionals (or two subclasses, PlaceArea and MoveArea, branched with isinstance). Readers use attributes; pyright then checks every one.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-05 combat-simulator: marked in-progress
- 2026-12-05 combat-simulator: marked fixed; _area_targeting is an AreaRequest dataclass (new Combat/CombatUIQt/area_request.py) with typed wall fields and move: AreaMove | None; readers use attributes, test reads request.move.key

### CS-013 · `answers` is typed object on the trigger-row apply path, though it is always an Outcome or None
- **Status:** fixed · 2026-12-05 · uncommitted
- **Kind:** untyped-param
- **Area:** combat-simulator
- **Where:** `Combat/CombatUIQt/conditions_mixin.py:522`, `Combat/CombatUIQt/state.py:403`, `Combat/Fight/picked.py:100`

What: _apply_row(..., answers: object = None) (and its state.py stub) passes firing.outcome through to picked_effect(..., answers: object = None), which checks `isinstance(answers, AttackOutcome)` and otherwise drops it. The only caller (turn_panel_mixin.py:1051) passes a Firing's outcome, which is Combat.Effects.triggers.Outcome (a union of eight outcome classes). getattr-cleanup-plan step 2.4 asked for the real type here; the isinstance went in but the annotation stayed object.

Why fragile: anything can be passed and is silently ignored: pass the Firing itself, or a dict from a log, and a Critical Hit's Sneak Attack rolls its dice once, with no error. Renaming AttackOutcome.critical or .attacker isn't checked at the call sites that build the value.

Fix: `answers: Outcome | None = None` on all three (import Outcome from Combat.Effects.triggers under TYPE_CHECKING if the import cycles); the isinstance check for AttackOutcome stays, since only an attack outcome counts.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-05 combat-simulator: marked in-progress
- 2026-12-05 combat-simulator: marked fixed; answers: Outcome | None on ConditionsMixin._apply_row, its state.py stub and picked_effect; the AttackOutcome isinstance stays

### CS-014 · A player's feature description that raises is swallowed by `except Exception: pass` in the info panel; its stat-block parameter is untyped
- **Status:** fixed · 2026-12-05 · uncommitted
- **Kind:** swallowed-exception
- **Area:** combat-simulator
- **Where:** `Combat/CombatUIQt/dialogs_mixin.py:609`, `Combat/CombatUIQt/dialogs_mixin.py:593`, `Combat/CombatUIQt/dialogs_mixin.py:438`, `Combat/CombatUIQt/dialogs_mixin.py:477`, `Combat/CombatUIQt/dialogs_mixin.py:546`, `Combat/CombatUIQt/dialogs_mixin.py:555`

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
- **Where:** `Combat/CombatUIQt/encounters_mixin.py:118`, `Combat/CombatUIQt/map_painter.py:864`

What: CombatScenario.members_taking_part raises KeyError for a `players` entry that matches no party member or several. _encounter_players catches it and falls back to the log's list; the map painter's roster catches it and shows no players at all. Neither tells the GM.

Why fragile: KeyError is also what any dict lookup raises, so a bug inside members_taking_part or split_taking_part (a missing key) is swallowed the same way, and a misspelled name in a scenario config produces a map with no player start cells and no message. The cause (the config) and the symptom (an empty painter) are far apart.

Fix: raise a named error (class UnknownMember(ValueError) in Combat/Scenario.py) and catch only that, showing its text in the status line; or validate the scenario's players once when the campaign loads, so these call sites never see the error.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-05 combat-simulator: marked in-progress
- 2026-12-05 combat-simulator: marked open; Not fixed: the named error must be raised by Combat/EncounterConfig.py resolve_players (or Scenario.py), both outside this run's scope; UI sites unchanged
- 2026-12-05 main session (Claude Opus 5.5): marked fixed; resolve_players/_ally_matches raise UnknownPlayer(KeyError); encounters_mixin and map_painter catch only that and show it in the status line

### CS-019 · The [BOXES:]/[RESET:]/[CURRENT:] text-sentinel path is dead but still runs on every description and duplicates render_slot_boxes
- **Status:** fixed · 2026-12-05 · uncommitted
- **Kind:** unclean-code
- **Area:** character-engine-dev
- **Where:** `Presentation/Html.py:56`, `Presentation/Html.py:48`, `Presentation/Html.py:268`, `Utils/StringUtils.py:71`

What: Utils/StringUtils.add_boxes, which wrote '[BOXES:n]' lines into description text, has no callers, and no content or data file contains a sentinel. Yet Html.boxes_to_html (97 lines with three nested parsers) is still called on six kinds of text (feature, invocation, armor, weapon property/mastery/notes, spell and tool descriptions), bold_lead_ins keeps a special case for reset sentinel lines (_is_reset_sentinel_line), and add_boxes and render_slot_boxes each carry their own copy of the regain_x_on validation and the 'regain N boxes on a ..., all on a ...' label text.

Why fragile: a reader changing how uses render has to work out that one of the two paths is dead; a fix to the label wording or validation lands in one copy and not the other. And a description line that happens to read '[RESET:...]' or '[CURRENT:...]' is dropped from the card (boxes_to_html skips bare sentinel lines).

Fix: delete add_boxes, the BOXES_/RESET_/CURRENT_ constants, boxes_to_html and _is_reset_sentinel_line, and replace the six boxes_to_html(x) calls with x; render_slot_boxes stays the one renderer. The build snapshots should be byte-identical.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-05 character-engine-dev: marked in-progress
- 2026-12-05 character-engine-dev: marked in-progress; In-scope part done: add_boxes, the sentinel constants, the parsers and _is_reset_sentinel_line are gone; boxes_to_html is now a documented no-op. Left: drop its 13 calls in Presentation/ArmorCards.py, CharacterSheetWriters.py, FeatureCards.py, SpellCards.py, WeaponCards.py (outside this task's scope), then delete it
- 2026-12-05 main session (Claude Opus 5.5): marked fixed; Finished: the 15 Html.boxes_to_html calls in ArmorCards, CharacterSheetWriters, FeatureCards, SpellCards, WeaponCards unwrapped and the no-op function deleted

### CS-022 · Slot tables are indexed by level - 1, so a caster at level 0 silently gets the level-20 row
- **Status:** fixed · 2026-12-05 · uncommitted
- **Kind:** other
- **Area:** character-engine-dev
- **Where:** `Core/SpellcastingRules.py:152`, `Core/SpellcastingRules.py:164`, `Core/SpellcastingRules.py:107`, `Core/SpellcastingRules.py:101`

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
- **Where:** `Model/Creatures/Combatants.py:139`, `Combat/PlayerCombatant.py:47`

What: as_dict(self, character=None) has no callers (the as_dict calls in EncounterDifficulty.py are on a different class), its `character` parameter is never used, and it builds a combatant dict that differs from the real one in Combat/PlayerCombatant.py: no '<name> (<type>)' naming, conditions as enums instead of their values, no death-save keys, no initiative_group/hidden flags.

Why fragile: it looks like the way to turn a stat block into a combatant, so the next person who needs one (a test, a summon path) calls it and gets a dict the fight half-understands: enum conditions where text is expected, missing keys that Combat/Fight/combatant.py's TypedDict marks Required. Its redundant `x if x is not None else []` also contradicts __attrs_post_init__, which already makes them lists.

Fix: delete as_dict; anything that needs a combatant dict calls PlayerCombatant's builder.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-05 combat-simulator: marked in-progress
- 2026-12-05 combat-simulator: marked fixed; Deleted the dead BasicCombatantData.as_dict; combatant_from_stat_block in PlayerCombatant.py stays the one builder

### CS-024 · Dense comprehensions in the Use / Cast dialog: a walrus inside a two-level generator, a three-level one with a nested all()
- **Status:** fixed · 2026-12-05 · uncommitted
- **Kind:** clever-not-simple
- **Area:** combat-simulator
- **Where:** `Combat/CombatUIQt/use_cast/dialog.py:1090`, `Combat/CombatUIQt/use_cast/dialog.py:1803`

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
- **Where:** `Model/Character.py:404`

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
- **Where:** `Combat/CombatUIQt/dialogs_mixin.py:1065`, `Combat/CombatUIQt/dialogs_mixin.py:1090`, `Combat/CombatUIQt/dialogs_mixin.py:1143`, `Combat/CombatUIQt/dialogs_mixin.py:1151`

What: in _show_statistics a column is (header, key) where key is either a flat stats key or a (dict_key, name) tuple, decoded by _column_value's isinstance(key, tuple); categories are (label, columns_fn) where three columns_fn are `lambda *_: damage_columns` ignoring both arguments; _stats_for(characters, stats_dict_or_none, char) never reads `characters`.

Why hard: the reader has to find _column_value to learn the key has two shapes, and the lambdas hide that most categories are fixed lists; adding a column kind (a per-damage-type healing column, a ratio) means a third key shape and another isinstance. The refactor plan's step 7 will move this dialog; this is what to simplify when it does.

Fix: a small `@dataclass(frozen=True) class StatColumn: header: str; key: str; name: str | None = None` with a value(stats) method, categories as (label, list[StatColumn] | Callable[[list[dict], dict | None], list[StatColumn]]) where only Conditions and Spells are callables, and drop the unused parameter.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-05 combat-simulator: marked in-progress
- 2026-12-05 combat-simulator: marked fixed; StatColumn dataclass (new Combat/CombatUIQt/stat_columns.py) with value(stats); categories are built per tab by _categories() (no lambdas); _stats_for drops the unused characters param; dialog labels identical to HEAD

### CS-027 · WeaponImprovement/ArmorImprovement subclass bare ItemImprovement, so their item type is Unknown
- **Status:** fixed · 2026-12-05 · uncommitted
- **Kind:** untyped-param
- **Area:** equipment-inventory
- **Where:** `CharacterContent/Items/Weapons/Improvements.py:20`, `CharacterContent/Items/Armor/Improvements.py:8`

What: since CS-010, ItemImprovement is Generic[ItemT] (contravariant, bound Item) and AbstractWeapon.add_weapon_improvement / AbstractArmor.add_armor_improvement take ItemImprovement[AbstractWeapon] / ItemImprovement[AbstractArmor]. WeaponImprovement and ArmorImprovement still subclass the bare ItemImprovement, i.e. ItemImprovement[Unknown]. Why fragile: pyright accepts any WeaponImprovement wherever any item improvement is expected (e.g. armor_improvements=[AddDamageBonus(1)] or a plain Item.add_improvement) and only fails at runtime with an AttributeError on the armor. Fix: class WeaponImprovement(ItemImprovement[AbstractWeapon]) and class ArmorImprovement(ItemImprovement[AbstractArmor]) (two lines, outside CS-010's scope), then run pyright on CharacterContent/Items and Builds.

**History**
- 2026-12-05 equipment-inventory: found
- 2026-12-05 main session (Claude Opus 5.5): marked fixed; WeaponImprovement and ArmorImprovement now subclass ItemImprovement[AbstractWeapon] / [AbstractArmor]

## Won't fix

_None._
