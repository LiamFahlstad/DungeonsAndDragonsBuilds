# Plan: declared types instead of `getattr` probes

## How to use this document

A living plan, like [explicit-attributes-plan.md](explicit-attributes-plan.md)
and [dice-object-plan.md](../done/dice-object-plan.md). Tick **Status** in the same
change as the step it records. Write better solutions into **Revisions**, move
answered **Open questions** to **Decisions**, and log bugs found on the way
with the `discovered-issues` skill. The inventory grows over time: log any
new design smell you notice in [code-smells.md](../code-smells.md) with the
`code-smells` skill, and it's triaged into a phase
(**Design smells found later**). Keep the overhead low: between edits, run
only the test files a step lists, then run the full suite once before ticking
a phase. A probe that returned its default for every object gives no error
when it goes, only a different result, so the goldens
(`tests/combat/fight/picker/test_picker_rows.py`, the build snapshots) are the real check.

## Goal

The user (2026-12-02): "In many places in the code base I have
`getattr(...)`. However, that feels like a forced solution to me. Is it not
possible to design the code to not need this? It seems very fragile and not
maintainable for example when you do variable name update."

**The problem.** `getattr(obj, "name", default)` hides the attribute name in a
string. Rename the attribute and nothing fails: pyright doesn't see the
string, the IDE's rename skips it, and at runtime the call quietly returns
its default. The feature stops working with no error. `hasattr(obj, "name")`
has the same flaw. A plain `obj.name` would raise at once, and pyright would
flag it before anything ran.

