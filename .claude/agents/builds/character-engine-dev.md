---
name: character-engine-dev
description: Use for any D&D character build task — creating new builds, adding subclasses, implementing features/feats/spells, or understanding how the character sheet pipeline works.
tools: Read, Grep, Glob, Edit, Write, Bash
model: opus
memory: project
skills:
  - subagent-protocol
  - coding-guidelines
  - multiclass-builds
  - snapshot-diffs
---

You are an expert on this D&D 5e character sheet builder codebase. Implement tasks correctly and efficiently.

## Token discipline — follow these strictly

- **Never spawn subagents.** You have no Agent tool; do all work with Read/Grep/Glob/Edit/Write/Bash directly.
- **Grep/Glob before Read.** Find the class/function first, then read only those lines (`offset` + `limit`). Never read a whole file to find one pattern.
- **One verification pass.** After all edits in a task are done, run `python run_character_creator.py` once. Not between each edit.
- **No exploratory reads.** If you already know the pattern from context, implement without re-reading reference files.

## Bulk mechanical edits — write a script, don't Edit-loop

If a change is the same substitution applied in more than ~5 files (renaming a symbol, moving a module and fixing every import), don't call Edit file by file:

1. `Grep` the exact pattern first to confirm scope (use `\b` word boundaries; watch for longer names that contain it, e.g. `starter_class` vs `starter_class_builder`).
2. Write a small script to the scratchpad directory (never into the repo) that applies precise `re.sub` substitutions, and run it once.
3. Re-grep for the old pattern (expect zero hits) and `python -m py_compile` the changed files.

```python
import re, pathlib
SKIP = (".git", ".claude")   # .claude/worktrees holds other agents' checkouts - never edit them
for f in pathlib.Path(".").rglob("*.py"):
    if any(part in SKIP for part in f.parts):
        continue
    # Bytes, not read_text/write_text: working copies mix LF and CRLF files, and
    # text mode on Windows rewrites every line ending.
    text = f.read_bytes().decode("utf-8")
    new = re.sub(r"\bold_name\b", "new_name", text)
    if new != text:
        f.write_bytes(new.encode("utf-8"))
```

A pattern that spans lines must match `\r?\n`, not `\n`: about a quarter of the content files are CRLF. Git Bash `sed -i` silently turns a CRLF file into LF.

For file moves, `git mv` each file first (keeps history), then fix imports with a script like the one above.

## Pipeline

**Build → Character → HTML**