**Principle.** It's already written down in
[engine-simplification-plan.md](../done/engine-simplification-plan.md) ("No
reflection in program logic. No `getattr`/`hasattr` on our own types"), and
that plan applied it to `engine/character/character.py`, the builders and the tool
proficiencies. This plan applies it to the rest, mostly `combat/`:

- **An attribute every object of a type has is declared on the type** (with a
  default on the base class), and the parameter is annotated with that type.
  Then it's read as `obj.name`.
- **An attribute only some members of a union have is a named capability.**
  It's a base class, a Protocol or a tuple of classes, checked with
  `isinstance`, which pyright narrows on.
- **A value has one type past the boundary where it enters.** That covers a
  saved log, a scraped record and content as written. Code past that point
  doesn't ask "an enum or its text?" or "an object or its log dict?".
- **Reflection stays where it's generic by design.** Loops over
  `attr.fields(...)` / `dataclasses.fields(...)` take their names from the
  class itself, so a rename carries through. Module discovery, codegen and
  scrapers stay too.

**What this plan doesn't do.** It doesn't turn the combatant dict into a
class. The `Combatant` TypedDict ([combat/fight/combatant.py](../../combat/fight/combatant.py),
combat-ui-refactor-plan step 2) is that plan's job. Here, only the *values*
inside the dict get one type each.

## Inventory (2026-12-02)

Under `combat/`, `model/`, `sheets/`, `content/`, `rules/`,
`utils/` and `builds/` (tests not counted): **74** `getattr` with a literal
name and a default, **8** `hasattr` with a literal name, **59** `getattr` with
a computed name, and **4** `setattr`. The literal probes are the fragile ones.
The most-probed names are `value` (11), `name` (8), `is_unarmed_strike` (5),
`properties` (4), `within_ft`/`farther_than_ft` (5), `description` (3) and
`combat_effects` (2). Line numbers below are as of this date.

| Group | Smell | Where (examples) | Root cause | Fix |
|---|---|---|---|---|
| **A. Already declared** | Probing a member the type already has | `attack_action.py:35` `attacks_per_attack_action`, `:66` `gives_actions`; `auras.py:72` `aura`; `always_on.py:78` `combat_modifiers` (all on `Feature`, [Feature.py:321-475](../../engine/features/feature.py)); `weapon_rows.py:40,88,98,182`, `effect_options.py:1088`, `arena.py:693,765`, `ranges.py:115-117` (`is_unarmed_strike`, `mastery`, `properties`, `name`, `traits`, all on `AbstractWeapon`); `CombatTriggers.py:312,315,338` (`trigger`, `conditions` on `CombatEffect`); `badge_text.py:70` `hasattr(feature, "get_description")` | Parameters without a type hint, so the author couldn't tell the member is always there | Annotate, then read it plainly (Phase 1) |
| | Declared on one subclass only | `gates.py:41` `creature_type` (set on a few summon features, e.g. `PaladinEbonBladeFeatures.py:30`); `GeneralFeats.py:692` `character.weapons` (not on the `CharacterView` Protocol); `EncounterDifficulty.py:263` `cr` (only on `ExtendedCombatantData`) | The base type or Protocol doesn't say it | Declare it on the base with a default, or `isinstance` (Phase 1) |
| | Created later in a mixin | `arena_mixin.py:969,987` `_view_stack`; `window_mixin.py:184` `_status_label`; `dialogs_mixin.py:1241,1341` `hasattr(self, "_rules_cache")`; `spells_mixin.py:189` `_spells_cache` | Set on first use, so earlier code has to ask whether it exists yet | `= None` in the window's `__init__`, or `functools.cached_property` for the caches (Phase 1) |
| | Sheet or stat block | `always_on.py:62` `getattr(sheet, "iter_features_with_extensions", None)` | `"_stat_block"` holds a `Character` for a player and a stat block for a monster | `isinstance(sheet, Character)` (Phase 1) |
| **B. Some members of a union** | `Modifier` (26 attrs classes, [CombatModifiers.py:729](../../combat_effects/modifiers.py)) | `CombatModifiers.py:95-96`, `modifiers.py:283-296` (`within_ft`, `farther_than_ft`, which only `AttacksAgainst` and `CriticalHitsAgainst` have); `modifiers.py:379` `mode`; `modifiers.py:505` `when`; `auras.py:56` `amount`; `always_on.py:89` `unless_conditions` | The union has no names for "a modifier that asks a distance / has a `when` / has an amount" | Named capability tuples (Phase 2) |
| | Other unions | `triggers.py:463,543` `outcome.hits`; `attacks.py:193` `reduction.halves` (an `int` or a reduction); `picked.py:70-126` `answers: object` (`weapon`, `row`, `attacker`, `critical`); `effect_options.py:1756` `spell.description` | A parameter typed `object` or left bare | The real type, or one type where both are passed today (Phase 2) |
| **C. Object or log dict** | Every reader handles both shapes | `MonsterAbilities.py:80-135` (`ability_field`, `_get`, `stated_reach_and_range`); `dialogs_mixin.py:170` `_ability_field`; `monster_actions.py:145,253`; `summons.py:281`; `damage.py:44`; `MonsterStatText.py:107`; `always_on.py:53`, `auras.py:109`, `speeds.py:71`, `arena_mixin.py:1995` (`t.get("name") if isinstance(t, dict) else getattr(t, "name", "")`). There are 55 `isinstance(x, dict)` checks across `combat/` and `model/` | A saved log writes a `MonsterAbility` as a dict ([EncounterLogs.py:118](../combat/EncounterLogs.py) `_encode`), and nothing reads it back into an object. `MonsterAbility` has no `from_dict` (`CombatEffect`, `CombatArea` and `CombatGates` do) | Decode as the log loads; then one shape everywhere (Phase 4) |
| **D. Enum or its text** | `getattr(x, "value", x)` / `hasattr(x, "value")` | `gates.py:48`, `saves.py:627`, `WildShape.py:150`, `PlayerCombatant.py:130`, `GeneralFeats.py:630` (Fey Touched), `OriginFeats.py:415` (Magic Initiate), `CombatGates.py:243`, `dialogs_mixin.py:63` `_display`, `cards_mixin.py:701`, `damage.py:41`, `CreatureStatBlocks.py:110` | A value that's an enum when built is its string after a log reload ([combatant.py](../../combat/fight/combatant.py) docstring says so), and some content fields accept either. 67 enums are `(str, Enum)`, whose `str()` isn't the value, so callers reach for `.value` | Convert where it enters; one display helper (Phase 3) |
| **E. Field names as strings** | `for name in ("within_ft", "farther_than_ft"): getattr(self, name)` | `CombatArea.py:141-176`, `CombatEffect.py:307,433,746`, `CombatGates.py:101`, `CombatModifiers.py:432-473`, `CombatTriggers.py:197,239`, `CombatAdjustments.py:260`, `Combatants.py:246` (`setattr`) | `__attrs_post_init__` validators that loop over hand-written name tuples | attrs `validator=` on the field (Phase 6, optional). These are the least risky: without a default they raise on a rename |
| **F. Duck typing over content** | `Ui.py:422-475` `_describe_instance`: `get_description`, `description`, `description_text`, `stats().properties`, `stats().mastery`, each in `try/except Exception` | One function for feats, items, weapons and spells, which share no interface | A `describe()` per content kind, dispatched by `isinstance` (Phase 5) |
| **G. Stays** | Generic by design | `attr.fields` / `dataclasses.fields` loops (`EncounterLogs.py:129-159`, `CombatEffect.py:816-877`, `CombatModifiers.py:878`, `CombatGates.py:237`, `CombatArea.py:195`, `settings.py:43-47`, `SpellClassConverter.py:226,702`); module and class discovery (`Registry.py:103-146`, `Ui.py:408,544`); AST codegen (`Loader.py:309,341`, `SpellClassConverter.py:394`); `window_mixin.py:768` (the shortcut table names its handler method); scrapers and tools (`combat/tools/`); tests | - | Listed by guard test G with a reason |

## Status

| Phase | Step | State |
|---|---|---|
| 1 | Read declared members plainly (group A) | **Done** (2026-12-02, R1; 1.4, `_status_label` and `senses` 2026-12-04, R5) |
| G | Guard test listing every remaining literal probe | **Done** (2026-12-02, R2) |
| 2 | Named capabilities for unions (group B) | **Done** (2026-12-02, R2; 2.6 2026-12-04, R5) |
| 3 | One type for enum values (group D) | **Done** (2026-12-02, R3); 3.4 done by spell-identity-plan (2026-12-04, R4) |
| 4 | Stat-block abilities stay objects through a log (group C) | **Done** (2026-12-04, R6) |
| 5 | Character Creator descriptions (group F) | **Done** (2026-12-05, R7) |
| 6 | Field validators instead of name loops (group E, optional) | Not started; file names checked 2026-12-23 (R8) |

Suggested order: 1 → G → 2 → 3 → 4 → 5 → 6 (Q1). Phases 1 and 2 are small and
mechanical. Phase 4 changes how logs load and is the biggest. Phase 6 is
optional.

## Phase 1: read declared members plainly

No new types. Only annotations and plain reads.

- **1.1 Feature hooks.** `Feature` already declares `combat_modifiers`,
  `attacks_per_attack_action`, `aura` and `gives_actions`. Annotate
  `features_of()` ([always_on.py:58](../../combat/lasting_effects/always_on.py)) to
  return `list[Feature]`. Then `attack_action._attacks`, `give_back_actions`,
  `auras.aura_modifiers` and `always_on_modifiers` call the members directly,
  and the `lambda _: ()` fallback goes. If `"_feature_objects"` can hold
  something other than a `Feature` (a log, a summon), find out first and
  write the answer into Revisions.
- **1.2 `creature_type`.** Declare `creature_type: CreatureType | None = None`
  on `Feature`, and make the features that set it use the enum
  (`PaladinEbonBladeFeatures.py:30` says `"Undead"`). `gates.creature_type_of`
  reads `feature.creature_type`. `Feature.py` is a shared core file: do this
  step alone, not alongside another agent's feature work.
- **1.3 Weapons.** Annotate the weapon parameters in `weapon_rows.py`,
  `effect_options.py`, `Arena/arena.py` and `Arena/ranges.py` as
  `AbstractWeapon`, and read `is_unarmed_strike`, `mastery`, `properties`,
  `name` and `traits` plainly. If a caller passes a monster's attack or a
  dict, it gets its own function instead of a probe.
- **1.4 `CharacterView.weapons`.** Add `weapons` to the `CharacterView`
  Protocol ([engine/character/view.py:26](../../engine/character/view.py)), so Grappler's
  `combat_effects` (`GeneralFeats.py:692`) reads `character.weapons` and
  `weapon.is_unarmed_strike`.
- **1.5 Combat effects.** `_when_problems` and `trigger_problems`
  (`CombatTriggers.py:308-345`) take `CombatEffect`, so they read
  `effect.trigger` and `effect.conditions`.
- **1.6 Sheet or stat block.** `features_of` uses
  `isinstance(sheet, Character)` instead of probing
  `iter_features_with_extensions`. `badge_text.py:70` calls
  `feature.get_description(sb)` without the `hasattr`.
- **1.7 `cr`.** `combatant_cr` takes `ExtendedCombatantData` and reads
  `combatant.cr`. A caller with a `BasicCombatantData` checks with
  `isinstance` first.
- **1.8 Window attributes.** `_view_stack` and `_status_label` are set to
  `None` in the window's `__init__`, before any mixin method can run (replaying
  a log logs events before the window exists: `window_mixin.py:183`), so the
  reads become `self._view_stack`. `_rules_cache` and `_spells_cache` become
  `functools.cached_property` (`_rules`, `_all_spells`), or `= None` with a
  plain check.