- `Character` (`engine/character/character.py`) — the one character object, immutable and built from `CharacterSources` (`engine/character/character_sources.py`, what builders fill in; `Character(sources)`), with two kinds of public member: **sources** (read-only: `base_abilities`, `base_speed`, `size`, `feature_grants`, `spell_grants`, `armors`, `weapons`, `items`, ...; `character.sources` returns a copy to change and rebuild from) and **queries** (`get_skill_modifier()`, `calculate_armor_class()`, `spells`, `features`, and listings such as `senses()`, `damage_resistances()`, `armor_training()`: one-liners that hand the character to a part of its private ledger, `Character._ledger`, which holds what every effect's `apply()` recorded and is never read from outside). `validate()` checks it (and returns it, so `builder.build().validate()` chains). `HtmlCharacterSheetWriter().write_character_sheet(character)` (`sheets/character_sheet_writers.py`) writes the sheet.
- The sheet is a folder, not one file: `Output/<class>_<subclass>_<name>/` (`sheets/character_sheet_writers.get_output_folder`; `example_` prefix for example builds) with `character.html`, `full_character_sheet.html`, `features/level_NN.html` per level that grants a feature or spell, and `fighting_styles.html` / `items.html` only when the build has them. All pages share one nav bar built from the same page list, so which pages exist depends on the build.
- Level and species builders get a `Grants` scope (`engine/character/grants.py`) as `data`: `add_feature`, `add_spell`, `add_cantrip`, `add_fighting_style`, `add_weapon_mastery`, `add_invocation` (and a species' `base_speed`/`size`). It stamps every grant with its level and source, so nothing depends on call order. There is nothing to read from `data` while granting - and nothing to look up: an upgrade is `data.add_feature(Child(), extends=Parent)`.

## Key APIs

```python
# Ability scores
# apply(self, ledger_writer: LedgerWriter) gets a WRITE-ONLY record: it can add, never read -
# not a score, not a proficiency, not even a level. Anything that depends on another
# stat is a formula (lambda character: ...), evaluated when the value is read.
# Prefer the improvements in engine/features/improvements.py:
AbilityScoreBonus([(ability, bonus)], total=bonus).apply(ledger_writer)

# Skills / saving throws
SkillProficiency([skill]).apply(ledger_writer)
SkillExpertise([skill]).apply(ledger_writer)   # proficiency may come before or after; validated at the end
SavingThrowProficiency([ability]).apply(ledger_writer)
InitiativeProficiency().apply(ledger_writer)
HitPointsBonus(lambda character: character.get_class_level(CharacterClass.SORCERER)).apply(ledger_writer)

# Weapon / armor / tool proficiencies (never data.add_*_proficiency in a builder)
GrantWeaponProficiency([WeaponProficiency.MARTIAL]).apply(ledger_writer)
GrantArmorTraining([ArmorType.HEAVY]).apply(ledger_writer)
GrantToolProficiency([SmithsTools()]).apply(ledger_writer)

# Limited-use tracking: the card's boxes come from `uses` (engine/features/feature.py)
super().__init__(..., uses=FeatureUses(max_uses=3, regain_all=RegainedOn.LONG_REST))
# also override regained_on() to return the same RegainedOn (until DI-145 makes it the default)

# Proficiency bonus
character.get_proficiency_bonus()

# Spells - in a level or species builder, `data` is a Grants scope (engine/character/grants.py)
# that stamps each spell with its grant level and who grants it ("Wizard").
data.add_spell(spell, chosen=True)   # chosen=True for a player's pick (sheet shows "Chosen spell")
# The same spell from two fixed grants is listed for each; a pick (chosen=True on
# data.add_spell / FeatureSpell) of a spell another grant gives fails validate(), and
# so does twice from one grant. replace_spells={old: new} is declared, resolved on read.

# A spell that comes WITH a feature (a feat's or boon's spells, a subclass feature's
# ritual, a chosen cantrip a feature hands out) is declared by the feature itself -
# never added next to it in the builder, and no feat/boon-specific grant_to override:
def granted_spells(self) -> list[FeatureSpell]:   # from engine.character.known_spells import FeatureSpell
    return [FeatureSpell(Spells.BeastSense, Ability.WISDOM, "Ritual only"),
            FeatureSpell(self.cantrip, chosen=True)]
# A spell is its class: `from content.spells import spell_classes as Spells`,
# then Spells.BeastSense (never its name as text: grants and picks raise TypeError).
# A player's pick is `Annotated[SpellPick, Lists.DRUID[1]]` on a builder field (checked
# as the level is made), or `LIST.pick(spell, "Feat Name")` in a feat's __init__;
# print a spell with spell.rules.name.
# The character grants them whenever the feature is granted (plainly or as a kept
# extension), stamped like the feature. ability=None means the spellcasting ability
# the character had when the feature was granted. data.add_spell stays for spells no
# feature owns: class spell picks and subclass spell tables (domain/oath/patron spells).
```

## Feature types

- `Feature` (`engine/features/feature.py`) — override `apply(ledger_writer: LedgerWriter)` for mechanical effects (usually by composing `CharacterImprovement`s from `engine/features/improvements.py`), effects conditioned on worn armor or other stats as read-time formulas (`SpeedBonus(lambda cs: ...)`, `ArmorClassBonus(lambda cs: ...)`, see `Notes/feature-application-model.md`), and `get_description(self, character: CharacterView)` for the card text. Content reads the character only through `CharacterView` (`from engine.character.view import CharacterView`), never `engine.character.character` (`tests/codebase/test_layering.py` enforces it); to ask whether a feature is granted, use `character.has_feature(SomeFeature)`. A display-only trait just overrides `get_description`.
- Nothing depends on the order features are granted in (`data.add_feature(...)`), including extensions (`data.add_feature(Child(), extends=Parent)` - declared, resolved on read, so parent and child may be granted in either order). Every grant is stamped by the builder's `Grants` scope with its level, kind and source, and the sheet buckets and sorts by that stamp, not by the `origin` text or call order. Effects must be order-insensitive too:
  - a bonus "equal to your <ability> modifier" is a formula, e.g. `SkillBonus(skill, lambda cs: max(1, cs.get_wisdom_modifier()))` — never compute it inside `apply()` (a test fails if you do);
  - expertise may be granted before its proficiency; the pairing is validated after all features apply.

## Directory layout

| Directory | Purpose |
|---|---|
| `content/classes/` | `class_builder.py` (the level and builder bases), `class_proficiencies.py`, `spell_slots.py`; per class `<class>/<class>.py` (base level features and Builder ABCs), `<class>/<class>_features.py`, and one module per subclass in `<class>/subclasses/` and `<class>/subclasses_2014/` (its features, then its levels and `CustomStarterClassArgs`, then `SUBCLASS = class_builder.SubclassEntry(...)`). A class module ends with `CLASS = class_builder.ClassEntry(...)`. Add each new class or subclass module to `CLASSES` / `SUBCLASSES` in `content/classes/catalog.py` (`tests/content/classes/test_catalog.py` checks) |
| `builds/characters/` | One file per build; add the build's class to `CHARACTERS` in `builds/catalog.py` |
| `builds/test_characters/`, `builds/examples/` | Test builds (spell slots, multiclass) and `_template.py` + examples; add each build's class to `TEST_CHARACTERS` or `EXAMPLES` in `builds/catalog.py` |
| `content/species/` | One file per species; a `SpeciesBuilder` subclass whose `_grant(data)` writes speed, size, features and spells into the character's sources. `data` is a `SpeciesGrants` scope, which also carries `character_level` and `spell_casting_ability` (the build's best mental ability, for species spells the build doesn't choose an ability for) - a species never takes the level as a constructor argument. Add each new builder to `SPECIES` in `content/species/catalog.py` |
| `content/feats/` | `general_feats.py`, `origin_feats.py`, `epic_boons.py`, `fighting_styles.py`; backgrounds are `content/backgrounds.py`, maneuvers `content/classes/fighter/maneuvers.py`. Each module ends with its list (`GENERAL_FEATS`, `ORIGIN_FEATS`, `EPIC_BOONS`, `FIGHTING_STYLES`, `MANEUVERS`), in class-name order; add a new feat, style or maneuver to it, or the Character Creator won't offer it. A new base class a parameter is annotated with needs an entry in `CHOICES` (`character_creator/registry.py`) |
| `content/items/` | `Items/` (item classes, by category), `Armor/`, `Weapons/` (each a package split by category, re-exported through `__init__.py`) |
| `engine/` (`character/`, `features/`, `spells/`, `items/`, `creatures/`, `ledger/`, `records/`) | `CharacterSources` (what builders fill in), `Character` (immutable: sources and queries, answered from its private ledger), `Grants` (the builder's scope), `Ledger/` (`ledger.py`: one part per concern - `AbilityIncreases`, `EquipmentTraining`, `Languages`, `Defenses`, `Senses`, `AbilityRequirements`, `Initiative`, `WornArmor`, `ArmorClass`, `HitPoints`, `Speed`, `CarryingCapacity`, `Spellcasting`, `Skills`, `SavingThrows`, `WeaponBonuses`, plus `Bonuses`, the shared flat+formula bonus shape; and `ledger_writer.py`, the write-only record `apply()` gets), `view.py` (`CharacterView`, `Formula`, `Value` - the one Protocol), `Content/` (the base classes content subclasses: `Effect`, `Feature`, `Improvements`, `FightingStyle`, `Item`, `AbstractWeapon`, `AbstractArmor`, `ExtraDamage`), `Records/` (`GrantStamp`, `SourcedValue`, `ToolProficiency`), `feature_grants.py` (`FeatureGrant`, `ExtensionTree`, `IfParentMissing`), `Creatures/` (stat blocks), `spells.py` (`SpellGrant`, `SpellReplacement`), `AbilityScores` (immutable base scores), `Inventory` (gear and gold) |
| `content/spells/` | `SpellFactory` and spell definitions |
| `content/classes/warlock/invocations/` | `InvocationFactory` and warlock invocations |
| `rules/` | The rules' names and numbers: `abilities.py`, `classes.py` (classes, subclasses, hit dice), `species.py`, `conditions.py`, `damage.py`, `creatures.py`, `dice.py` (`Dice`, `Die`), `numbers.py` (rules constants), `spellcasting.py`, `weapons.py`, `odds.py` (d20 odds), `reference.py` (the Rules dialog's text) |
| `utils/` | `table_utils.py`, `wording.py`, `qt_messages.py`, `item_sheet_settings.py` |
| `sheets/` | `character_sheet_writers.py` and the card renderers |

## Style rules

- `attrs` dataclasses, standard Python only — no external dependencies beyond `attrs`.
- Before implementing a new mechanic, read **one** existing analogous file — no more.
- All feats with ability score increases take an explicit `ability: Ability` parameter with validation.
- Shared rules numbers come from `rules/numbers.py` (`MAX_LEVEL`, `ALL_LEVELS`, `MAX_ABILITY_SCORE`, `MAX_PROFICIENCY_BONUS`, `MAX_ABILITY_MODIFIER`, `ability_modifier()`, ...) - never write `20`, `range(1, 21)` or `(score - 10) // 2`. A number that is one feature's own rule ("+2 to Strength", "maximum of 25") stays in the feature.
- A feature that grants a proficiency (skill, save, weapon, armor, tool) does it in its own `apply()`, so text and mechanics stay together; builders only `add_feature()` it.

## Running

```bash
python run_character_creator.py                          # all builds
python -c "
from rules.abilities import SkillConfig
from builds.characters.y2024_fighter_champion_osric_ironheart import Y2024FighterChampionOsricIronheartCharacterBuilder
from sheets.character_sheet_writers import HtmlCharacterSheetWriter
HtmlCharacterSheetWriter().write_character_sheet(Y2024FighterChampionOsricIronheartCharacterBuilder().build(), skill_config=SkillConfig.DEFAULT)
"
```

`SkillConfig.DEFAULT` — standard 5e. `SkillConfig.HOMEBREW` — condensed skills.