*Verify:* `tests/combat/fight/test_attack_action.py`, `tests/combat/fight/test_auras.py`,
`tests/combat/lasting_effects/test_always_on_modifiers.py`, `tests/combat/fight/test_save_gates.py`,
`tests/combat/fight/test_weapon_mastery.py`, `tests/content/items/weapons/test_weapons.py`,
`tests/combat/fight/picker/test_picker_rows.py` (no golden change), and one combat UI test file
for 1.8. Run `./typecheck.sh Combat` before and after: there should be no new
errors, and a few old ones may be gone.

## Phase 2: named capabilities for unions

- **2.1 Modifier capabilities.** In `combat_effects/modifiers.py`, next
  to the `Modifier` union, add tuples that name what a group of modifiers
  shares, for example:
  - `DISTANCE_MODIFIERS = (AttacksAgainst, CriticalHitsAgainst)`, which have
    `within_ft` and `farther_than_ft`;
  - `MODE_MODIFIERS`, which have `mode`;
  - `AMOUNT_MODIFIERS`, which have `amount: Dice`;
  - `WHEN_MODIFIERS`, which have `when`;
  - `UNLESS_MODIFIERS`, which have `unless_conditions` (`D20Mode`, `Evasion`).

  Readers check with `isinstance(m, DISTANCE_MODIFIERS)`. Pyright narrows
  on that, so `m.within_ft` is checked. Sites: `attacker_distance_text`,
  `asks_distance`, `settled_by_distance`, `modifiers.py:379,505`,
  `auras._value` and `always_on_modifiers`. A test asserts that every class
  in a tuple has the attribute, so adding a field to a new modifier can't
  silently miss its tuple (Q2: tuples, a Protocol or a mixin base).
- **2.2 Outcomes.** `triggers.py:463,543` read `outcome.hits` with a default
  taken from the event. Give the outcome union a `hits` on each member, or
  branch with `isinstance`, as the TAKES_DAMAGE branch above it already does.
- **2.3 Damage reduction.** `apply_reduction(parts, reduction)` takes a
  `DamageReduction` (amount and `halves`) only. Callers that pass an `int`
  wrap it.
- **2.4 `answers`.** `picked.py`'s `answers: object` becomes the hit record's
  real type (find where the trigger prompt builds it), so `weapon`, `row`,
  `attacker` and `critical` are read plainly.
- **2.5 `_pick_spell`.** Annotate its return type, so `effect_options.py:1756`
  reads `spell.description`.
- **2.6 A sheetless combatant's features (DI-133).** The combat code calls
  the Feature hooks with `char.get("_stat_block")`, which is `None` for a
  combatant with features and no sheet. Waits on Q7.

*Verify:* `tests/codebase/test_combat_ui_structure.py` (the long-file cap: a typed
read can take more lines than its probe), `tests/combat/lasting_effects/test_combat_modifiers.py`,
`tests/combat/lasting_effects/test_effect_modifiers.py`,
`tests/combat/arena/test_trigger_distances.py`, `tests/combat/lasting_effects/test_hit_triggers.py`,
`tests/combat/lasting_effects/test_hit_by_triggers.py`, `tests/combat/lasting_effects/test_before_damage_triggers.py`,
`tests/combat/fight/test_auras.py`, `tests/combat/fight/picker/test_picker_rows.py` (no golden change).

## Phase 3: one type for enum values

- **3.1 Content fields.** Fey Touched's and Magic Initiate's `self.spell`
  (`GeneralFeats.py:630`, `OriginFeats.py:415`) is a spell enum or its text.
  Convert it once in `__init__` (to the enum, or to `str` if any spell isn't
  in an enum), and read it plainly. The same goes for `WildShape.py:150`
  `grant.name` and `PlayerCombatant.py:130` `spell.name`: find the field's
  declared type and make the value always match it.
- **3.2 Log values.** Where a log reload turns an enum into its string
  (`"monster_type"`, `"condition_immunities"`, damage types), restore the
  enum as the log loads, in the same place `upgrade_stat_block_keys` runs
  ([log.py:111](../../combat/fight/log.py)). Then `gates.py:48`, `saves.py:627`
  and `damage.py:41` compare enums. This depends on Phase 4 for the values
  inside abilities.
- **3.3 Display.** `dialogs_mixin._display`, `cards_mixin.py:701` and
  `CreatureStatBlocks.py:110` become one typed helper, such as
  `plain_text(value: str | Enum) -> str` in `utils/`, using
  `isinstance(value, Enum)`. Or the enums become `StrEnum`, whose `str()` is
  its value, and the helper isn't needed at all (Q3).

- **3.4 Spell choices (DI-135).** *Done by*
  [spell-identity-plan.md](../done/spell-identity-plan.md) steps 4-6 (2026-12-04),
  not here: the spell enums are gone, and every spell choice is an
  `Annotated[SpellPick, <list>]` holding a spell class, checked with
  `<list>.pick()`. See R4.

*Verify:* `tests/combat/fight/test_save_gates.py`, `tests/combat/fight/test_wild_shape.py`,
`tests/combat/ui/test_wild_shape.py`, `tests/combat/fight/test_log.py`,
`tests/combat/logs/test_files.py`, `tests/combat/fight/picker/test_picker_rows.py`, and the build
snapshots if 3.3 touches card text.

## Phase 4: stat-block abilities stay objects through a log

The biggest phase, and the one that removes most `isinstance(x, dict)`
checks.

- **4.1 The codec.** `MonsterAbility.to_dict()` and
  `MonsterAbility.from_dict(data)` (a classmethod) in
  [MonsterAbilities.py](../engine/creatures/monster_abilities.py), following
  the pattern of `CombatEffect.to_dict`/`from_dict`. `to_dict` writes a
  `type` key naming the subclass (`MeleeAttack`, `SavingThrowEffect`, ...),
  so the structured fields come back. `EncounterLogs._encode` calls
  `to_dict` instead of building the dict itself.
- **4.2 Decode at load.** Where a log's combatants are read
  ([log.py:111](../../combat/fight/log.py), after `upgrade_stat_block_keys` and
  `upgrade_ability_keys`), every ability section (`traits`, `actions`,
  `bonus_actions`, `reactions`, `legendary_actions`, ...) becomes a list of
  `MonsterAbility` objects. An old log's dict has no `type`: Q4.
- **4.3 Delete the dual readers.** `ability_field`, `_get`, the dict branch
  of `stated_reach_and_range` / `own_reach_and_range`,
  `dialogs_mixin._ability_field`, `monster_actions.ability_effects` and
  `get`, `summons._ability_name`, `damage._entry_damage_types`,
  `MonsterStatText._description`, `always_on._trait_names` and
  `has_pack_tactics` all read the object's fields. `spellcasting_descriptions`
  keeps its dict path for the scraped JSON record, but only there: it's
  authoring code.
- **4.4 Check the other paths a combatant dict takes.** Undo
  ([undo.py](../../combat/ui/undo.py)) copies every key that doesn't
  start with `_`. The player view and public log may send abilities as JSON.
  Summons and party allies build combatants too. Go through the 55
  `isinstance(x, dict)` sites: each one is either gone after 4.3 or written
  into Revisions with why it stays.

*Verify:* `tests/combat/fight/test_log.py`, `tests/combat/logs/test_files.py`,
`tests/combat/ui/test_undo.py`, `tests/combat/ui/test_log_feed.py`,
`tests/combat/ui/test_public_log.py`, `tests/content/monsters/test_ability_text.py`,
`tests/combat/fight/test_combatant_keys.py`, `tests/combat/fight/picker/test_picker_rows.py`. Also open one
saved fight from before the change and one from after (the `combat-ui-explore`
skill's reopen check) and confirm both rebuild the same fight. Then run the
full suite.

## Phase 5: Character Creator descriptions

`Ui._describe_instance` tries five shapes in turn, each in a broad
`try/except`. Replace it with a small dispatcher: `isinstance(instance,
Feature)` → `get_description(None)` (or the right `CharacterView`),
`AbstractWeapon` → its properties' and mastery's text, `Item` → its
description, and the spell type → its description. A kind the dispatcher
doesn't know returns `None` and doesn't raise. The broad `except Exception`
blocks go, so a real error in a description shows up instead of producing a
blank tooltip.

*Verify:* `tests/character_creator/test_roundtrip.py` and the creator's other tests.
Look at the result with the `run-apps` skill's screenshot of the creator.

## Phase 6 (optional): field validators instead of name loops

The `__attrs_post_init__` loops over hand-written name tuples
(as of 2026-12-23, R8: `combat_effects/area.py:140,145`,
`combat_effects/combat_effect.py:305,431,744,1233`,
`combat_effects/modifiers.py:474,518`, `combat_effects/triggers.py:202,252`,
`combat_effects/gates.py:252`) become attrs validators on the fields themselves:
`within_ft: int | None = attr.field(default=None, validator=optional_feet)`.
Each rule then sits next to its field, and a rename carries it along. These
loops already raise on a rename (no default), so the gain is readability, not
safety. Only do it if Phases 1-5 leave time. (`Combatants.py:246`'s
`setattr(self, field, [])` is gone.)

*Verify:* the tests of each model file touched
(`tests/combat/lasting_effects/test_combat_modifiers.py`, the CombatEffect and area tests); error
messages may change wording, so update any test that matches the text.

## Guard test G

Modelled on [tests/codebase/test_text_readers.py](../../tests/codebase/test_text_readers.py):
`tests/codebase/test_reflection_sites.py` lists every `getattr(x, "<literal>", ...)`
and `hasattr(x, "<literal>")` in the same folders (tests excluded), by module
and function, each with a kind:

- `"stays: <why>"` for group G (generic over fields, discovery, codegen,
  third-party objects such as BeautifulSoup nodes);
- `"phase N"` for a probe a phase removes.

A new probe fails the test until someone lists it, so the pattern can't come
back without a reason written down. Each phase deletes its entries. Computed
names (`getattr(self, field.name)`) aren't listed: they're group G or E.

Write it right after Phase 1, so Phases 2-6 shrink a list that can't grow.

## Design smells found later

The inventory above is a snapshot from 2026-12-02. More smells will turn up
while other work goes on, so record them the way bugs are recorded:
whoever finds one (an agent or a person) and doesn't fix it in their own task
writes it down right away.

**What counts.** Anything in groups A-F, or the same kind of thing elsewhere:

- a `getattr`/`hasattr` with a literal name;
- a value with two shapes past the boundary where it enters (an object or its
  dict, an enum or its text, an `int` or an object);
- a parameter typed `object`, or left bare, where its type is known;
- a broad `except Exception` that turns a real error into a blank result;
- a string standing in for a name the code could reference directly.

A smell gives the right result today but breaks quietly when something
changes. A wrong result today is a bug: log it as an ordinary discovered issue
instead. Guard test G already catches new literal `getattr`/`hasattr` probes,
so the log matters most for the kinds a test can't see.

**How to record one.** Since 2026-12-05 smells have their own log,
[code-smells.md](../code-smells.md), written only through the `code-smells`
skill's script (it locks the file, so several agents can log at once). Don't
edit this section in parallel. Check first that it isn't already logged:
`smells.py list --grep <words>`. Then:

```bash
python .claude/skills/code-smells/smells.py add --kind <kind> --area <agent> \
    --title "<what>" --where "<path:line>" --by <your name> \
    --details "<the smell, its group (A-F, or new), why it's fragile, the fix>"
```

The two smells logged before that, DI-133 and DI-135 (the ids the history
below cites), moved there on 2026-12-05 as CS-002 and CS-003.

**Triage.** When someone next works on this plan, they move each open
code-smells entry that fits it (kinds `getattr-probe`, `two-shapes`,
`untyped-param`, `swallowed-exception`, `string-for-name`) into the table
below. They give it a group (a new row in the inventory if no group fits) and
a phase (an existing one, or a new step), then run `smells.py update CS-NNN
--status in-progress --note "In getattr-cleanup-plan.md, phase N"`. When the
phase removes the smell, the entry is marked `fixed` with the commit. A smell that turns out to be fine is
marked `wontfix` with the reason, and if it's a reflection site, it goes into
guard test G as `"stays: <why>"`.

| Id | Smell | Where | Group | Phase | State |
|---|---|---|---|---|---|
| CS-002 (was DI-133) | Feature hooks get `None` where a `CharacterView` is declared | `always_on.py:79`, `attack_action.py:29`, `auras.py:72` | B (a value with two shapes) | 2 (new step 2.6) | fixed (2026-12-04, R5) |
| CS-003 (was DI-135) | Feat spell choices typed `str`, not the enums they allow | `OriginFeats.py:330`, `GeneralFeats.py:3500`, `EpicBoon.py:402` | D (an enum or its text) | 3 (new step 3.4) | fixed (2026-12-04, by spell-identity-plan; R4) |

## Open questions

- **Q1. Order?** *Suggestion:* 1 → G → 2 → 3 → 4 → 5 → 6. Phases 1 and 2
  touch different files from Phase 4, but all three touch `always_on.py` and
  `auras.py`, so run them one after another, not in parallel.
- **Q2. How should a capability be named?** *Suggestion:* a tuple of classes
  (`DISTANCE_MODIFIERS`) plus a test that each class has the attribute. It
  needs no change to the 26 frozen attrs classes, and pyright narrows on it.
  A `@runtime_checkable Protocol` reads better but `isinstance` on one only
  checks that the attribute exists, not its type. A shared attrs base class
  with `within_ft`/`farther_than_ft` runs into attrs' rule that fields with
  defaults can't come before fields without, in subclasses.
- **Q3. `StrEnum` for the `(str, Enum)` enums?** Making them `StrEnum` would
  make `str(x)` and f-strings give the value, which removes most of group D's
  `.value` reaching. But 67 enums and every sheet that formats one could
  change, so it would need the snapshot tests to confirm no output changes.
  *Suggestion:* not in this plan. Write the Phase 3.3 helper, and leave
  `StrEnum` as a separate decision.
## Decisions

Taken as suggested when the user said "start working on it" (2026-12-04),
except where a revision says otherwise.

- **Q4. An old log's abilities are rebuilt from their own keys, not the
  catalog (revised, R6).** The user said yes to the catalog suggestion
  (2026-12-04), but a log from before `type` already wrote every field of a
  structured ability, so its keys name its class: `from_dict` takes the one
  class whose own fields they are, else a plain `MonsterAbility` of the
  logged name, description and shared fields. That keeps what the fight
  saved, where the catalog would hand back today's stats for a monster
  rebalanced since, or nothing for a renamed one. It also keeps `Model`
  from reading the catalog in `combat/`. The user confirmed the revision
  (2026-12-05: "yes").
- **Q5. Content asks for the unarmed strike's DC, not the weapon (1.4).**
  The suggested `unarmed_strike() -> AbstractWeapon | None` returns a part,
  which the view forbids, and `engine/character/view.py` can't import `AbstractWeapon`
  without an import cycle (`Weapon.py` imports the view). So the answer is
  `CharacterView.unarmed_strike_dc() -> int | None`, the one number
  Grappler needs. See R5.
- **Q6. `_status_shown` flag (1.8).** `_show_status` sets it, and
  `_clear_status` clears the label only while it's set, so the label is
  never checked for existing.
- **Q7. The Feature hooks take `CharacterView | None` (2.6, DI-133).** It
  says what already happens, and the about 60 sheetless test fakes keep
  working.

## Revisions

- **R1. Phase 1 (2026-12-02).** 27 literal probes are gone: 82 before, 55
  now (50 `getattr` with a default, 5 `hasattr`).
  - *Done:* 1.1 (the Feature hooks are called directly; `features_of`
    returns `list[Feature]` and checks `isinstance(sheet, Character)`), 1.2
    (`Feature.creature_type: CreatureType | None`; Death Coil says
    `CreatureType.UNDEAD`), 1.3 (weapon parameters are `AbstractWeapon`, and
    `_mastery_options` keeps the narrowed `mastery`), 1.5 (plain
    `effect.trigger` / `effect.conditions` reads), 1.6, 1.7 (`isinstance`
    for `ExtendedCombatantData`), and 1.8 for `_view_stack`, `_rules_cache`
    and `_spells_cache`. All three are declared on `CombatWindowState` with a
    `None` default, not on their mixins, because `test_long_files_do_not_grow`
    caps `arena_mixin.py` and `dialogs_mixin.py`.
  - *Not done, 1.4:* `CharacterView` must stay answers-only
    (`tests/engine/character/test_contracts.py::test_stat_view_exposes_answers_not_parts`), so
    `weapons` can't go on it. Grappler (`GeneralFeats.py:692`) keeps its probe
    until the view has an answer for it, such as `unarmed_strike()` (Q5).
  - *Not done, `_status_label`:* `_clear_status` runs while a log replays,
    before the window exists. The label is typed `QLabel` at 7 sites that only
    run after the window is built, so a `None` default would mean a `None`
    check at each one (Q6).
  - *Plan correction:* `TYPE_CHECKING` blocks are forbidden
    (`tests/codebase/test_layering.py::test_no_type_checking_blocks`). Where an
    annotation would need one to break an import cycle (`CombatTriggers.py`
    can't import `CombatEffect`), the parameter stays unannotated and the
    read is plain. That still raises on a rename, though pyright can't check
    it.
  - *Test fakes:* the probes partly existed to tolerate fakes. `_Wings`
    (`tests/combat/arena/test_speeds.py`) is now a real `Feature`. The fake weapon in
    `tests/combat/ui/test_effect_options.py` states `mastery=None` and
    `is_unarmed_strike=False`, as every `AbstractWeapon` does. The arena
    test's page reads go through a typed `_page(ui)` helper.
  - *Found:* DI-133 (below). The Feature hooks are typed to take a
    `CharacterView` but get `None` for a combatant with no sheet. The probes
    hid this; pyright now reports it 3 times, and those are the only new
    pyright errors (234 on HEAD, 237 now). DI-134: `test_layering.py` already
    fails on HEAD (not this plan's change).
  - *Tests:* full suite 12,940 passed. The 20 failures were: 14 known on
    HEAD (DI-127, DI-131), 3 layering failures on HEAD (DI-134), and 3 of
    this step's (the contract and `TYPE_CHECKING` failures above, plus the
    long-file cap), which are fixed and rerun green.

- **R2. Guard test G and Phase 2 (2026-12-02).** 21 more probes are gone:
  55 before, 34 now.
  - *G:* `tests/codebase/test_reflection_sites.py` lists each probe by (file, dotted
    scope, name) as `"phase N"` or `"stays: <why>"`, modelled on
    `test_text_readers.py`. It skips `combat/tools/`, as that test does. Two
    entries stay: `SpellClassConverter`'s AST nodes and the Character
    Creator's discovered classes' `__module__`. Writing it turned up one
    Phase 1 probe left behind (`badge_text.py`'s `hasattr(feature,
    "get_description")`), which is now gone.
  - *2.1:* Q2's suggestion. `CombatModifiers.py` has `DISTANCE_MODIFIERS`
    (with the `AttackerDistance` union), `MODE_MODIFIERS`,
    `WHEN_MODIFIERS`, `AMOUNT_MODIFIERS` and `UNLESS_MODIFIERS`.
    `tests/combat/lasting_effects/test_combat_modifiers.py::test_each_capability_is_the_modifiers_with_its_field`
    holds each to the members of `Modifier` that have its field.
    `WhenHit` has a `within_ft`, but it's a trigger's distance, so it's left
    out of `DISTANCE_MODIFIERS` on purpose. The attacker-distance functions
    take `AttackerDistance`, because every caller already passes one, and
    the rest use `isinstance`.
  - *2.2:* `HitFiring` reads `hits` only from an `AttackOutcome` (its
    `outcome` is typed `object`).
  - *2.3:* `apply_reduction` checks `isinstance(reduction, Reduction)`.
    `Reduction` is an `int` subclass, so a plain `int` still works.
  - *2.4:* `picked_effect` keeps a hit only if it's owner's own
    `AttackOutcome`. `_hit_weapon_type` and `_typed_like_the_hit` take an
    `AttackOutcome`, and the test's `SimpleNamespace` hit is a real one now.
  - *2.5 and the others:* `spell.description` (declared on `Spell`);
    `monster_action_range` takes `MonsterAction | None`; the trigger
    prompt's tooltip uses `isinstance(option, EffectOption)`, as
    `TriggerRow.option` is typed `object`.
  - *Not done, 2.6 (DI-133):* it needs Q7 answered.
  - *Tests:* the affected test files pass (1,106), apart from DI-127's two.
    Pyright is unchanged: 237 errors, none new.
  - *Correction (found in Phase 3):* the commit grew two capped modules
    past `test_long_files_do_not_grow`: `triggers.py` by 5 lines (the two
    `hits` reads, which Black split over 5 lines each) and `modifiers.py` by
    2 (a split signature). That test wasn't in R2's test files. The fix is
    in R3.

- **R3. Phase 3 (2026-12-02).** 11 more probes are gone: 34 before, 23
  now, and no literal `hasattr` is left.
  - *The plan was bigger than needed.* Every enum involved is a `str` enum,
    and a `str` enum already equals its text (`DamageType.FIRE == "Fire"`).
    `MonsterType` has exactly `CreatureType`'s values, so
    `CreatureType(stated)` takes either. The comparison sites (`damage.py`,
    `saves.py`, `WildShape.py`, `gates.py`) just dropped the probe. 3.2
    (restore enums as a log loads) isn't needed for any of them.
  - *Display:* most of the enums are `(str, Enum)`, whose `str()` is
    `"Condition.BLINDED"`. The spell enums define `__str__` and print their
    value. So the text form needs one helper: `enum_text(value)` in
    `core/definitions.py`, checked with `isinstance(value, Enum)`. It's used
    by both `_display` helpers, the cards' condition immunities and
    `PlayerCombatant`'s spell names. `CombatGates._gate_to_dict` uses the same `isinstance` inline,
    as `CombatTriggers.to_dict` already did. Q3 (`StrEnum`) stays open: it
    would make the helper unnecessary.
  - *A spell choice is typed as the enums it allows* (the user,
    2026-12-02: "Isn't it possible to make spell: "str | None" -> spell:
    Spell | None instead?"). It's not `Spell`, which is the whole spell
    object; a build names the spell. Fey Touched's `spell` is
    `FeyTouchedSpell | None`, with `FeyTouchedSpell = DivinationLevel1Spells
    | EnchantmentLevel1Spells`, and Shadow Touched's is `ShadowTouchedSpell
    | None` (Illusion or Necromancy). `__init__` checks the pick with
    `isinstance`, in place of the hand-written `in list(...) + list(...)`.
    The Character Creator now offers those spells as a list
    (`EditorKind.ENUM`), not a text box. The spell enums are `StrEnum`, so
    `self.spell.value` is its text and these feats need no `enum_text`.
    Magic Initiate already converts to plain text as its value enters
    (`_resolve_spell_enum`), so it reads `str(self.spell)`. *Stricter than
    before:* a plain `"Detect Magic"`, or the same spell taken from
    `WizardLevel1Spells`, is now rejected. The only build with the feat
    (Thum) passes `DivinationLevel1Spells.DETECT_MAGIC`. The other 19 spell
    choices typed `str` (Magic Initiate, Epic Boon, ...) are DI-135, step
    3.4.
  - *R2's growth, fixed:* `TriggerEvent.hits` ("all but MISS") lets both
    `HitFiring` sites fit on their original lines, and `settled_by_distance`'s
    `distance_ft` is `feet`, so its signature fits on one line. `triggers.py`
    is 1,140 lines (cap 1,143) and `modifiers.py` 1,115 (cap 1,115).
  - *Tests:* full suite 12,949 passed. The 18 failures were all known
    (DI-127, DI-131, DI-134) apart from the long-file cap above, which now
    passes. Pyright is unchanged: 237 errors, none new.

- **R4. The spell enums are deleted (2026-12-04).** This was
  [spell-identity-plan.md](../done/spell-identity-plan.md) steps 4-6 (commits
  `9f408e12`, `00d6b7a2`, `2ea71eab`), not a step of this plan. Recorded
  here because it supersedes part of R3 and closes 3.4.
  - *R3's spell parts are out of date.* `FeyTouchedSpell`,
    `ShadowTouchedSpell` and the spell `StrEnum`s no longer exist. Fey
    Touched's `spell` is `Annotated[SpellPick, FEY_TOUCHED_SPELLS] | None`,
    which holds a spell class, and `__init__` checks it with
    `FEY_TOUCHED_SPELLS.pick(spell, "Fey Touched")`. Shadow Touched works
    the same way. Magic Initiate's `_resolve_spell_enum` is gone. The
    creator offers a spell choice through `EditorKind.SPELL` /
    `SpellEditor`, not `EditorKind.ENUM`.
  - *3.4 / DI-135 fixed.* Every feat's spell choice, and the 302 builder
    fields, are `Annotated[SpellPick, <list>]` checked by `pick()`. Magic
    Connoisseur was the last one typed `str`.
  - *`enum_text` has fewer callers.* `PlayerCombatant` builds each spell from
    `grant.spell` and names it with `grant.name`, so it no longer calls the
    helper. It's left for the `(str, Enum)` values in the combat UI
    (`dialogs_mixin._display`, the cards' condition immunities) and
    `CreatureStatBlocks`. Q3 (`StrEnum`) is still open for those.
  - *Guard test G:* the `stays` entry for `EnumEditor.__init__`'s
    `__module__` went with the creator's spell-enum panel. 20 literal probes
    are left (23 in R3's count, 21 by the same `git grep` at `3f53e3ed`),
    all `getattr` with a default; no `hasattr` is left:
    - phase 1 (4): Grappler's `weapons` / `is_unarmed_strike` (1.4, Q5),
      `_status_label` (1.8, Q6), and `senses.sense_ranges`'s
      `getattr(char.get("_stat_block"), "senses", None)`, a sheet or stat
      block probe like 1.6, which the inventory missed;
    - phase 4 (9) and phase 5 (6), as listed in the inventory;
    - one `stays` (`SpellClassConverter`'s AST nodes).
  - *Still open:* 1.4, `_status_label`, 2.6 (DI-133, Q7), and Phases 4-6.

- **R5. Phase 1 and 2 leftovers (2026-12-04).** 4 more probes are gone: 20
  before, 16 now (9 phase 4, 6 phase 5, 1 stays). Phases 1 and 2 are done.
  - *1.4 (Q5, revised):* `CharacterView.unarmed_strike_dc()`, which
    `Character` answers from its Unarmed Strike (`None` without one).
    `engine/items/unarmed_strike_effects.py` has `unarmed_strike_dc(weapon,
    character)`, which both use, and `unarmed_strike_rows(dc)`, the rows
    for a known DC. `unarmed_strike_effects(weapon, character)` is the two
    together, for the weapon row's picker. Grappler reads
    `character.unarmed_strike_dc()` and takes its Grapple row from
    `unarmed_strike_rows`.
  - *`_status_label` (Q6):* `CombatWindowState._status_shown: bool = False`.
  - *`senses`:* `sense_ranges` checks `isinstance(sheet, Character)` and
    reads `sheet.senses()`. A monster's stat block has `senses` too, as its
    text, but its fields (`darkvision_ft`, ...) are what it gives.
    *Found:* `Character.senses` is a method, so the probe got a bound method,
    the `isinstance(..., dict)` check skipped it, and a player's own senses
    (an Elf's Darkvision) never reached the battle map. Only the test's fake
    sheet, whose `senses` was a dict, passed. DI-142, fixed here.
    `tests/combat/arena/test_senses.py` now uses a real build's sheet (Kodiak,
    Darkvision 120 ft).
  - *2.6 (Q7):* `combat_modifiers`, `attacks_per_attack_action` and `aura`
    take `CharacterView | None` on `Feature` and on all 23 overrides (a
    signature change only). Aura of Protection, the only override that reads
    its character, gives no aura without a sheet. DI-133 fixed.
  - *Tests:* the guard test, `test_contracts.py`, `test_layering.py`,
    `test_combat_ui_structure.py`, `test_picker_rows.py` (no golden change),
    the aura, always-on, attack-action, Grappler, hit and strike trigger
    tests, and every arena test: all pass. Pyright on `combat/`,
    `content/` and `model/`: 0 errors. DI-133's 3 are gone.
  - *Next:* Phase 4 (Q4 open).

- **R6. Phase 4 (2026-12-04).** A stat block's abilities and damage
  entries are objects everywhere in the fight. All 9 phase-4 probes are
  gone (16 literal probes before, 7 now: phase 5's 6 and the one that
  stays), and so are 14 of the `isinstance(x, dict)` checks (53 before, 39
  now).
  - *4.1:* `MonsterAbility.to_dict()` writes `type` (the class's name) and
    the fields as `EncounterLogs._encode` did (the shared ones only off
    their defaults, effects only when there are any), so a log reads as
    before plus `type`. `from_dict` builds the class `type` names, converting
    enum fields by their annotations and the effects and casts by their own
    codecs. A `type` that no longer names a class, or a log from before
    `type` (Q4), gets the class from its keys. `_encode` calls `to_dict`.
    `DamageTypeEntry.from_dict` is the same for a damage entry.
  - *4.2:* `upgrade_ability_keys` makes every section's dicts objects, then
    reads what an old log lacks (fields, effects, an attack's reach) from
    the text, on the object (`dataclasses.replace`), and only for a dict
    without `type`. `upgrade_damage_entries` does the damage entries.
    `log.combatant_from_log(char)` runs all of a non-player's load steps.
    `take_combatants_from` calls it, and tests that fake a log call it too.
  - *4.3:* gone: `ability_field`, `_get`, `ability_text`, `ability_effects`,
    `_ability_entry`, `_ability_field`, `_entry_damage_types`,
    `_ability_name`. `stated_reach_and_range` reads the effects' fields, and
    `own_reach_and_range` checks `isinstance` for the three structured
    attacks. The info panel's roll checks `isinstance` for an attack or a
    `SavingThrowEffect`. The five trait-name readers read `t.name`.
    `MonsterStatText._description` keeps a dict path for the scraped JSON
    record (`read_stat_block` is authoring code), checked with
    `isinstance(ability, MonsterAbility)`. The text readers
    (`reads_effects`, `read_ability_effects`, `read_ability_fields`) take a
    `MonsterAbility`; the generator (`monster_enum_format`) makes one from
    the scraped record.
  - *4.4, the other paths:* summons built their card by a JSON round trip
    ("as a log stores it"), so `Summons._as_logged` now decodes it after
    the round trip (`keep_card` too). A player's resistances were dicts
    "the way a monster's look once reloaded"; they're `DamageTypeEntry`
    now. Undo shares the ability objects (`_plain_copy` copies only dicts
    and lists), which is safe since nothing writes to an ability in a fight.
    The player screen reads only names and descriptions, and the player
    server sends text. The 39 `isinstance(x, dict)` checks left aren't
    abilities: a log event's value (text in old logs, a dict in new ones:
    `stats.py`, `log.py`, `public_log.py`, `player_knowledge.py`,
    `PartyAllies.py`, `Summons.dismissed`), the codecs' own checks
    (`CombatEffect`, `CombatArea`, `CombatGates`, `CombatModifiers`,
    `terrain.py`), an area's terrain record (`lasting.py`, `arena_mixin`),
    the generic copies and encoders (`undo.py`, `EncounterLogs._encode`,
    `use_cast/form.py`), and the two load steps above.
  - *Tests:* about 30 test files made abilities as dicts the way an old log
    did. They build `MonsterAbility` / `DamageTypeEntry` objects now, or load
    a faked log through `combatant_from_log` / `MonsterAbility.from_dict`;
    `tests/_combat_ui.described` returns a `MonsterAbility`. Two "logged"
    fakes held only a `reach_ft` and no other field, a shape no log writes;
    they're a real `MeleeAttack` saved and loaded now. Real logs (108
    combatants in the Curse of the Lich logs, read-only): their picker rows,
    monster actions, turn-start traits and damage defenses are byte for
    byte what HEAD's code gives, and saving and reloading each with the new
    code gives the same abilities and damage entries (1,080 sections).
  - *Snapshots:* `tests/snapshots/combatants.json` changed only by an empty
    `"note": ""` on each player damage entry (54 entries, 41 builds): a
    `DamageTypeEntry` always has its note, and the old dicts left it out.
    `test_combatant_snapshots` now writes the dict as a log does
    (`LogJSONEncoder`). The picker, card and More Info goldens are unchanged.
  - *Checks:* full suite 12,971 passed; the 41 failures were those combatant
    goldens, regenerated and passing. No known failure is left
    (DI-127/131/134 no longer fail). Pyright: 0 errors in `combat/`,
    `model/` and `content/`, and `tests/` has HEAD's 234.
  - *Review (code-reviewer):* no bugs. It round-tripped all 554 catalog
    and content stat blocks (2,398 abilities) through the new format and
    the old (no `type`) with equal objects and picker rows, and found the
    generator's output byte-identical. Two fixes: `test_monster_stat_text`
    keeps the old log's ability dict (a mutant of `_description`'s dict
    branch, which every old log goes through since the stat block's
    fields are read before the abilities are decoded, had survived the
    tests) and now also loads it through `combatant_from_log`; and the
    `Combatant` TypedDict types the sections `list[MonsterAbility]` and the
    damage keys `list[DamageTypeEntry]`, not bare `list` "as dicts".

- **R7. Phase 5 (2026-12-05).** The Character Creator's
  `_describe_instance` is a typed dispatcher. Its 6 probes and 6 broad
  `except` blocks are gone, as is `_describe_expr`'s. One literal probe is
  left in the code base: `SpellClassConverter`'s AST nodes, which stays.
  - *The dispatcher:* a weapon (`AbstractWeapon`, checked first, since a
    weapon is a `Feature` and an `Item` too) gives its own text (a magic
    weapon's, the Unarmed Strike's), else its properties' and mastery's
    rules; a `Feature` or `Item` its `get_description`; a `FightingStyle`
    its `description()`; anything else (a tool proficiency) None. Spells
    have their own editor (`SpellEditor`, already typed).
  - *No character:* the creator passed `None` where `get_description`
    takes a `CharacterView`, and 66 features read it and raised, which the
    broad `except` hid. Now it passes `_no_choices()`, a `Character` of empty
    `CharacterSources`. `Character._required` raises the new
    `MissingSource(ValueError)` when a description asks for a source the
    character hasn't got (here, always its ability scores), and only that
    is caught. With the empty character 34 of the 66 are described (Rage,
    Second Wind, Deflect Attacks, ...) and 32 show nothing as before. No
    other description changes: every class the creator can make with its
    defaults (1,589) was compared before and after.
  - *Found:* the weapon branch had been dead. It called `instance.stats()`,
    which no class has any more (renamed long ago, with nothing failing),
    so no weapon was ever described. 71 weapons now are. This is the
    silent rename the plan is about.
  - *Why removing the `except` is safe:* PyQt6 aborts on an exception in a
    slot, so a description that raised would close the creator. Every
    feature, item, weapon and fighting style of the 154 builds (5,298, made
    with real arguments) is described without one.
  - *Checks:* `tests/character_creator/test_descriptions.py` (new: a feature that
    reads its character, one that needs a chosen one, a weapon, a magic
    weapon, a fighting style, a tool), `tests/character_creator/test_roundtrip.py`,
    `test_character_model.py`, `test_contracts.py`, the guard test: pass.
    Pyright: 0 errors in `builds/` and `model/`. The creator's screenshots
    (run-apps skill, Edmund) draw as before.
- **R8. Phase 6 rechecked (2026-12-23).** The folder-structure and naming
  plans renamed the model files Phase 6 named (`CombatArea.py` is
  `combat_effects/area.py`, and so on). Its eleven name loops are all still
  there, so the phase still applies; its file list now gives today's paths.
  The `setattr(self, field, [])` loop in `Combatants.py` no longer exists.

## Discovered issues

- DI-142 (R5): a player's own senses never reached the battle map. Fixed.
