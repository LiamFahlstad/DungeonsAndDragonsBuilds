# Plan: a folder structure that says what each part is

## How to use this document

This is a living plan. Tick **Status** in the same change as the step it
records. Write better solutions into **Revisions**, move answered **Open
questions** to **Decisions**, and log bugs found along the way with the
`discovered-issues` skill and fragile code with the `code-smells` skill.

**It starts after [naming-convention-plan.md](naming-convention-plan.md)
is finished** (all of its Steps 1-4 ticked). That plan renames every folder
and module to PEP 8 (`Core/Dice.py` to `core/dice.py`) but keeps where
everything is. This plan then moves things, using that plan's rename tool
and starting from its lowercase names. Don't start Step 1 here while that
plan has a step open, and if that plan is revised, check this one against it.

Like that plan, every step here moves files other work imports. No other
agent may edit code while a step runs.

## Goal

The user (2026-12-19): "I think these folders CharacterContent, Builds,
Core, Model, Combat and the subfolders and files under those folders have
difficult to understand relationship and naming convention is difficult to
understand. It needs a big overhaul / redesign / refactor."

After this plan:

1. **Each top-level folder is one layer, named for what it holds.** A
   reader can guess from the name alone what is inside and what is not.
2. **Imports point one way**, down the layers: a module imports only the
   layers listed before its own in **The target layout**, and
   `tests/codebase/test_layering.py` fails on any that point up.
3. **No cycle is hidden.** No `if TYPE_CHECKING:` block (the layering test
   already forbids it), no function-level import and no quoted annotation
   that only dodges a cycle (the guidelines' P10 smell). A cycle that a
   merge, split or moved name would create is fixed by moving a name down,
   in a design commit before the move (see **Import cycles** below).
4. **One thing lives in one place.** Everything about the College of Valor
   is in one file, and everything about the Bard in one folder.
5. **Code and the user's files are apart.** Build files and campaigns,
   which the user writes and the apps read, are not mixed into packages of
   engine code.
6. **No two modules share a vague name** (three `Definitions.py`,
   `Model/` beside `CharacterCreator/Model.py`, two `summons.py`). A base
   type in `engine/` and its instances in `content/` may share a stem
   (`engine/items/weapon.py` and `content/items/weapons/`,
   `engine/features/fighting_style.py` and `content/feats/fighting_styles.py`):
   the layer in the path says which is which.

## Where things are now (2026-12-19)

Counted from `git ls-files`, before the naming plan's renames:

| Folder | Modules | Lines | What it holds |
|---|---|---|---|
| `Core/` | 6 | 1,794 | Rulebook values: 47 enums in `Definitions.py`, `Dice`, the rules' numbers (`Rules.py`), slot tables, weapon rules, and `Wording.py`, which knows no rules |
| `Model/` | 72 | 14,493 | The character engine (`Character`, `CharacterSources`, `Grants`, `Ledger/`, `View`), the **base types** of all content (`Content/`: `Feature`, `Spell`, `Item`, `Weapon`, `Armor`), the **combat effect vocabulary** (`Content/CombatEffect.py`, `CombatArea`, `CombatModifiers`, `CombatTriggers`, `CombatGates`, `StandardActions`, `RulesConditions`), and the **stat-block types** (`Creatures/`) |
| `CharacterContent/` | 442 | 133,176 | Every class, subclass, species, feat, spell, item, invocation and tool proficiency |
| `Builds/` | 173 | 29,308 | The build files (`Characters/`, `Examples/`, `Tests/`, `GeneratedBuilds/`, `ItemSheets/`), **and** the builder API every build subclasses (`CharacterBuilder.py`, `StartingEquipment.py`), **and** the Character Creator GUI (`CharacterCreator/`) |
| `Combat/` | 226 | 99,576 | The combat engine (`Fight/`, `Arena/`, `Effects/`), its UI (`CombatUIQt/`), encounters and logs, **and** the monster catalog (`Monsters/`), **and** the campaigns with the user's logs (`Campaigns/`), **and** 11 dev scripts (`Tools/`) and data files (`Data/`) |
| `Presentation/` | 11 | 7,271 | The HTML sheets, cards and stat blocks |
| `Utils/` | 5 | 309 | Two text helpers, a Qt helper, the d20 odds (`DamageCalculator.py`) and the item sheets' campaign settings |
| `Scrapers/` | 11 | 3,511 | Wiki scrapers (and `Combat/Tools/scrape_monsters.py` is one more, elsewhere) |

### What makes it hard to read

**Names that don't say what's inside.**

- `Core/` and `Model/` don't tell a reader which holds what. "Core" holds
  the rulebook's values; "Model" holds the engine, the content base types,
  the combat effect vocabulary and the stat-block types.
- `Model/Content/` (the base *types* of content) beside `CharacterContent/`
  (the content itself). Both are "content". `Model/Content/` also holds 11
  combat modules that are not content types at all.
- Three `Definitions.py`: `Core/` (47 enums, 712 lines: abilities, skills,
  classes and all 28 subclass enums, species, sizes, damage types,
  languages, senses, conditions, dice), `Combat/` (fight phases, action
  costs, logged actions, combat statuses, condition rules text) and
  `CharacterContent/Invocations/` (the invocation names).
- Four `Weapons`: `Core/Weapons.py` (weapon rules), `Model/Content/Weapon.py`
  (the `Weapon` base), `CharacterContent/Items/Weapons/` (the weapons) and
  `CharacterContent/Items/Items/Weapons.py` (gear like a Butterfly Knife).
- Four `Tools`: `Model/Records/Tools.py` (a tool proficiency record),
  `CharacterContent/Items/Items/Tools.py` (Thieves' Tools as an item),
  `CharacterContent/ToolProficiencies/` and `Combat/Tools/` (dev scripts).
- `CharacterContent/Items/Items/`, and `Builds/CharacterCreator/Model.py`
  beside the top-level `Model/`.
- `Combat/Effects/` (lasting effects during a fight) beside
  `Model/Content/CombatEffect.py` (what a use does). Both are "combat
  effects".
- `SubClasses2024/` and `SubClassFeatures/` (no year) for the same edition,
  `SubClasses2014/` and `SubClassFeatures2014/` for the other; "SubClass"
  where the rules and the code's own enums say "Subclass".

**One thing in several places.** The College of Valor is
`CharacterContent/Classes/SubClasses2024/BardValor.py` (which features at
which level) plus `CharacterContent/Features/SubClassFeatures/Bard/BardValorFeatures.py`
(the features). The Bard is `Classes/BaseClasses/BardBase.py` plus
`Features/ClassFeatures/Bard/BardFeatures.py`. An Elf is `Species/Elf.py`
plus `Features/SpeciesFeatures/ElfFeatures.py`. `CharacterContent/` is
split by *kind of file* (builders here, features there), so every change to
one subclass touches two trees. 137 subclass builders and 140 subclass
feature modules mirror each other this way.

**Folders that mix layers.**

- `Builds/` holds data (build files), the API those files use, and a GUI.
- `Combat/` holds the simulator, but also the monster catalog that
  character builds import for Wild Shape forms and companions (13 imports
  from `Builds/`), campaigns with the user's logs, dev scripts and data.
- `Utils/` mixes helpers that know no D&D with rules math and one app's
  settings.

**Imports that point up, or that block the target** (measured with an AST
walk over every module, every import counted, also those inside functions;
rechecked 2026-12-20 by mapping today's modules to the target's layers):

| From | To | Why it's wrong |
|---|---|---|
| 7 feature modules (`WildShapeForms.py`, `PrimalCompanions.py`, Battle Smith, ...) | `Presentation/CreatureStatBlocks.py` | Content renders HTML through the sheet layer. Allowlisted in `test_layering.py` today. `format_creature_stat_block` returns HTML, so moving it down would put rendering in the engine (P14); content has to describe the creature and the sheet draw it (Step 2.1). |
| `Combat/Fight/badge_text.py` | `Presentation/FeatureCards.py` (`feature_label`) | Not up in the target order (`combat/` sits above `sheets/`), but the label is engine knowledge (where a character granted a feature), not sheet layout, so the simulator shouldn't need the sheet writer for it (Step 2.2). |
| `Combat/Encounters/campaigns.py` | `Combat/Campaigns/*/encounters.py` | And the campaigns import `Combat/Encounters/` back: a cycle. Only the entry points and two tools read the registry. |
| `Combat/Logs/encounter_log.py`, `Combat/Encounters/party_allies.py` | `Combat/Fight/` | And `Combat/Fight/` imports `Combat/Logs/` (10 lines) and `Combat/Encounters/` (`rebuild.py`): cycles inside the simulator. |
| `Builds/ItemSheets/*.py` | `Presentation/CharacterSheetWriters.py` | Not up in the target order either (`builds/` sits above `sheets/`), but data files call the writer themselves, against Goal 5 (Step 2.3). |
| `Model/Content/Weapon.py` | `Utils/DamageCalculator.py` | The engine depends on a grab-bag module for d20 odds. The move itself fixes it (Step 3: odds go to `rules/`). |
| `Utils/StringUtils.py` | `Core/Rules.py` (`MAX_LEVEL`) | `compress_level_progression` writes a feature's level ranges, so `utils/` would import `rules/`, above it, and not "know no D&D" (Step 2.5). |
| `Builds/CharacterBuilder.py` | `Builds/Examples/` | The builder API checks whether a build's module is in the examples folder to set `is_example`: `building/` would import `builds/`, above it (Step 2.6). |
| `Combat/Fight/monster_effect_text.py` (its `main`) | `CharacterContent/Spells/SpellClassConverter.py` | A dev CLI inside the simulator imports a dev tool; once the tool is in `tools/` (Step 6f), `combat/` would import `tools/` (Step 2.7). |
| `Model/Content/combat_adjustments.py` | `Model/Content/spell_enums.py`, `Model/View.py` | Fine today, but it reads a character, so it can't join the new `combat_effects/` layer below the engine (Step 4). |
| `Features/ClassFeatures/Druid/WildShapeForms.py`, `DruidFeatures.py` (in a function, line 242) | `SubClassFeatures/Druid/DruidMoonFeatures.py` (`CircleForms`) | The class reaches into a subclass. Not a layer edge, but once the Moon's levels and features are one module it is a cycle: `moon` imports `druid`, which imports `features`, which imports `wild_shape_forms`, which imports `moon` (Step 2.8). |

## The target layout

Folder and module names follow the naming plan (lowercase, `_` between
words). Listed **from the bottom layer up**: each may import only those
above it in this list. The test enforces it (Step 10).

```
utils/              Helpers that know no D&D.
                    wording.py, string_utils.py, table_utils.py, qt_messages.py
rules/              The rulebook as values, and nothing else.
                    abilities.py, classes.py, species.py, creatures.py,
                    damage.py, conditions.py, sourcebooks.py  (core/definitions.py, split by topic)
                    numbers.py (core/rules.py), dice.py (with Die), odds.py (utils/damage_calculator.py),
                    spellcasting.py (slot tables), weapons.py, reference.py + reference.json
combat_effects/     What a spell, a feature's use or a monster's ability does in a fight,
                    as data. Read by content and by the simulator; knows neither.
                    combat_effect.py, area.py, area_text.py, gates.py, modifiers.py,
                    triggers.py, action_type.py, standard_action.py (the names),
                    standard_action_effects.py (was standard_actions.py), rules_conditions.py
engine/             The character engine and the base types every piece of content is.
  character/        character.py, character_sources.py, grants.py, feature_grants.py,
                    class_levels.py, known_spells.py, inventory.py, ability_scores.py, view.py
  ledger/           (as now)
  records/          grant_stamp.py, sourced_value.py, tool_proficiency.py
  features/         feature.py, feature_text.py, feature_tags.py, feature_labels.py,
                    effect.py, improvements.py, fighting_style.py, extra_damage.py,
                    combat_adjustments.py (it reads a character, so not combat_effects/)
  spells/           spell.py, class_spell.py, spell_fields.py, spell_enums.py, spell_list.py, summons.py
  items/            item.py, item_improvements.py, weapon.py, armor.py,
                    weapon_mastery_effects.py, unarmed_strike_effects.py
  creatures/        combatants.py, monster_abilities/ (as now), monster_ability_text.py,
                    monster_stat_text.py
content/            Every class, subclass, species, feat, spell, item and monster.
  classes/          class_builder.py, class_proficiencies.py, spell_slots.py, spellcasting_table.py,
                    third_caster_spellcasting.py (Eldritch Knight, Arcane Trickster, Mystic Arts)
    bard/           bard.py (levels and multiclassing), features.py (class features)
      subclasses/   valor.py, lore.py, dance.py, ...      (2024: features + levels in one file)
      subclasses_2014/  swords.py, creation.py, ...
    druid/          ..., wild_shape_forms.py
    fighter/        ..., maneuvers.py
    warlock/        ..., invocations/ (names.py, factory.py, invocations.json)
  species/          species_builder.py, elf.py, elf_warcraft.py, ...   (traits + builder in one file)
  feats/            origin.py, general.py, epic_boons.py, fighting_styles.py
  backgrounds.py
  spells/           spell_classes/, spell_factory/, lists.py, spell_summons.py, the spell JSON
  items/            packs.py, gear/ (was items/items/), armor/, weapons/
  tool_proficiencies.py
  monsters/         catalog.py, cr_0/ ... cr_30/, monsters_raw.json
building/           The API a build file uses: character_builder.py, starting_equipment.py,
                    item_sheet.py
sheets/             The HTML character sheets, cards, stat blocks and compendiums (was presentation/),
                    item_sheet_settings.py
builds/             The user's build files only: characters/, examples/, generated/,
                    test_characters/, item_sheets/
combat/             The combat simulator.
  arena/, lasting_effects/ (was effects/), fight/ (with picker/), logs/, encounters/,
  ui/ (was combat_ui_qt/), turns.py, logged_actions.py, statuses.py (combat/definitions.py, split)
campaigns/          The user's campaigns: <campaign>/encounters.py, players.py, cheatsheet.md,
                    maps/, combat_logs/, player_logs/; __init__.py lists them; cheatsheet.md
                    (was combat/CHEATSHEET.md, which points at the campaigns' own)
character_creator/  The Character Creator GUI: ui.py, registry.py, loader.py, code_gen.py,
                    build_spec.py (was model.py)
tools/              Dev scripts: scrapers/, monsters/ (generate, score, stats, scrape),
                    generate_features/, spell_class_converter.py, prepare_encounters.py, ...
run_*.py            The entry points (may import anything)
```

Names inside `combat/`, `content/spells/spell_classes/` and `ledger/` that
aren't listed keep their names. The exact module names are fixed in the
rename map (Step 1), which is reviewed by hand like the naming plan's.

### Why this layout

- **Layers by role is the standard shape** for an application: the domain
  (`rules`, `combat_effects`, `engine`), the data built on it (`content`,
  `builds`, `campaigns`), and the apps on top (`sheets`, `combat`,
  `character_creator`), each importing only downward. The coding
  guidelines' P10 ("grouped by what things are, imports point one way") and
  P14 ("layers point down; describe apart from render") already ask for it; the folders don't yet
  show it.
- **`content/` is grouped by the thing, not by the kind of file.** A
  subclass is one module because a person adds, reads and fixes a subclass
  as one unit. Merged, a subclass module is about 370 lines at the median
  (115 for its levels plus 255 for its features) and about 900 at the most:
  well inside what the guidelines call a small module.
- **Base types stay in `engine/`, content in `content/`.** Every feature
  subclasses `engine.features.Feature`, just as every build subclasses
  `building.CharacterBuilder`. The engine imports no content; content imports
  the engine. This is today's rule (`Model` never names `CharacterContent`,
  model-refactor-plan Step 4), now readable from the folder names.
- **`combat_effects/` gets its own layer** because it already is one: ten of
  its eleven modules import only `Core` and each other. Content writes
  combat effects, monsters write them, the simulator reads them. Under
  `Model/Content/` it looks like a content base type, which it isn't. The
  eleventh, `combat_adjustments.py` (how a feature changes another
  feature's effect), reads a character (`CharacterView`) and the spell
  schools, so it stays with the features in `engine/features/`.
- **Monsters are content.** Builds import them for Wild Shape and
  companions, so they can't sit inside the simulator.
- **`builds/` and `campaigns/` hold only the user's files**, so a person
  editing a character or a campaign never opens a folder of engine code,
  and a code search over the packages doesn't wade through 154 build files
  and the logs.

### Considered and not taken

- **One root package** (`dnd/rules/`, `dnd/engine/`, ...), the src-layout
  standard for a library. This repo isn't installed or published, the
  generic top-level names it would protect (`utils`, `model`, `core`) are
  renamed or scoped here anyway, and it would make every import line
  longer. If the repo is ever packaged, it's one more pass of the same tool.
- **Folding this into the naming plan**, so each import line changes once.
  That plan is in flight, and its steps are pure renames (case and `_`).
  Keeping moves and merges apart keeps each commit reviewable. The second
  pass is the same script.
- **Keeping a subclass's levels and features in two modules side by side**
  (`valor.py`, `valor_features.py`). Cheaper, since nothing is merged, but it
  keeps the split every subclass edit trips over today.
- **Redesigning inside `combat/`.** [combat-clean-code-plan.md](combat-clean-code-plan.md)
  and [combat-ui-refactor-plan.md](../active/combat-ui-refactor-plan.md) own the
  simulator's inside. This plan only takes out what isn't the simulator
  (monsters, campaigns, tools, data), renames the two names that clash, and
  removes the cycles between its packages.

## What a move touches besides `import` lines

Everything the naming plan lists (strings with module paths, text in
Markdown, config, `.vscode/`, generators, case-only renames on Windows), and
these on top:

- **Merged modules** (subclass levels with their features, species with
  their traits): the body's uses change too. `BardValorFeatures.CombatInspiration()`
  in the levels file becomes `CombatInspiration()`; an importer's
  `from character_content.features.sub_class_features.bard import bard_valor_features`
  and its uses become `from content.classes.bard.subclasses import valor` and
  `valor.CombatInspiration`. Two merged modules may define the same
  top-level name; the tool must stop on that. A merge can also make an
  import cycle that two modules didn't have (below); the tool must stop on
  that too.
- **A name moved alone** (`core/definitions.py` split into seven modules,
  `feature_label` moving to the engine): every `from core.definitions import
  Ability, Skill, BardSubclass` line becomes one line per new module.
- **Files git doesn't track**: the campaigns' `CombatLogs/` and
  `PlayerLogs/` (git-ignored, `.gitignore` lines 228-229), generated
  builds and `Output/`. `git mv` doesn't move them, and they are the user's
  only copy of their fights. Back them up before Step 8 and move them with
  a plain move; update `.gitignore` in the same commit.
- **Code that walks folders**: the Character Creator's registry walks
  `base_classes/` and the subclass folders (the naming plan's Step 2 stops it
  reading file names, but not the folder paths); `generate_monsters.py`
  writes `cr_*/monsters.py` and the monsters `__init__.py`;
  `spell_class_converter.py` writes into `spell_classes/`;
  `catalog.py` imports each `cr_*` by name.
- **Agents and skills that say where files go**: `subclass-implementer`
  (writes a builder file and a features file today), `character-engine-dev`,
  `monster-designer`, `monster-balancer`, `content-scraper`,
  `spell-combat-effects`, `feature-combat-effects`, `character-creator-gui`,
  `combat-simulator`, and the skills `monster-stat-blocks`,
  `multiclass-builds`, `coding-guidelines`, `review-house-rules`. A path
  rewrite fixes their paths, but not an instruction that says "add both
  files", so each is read by hand in the step that changes it.
- **`tests/codebase/test_layering.py`**: its `LAYER_OF` and `MAY_IMPORT`
  name today's folders. Each step updates it for the packages it moves.

### Import cycles

Renaming or moving a whole module can't make a cycle: the import graph
keeps its shape. Three kinds of change in this plan can, and
`if TYPE_CHECKING:` is not available to hide one (`test_layering.py` fails
on it), nor is a function-level import that only dodges one:

- **A merge** joins two modules' imports: if A imports X and X imports B,
  merging A and B makes a cycle through X. Checked 2026-12-20 over today's
  graph: of the 137 subclass merges and the species merges, only the
  Circle of the Moon makes one (the Druid's `WildShapeForms.py` imports the
  Moon's `CircleForms`; fixed first in Step 2.8). Merging `standard_action.py`
  into `standard_actions.py` makes one too (`combat_effect`,
  `combat_modifiers`, `combat_triggers` and `rules_conditions` import the
  names, and `standard_actions` imports them), so those two stay apart
  (Step 4).
- **A split** (`core/definitions.py`, `combat/definitions.py`) gives names
  that used each other new homes. Checked: `core/definitions.py`'s names
  form a tree (`CharacterClass` uses `Ability` and `Die`; the subclass
  enums use `Subclass` and `Sourcebook`; nothing points back), and
  `combat/definitions.py`'s only inner use is `tracked_condition_names` on
  `CombatStatus`. A split that keeps those pairs' order has no cycle.
- **A moved name** takes its imports along (`feature_label` needs
  `Character`; Step 2's moves each say what they take).

So the rename tool checks the graph after the whole map (Step 1), counting
function-level imports as edges, and stops on every new cycle. A cycle it
reports is fixed by moving a name down, in a design commit before the move.
Two habits keep new ones out:

- **A class's modules never import its subclasses.** A subclass module
  imports its class's modules; when the class needs to know about a
  subclass's feature, the feature tells it (an extension or a value it
  grants that the class reads), not an import.
- **A package's `__init__.py` holds only its docstring**, no re-exports. A
  re-export makes importing one module of a package import all of it, which
  turns two sibling packages that import each other's modules into a cycle.
  (Today's `__init__.py` files that re-export, such as `combat/monsters/` and
  `combat/combat_ui_qt/`, keep doing so until a step moves them, and that
  step checks them with the graph.)

## Steps

Each step is one or more commits, each self-contained: it builds,
typechecks, passes the full suite (after deleting `__pycache__/` folders)
and leaves the tool's report empty, so any one can be reverted. Moves are
commits of their own, apart from design changes (the guidelines' "moves
apart from design apart from fixes"). Build sheets don't change: the golden
snapshots are keyed by class name, and every snapshot diff is read with the
`snapshot-diffs` skill, never waved through.

### Step 0. Agree the target

The user reviews **The target layout** and **Decisions** below and changes
what they want changed. Until then the decisions are proposals.

### Step 1. Teach the rename tool to move, merge and split

The naming plan's `.claude/skills/coding-guidelines/rename_modules.py`
renames modules from a map. Add, each with a test in
`tests/tooling/test_skill_scripts.py`:

1. **Merge:** several old modules into one new one. Their imports are
   joined and deduplicated, the body's `Module.name` uses of a module being
   merged in become `name`, and a top-level name defined in two of them
   stops the run.
2. **Move a name:** `old.module:Name -> new.module`, rewriting each import
   of it, and splitting an import line that brings names from several new
   homes.
3. **Untracked files:** listed in the map, moved with a plain move after a
   copy to a backup folder outside the repo, never deleted.
4. **Cycle check:** builds the module import graph as it will be after the
   map (merges joined, split modules' names in their new homes, moved names
   with their imports), counting imports inside functions as edges, and
   lists every cycle that today's graph doesn't have. A run with one stops
   (see **Import cycles**).

Then write the whole target map (`folder_structure_map.json`, beside the
naming plan's map) and run it with `--dry-run` on the full repo. It lists
every move, merge and moved name, every collision, every new cycle, and
every string, glob or `importlib` call the tool can't rewrite, for a person
to review. The map pairs a subclass's levels with its features by the
import between them, not by name: the 2014 Druid circles don't match
(`DruidCircleOfDreams.py` imports `DruidDreamsFeatures.py`).

**Check:** the tool's tests, and the full dry run with no collisions and no
new cycles except those Step 2 removes.

### Step 2. Make every import point down, before anything moves

Design changes with behavior kept, so the moves after them are only moves.
One commit each:

1. **Content describes a creature, the sheet draws it.**
   `format_creature_stat_block` returns HTML, so it stays in the sheets.
   `feature_text.StatBlock` holds the creature (its `ExtendedCombatantData`,
   and the Wild Shape options `retain_mental_abilities` and `temp_hp_text`)
   instead of finished HTML, and the sheet renders it. The seven content
   importers put a `StatBlock` in their description instead of calling the
   formatter; where a plain description embeds a stat block today, it gains
   the block (the engine-simplification plan's "creatures this feature
   shows" follow-up). Sheets must stay byte-identical; read every snapshot
   diff. `test_layering.py`'s `LAYER_ALLOWLIST` is then empty.
2. **`feature_label`** (a feature's origin label, "Bard Level 9") moves from
   `presentation/feature_cards.py` to `model/feature_labels.py` with its
   helper `_label_for` (it needs `Feature`, `feature_text`, `Character` and
   `GrantStamp`, none of which import it back), and goes to
   `engine/features/feature_labels.py` in Step 5.
   `combat/fight/badge_text.py` and the cards import it there.
3. **Item sheet files become data:** each `builds/item_sheets/` module
   returns its sheets' items instead of calling the writer, and
   `run_item_sheets.py` writes them.
4. **The cycles inside `combat/`:** list every edge between `arena/`,
   `effects/`, `fight/`, `logs/` and `encounters/` with the layering
   script, fix an order (log file format and I/O at the bottom, then the
   map and lasting effects, then the fight, then encounters and logs that
   rebuild a fight from it, then the UI), and move the few names that break
   it: the log keys (`FROM_KEY`, `START_KEY`, `DefinitionKind`) and round
   helpers that `logs/` and `encounters/` take from `fight/`, and
   `fight/rebuild.py`'s need for `encounters/`. Moving the names is the
   fix; an import pushed into a function is not. Add `combat/`'s packages to
   `test_layering.py` as layers of their own.
5. **Level progressions leave `utils/`.** `compress_level_progression`
   (`utils/string_utils.py`, used by five feature modules to write "levels
   1-4: ...") defaults to `MAX_LEVEL`, so it knows the rules. It moves to
   `model/content/feature_text.py`, beside the other text a feature builds,
   and `utils/` imports no `core`.
6. **`building/` names no build folder.** `CharacterBuilder.build()` sets
   `is_example` by checking whether its own subclass's module starts with
   `Builds.Examples.`. The code that loads a group of builds knows whether
   it loaded the examples and sets it instead, so `CharacterBuilder.py`
   no longer imports `Builds.Examples`.
7. **The monster effect draft CLI leaves the simulator.** The `main` of
   `combat/fight/monster_effect_text.py` (a dev command that prints a
   monster ability's effects as Python, the only user of
   `SpellClassConverter.source_of` outside the converter) moves to
   `combat/tools/draft_monster_effects.py`, which Step 8 moves to
   `tools/monsters/`.
8. **The Druid stops naming the Circle of the Moon.** `WildShapeForms.py`
   (module level) and `DruidFeatures._rules` (a function-level import,
   line 242) ask `character.has_feature(CircleForms)` to pick the Wild Shape
   CR limit and the forms. Circle Forms tells Wild Shape instead (for
   example as an extension of Wild Shape, or a value it grants that Wild
   Shape reads), so the class modules import nothing from a subclass and
   the Moon merge in 6d makes no cycle. Sheets byte-identical.

**Check:** `test_layering.py` with the cleaned allowlists, the combat tests,
one reopened fight in the combat UI (`run-apps`), and Step 1's dry run
reporting no new cycle.

### Step 3. `rules/` and `utils/`

- `core/` becomes `rules/`. `core/definitions.py` splits by topic into
  `abilities.py` (Ability, Skill, HomeBrewSkill, SkillConfig), `classes.py`
  (CharacterClass, Subclass and every subclass enum), `species.py`,
  `creatures.py` (CreatureSize, Language, Sense), `conditions.py`
  (Condition), `damage.py` (DamageType, DAMAGE_TYPE_COLORS) and
  `sourcebooks.py`. `Die` and `DiceRollCondition` go to `dice.py`, beside
  `Dice`, which already imports `Die`. The map's review settles the few odd
  ones (`PaladinEbonBladeRune`, `WarlockGenieKind`, the hit-die constants,
  `ArmorType`, `enum_text`, ...), keeping the split's order (see **Import
  cycles**): `sourcebooks`, `abilities` and `dice` import no other new
  module, and `classes` imports those three. `core/rules.py` becomes
  `rules/numbers.py`, `spellcasting_rules.py` `spellcasting.py`.
- `utils/damage_calculator.py` (d20 odds) becomes `rules/odds.py`;
  `combat/data/rules_reference.py` and `.json` become `rules/reference.py`
  and `reference.json`.
- `core/wording.py` moves to `utils/`, which then (after Step 2.5) holds
  only helpers that know no D&D and imports nothing of the project's but
  itself. `utils/item_sheet_settings.py` waits for Step 9.

Two commits: the move of `core/` with the split, then the rest.
**Check:** the full suite, `./typecheck.sh`, the tool's report.

### Step 4. `combat_effects/`

Ten of the 11 combat-vocabulary modules leave `model/content/` for a
top-level `combat_effects/`, losing the repeated `combat_` in their names
(`combat_area.py` to `area.py`). `combat_adjustments.py` stays behind (it
reads `CharacterView` and `School`, both engine) and goes to
`engine/features/` in Step 5. `standard_action.py` (the names) and
`standard_actions.py` (what each does) stay two modules: merged, they would
make a cycle with `combat_effect`, `combat_modifiers`, `combat_triggers` and
`rules_conditions`, which import the names while `standard_actions` imports
them. `standard_actions.py` becomes `standard_action_effects.py`, like
`weapon_mastery_effects.py`, so the two names no longer differ by one `s`.
Weapon mastery and Unarmed Strike effects wait for Step 5: they need
`Weapon`.

Before the move, compare `combat/definitions.py`'s `ConditionRule` (each
condition's rules text) with `rules_conditions.py` (what each does). If they
say the same rule twice, log it in code-smells for a later fix; this step
only moves.

**Check:** the suite and the combat UI tests.

### Step 5. `engine/`

`model/` becomes `engine/`, and its `content/` and loose modules split by
what they are: `character/`, `features/` (with `combat_adjustments.py` and
`feature_labels.py`), `spells/`, `items/` (with
`weapon_mastery_effects.py` and `unarmed_strike_effects.py`), `creatures/`,
`ledger/`, `records/` (`tools.py` becomes `tool_proficiency.py`). The new
subpackages import each other's modules both ways (a `Feature` reads a
`CharacterView`, the `Character` holds features), which is fine between
modules with no cycle, but only while their `__init__.py` files re-export
nothing (see **Import cycles**). The
character's own spells module (`model/spells.py`) becomes
`engine/character/known_spells.py`, so it isn't confused with the `Spell`
type. Update [engine-explained.md](../engine-explained.md)'s tables and its
folder sketch in the same commit.

**Check:** the suite, the build snapshots, `./typecheck.sh`.

### Step 6. `content/`

`character_content/` becomes `content/`, one commit per row, smallest first:

| Commit | What moves |
|---|---|
| 6a | the folder rename; `items/items/` to `items/gear/` (its `weapons.py` and `tools.py` get names that don't clash, e.g. `novelty_weapons.py`, `tools.py` kept); `tool_proficiencies/proficiencies.py` to `tool_proficiencies.py`; `summons/spell_summons.py` to `spells/spell_summons.py` (not `summons.py`, which `engine/spells/` has) |
| 6b | feats: `features/character_feats/` to `feats/` (`origin.py`, `general.py`, `epic_boons.py`) and `backgrounds.py`; `combat_features/fighting_styles.py` to `feats/fighting_styles.py` |
| 6c | species: each `species/<x>.py` merged with `features/species_features/<x>_features.py` into `species/<x>.py` |
| 6d ... | classes, **one commit per class**: `base_classes/<x>_base.py` to `classes/<x>/<x>.py`, `class_features/<x>/` to `classes/<x>/features.py` (and its extra modules, e.g. `wild_shape_forms.py`), and each subclass's levels and features merged into `classes/<x>/subclasses/<name>.py` or `subclasses_2014/<name>.py`. The subclass's short name, without the class or the "Path of the" / "Circle of": `berserker.py`, `dreams.py`. Maneuvers go to `fighter/`, invocations to `warlock/invocations/`. The shared modules (`class_builder.py`, `class_proficiencies.py`, `spell_slots.py`, `spellcasting_table.py`, and `sub_class_features/third_caster_spellcasting.py` as `third_caster_spellcasting.py`) go first, with the first class. The Druid goes after Step 2.8, which the Moon merge needs. |
| 6e | monsters: `combat/monsters/` to `content/monsters/`, `combat/data/monsters_raw.json` beside them. `generate_monsters.py` writes to the new paths; regenerate, and the generated files must differ from the moved ones in import paths only. |
| 6f | `features/feature_generation/` to `tools/generate_features/`, and `spells/spell_class_converter.py` to `tools/`, with their output paths. `.gitignore`'s line for the generator's scratch `Output.py` (line 231) follows. Text files no code reads (`general_feats.txt`, `origin_feats.txt`, `species.txt`, `spells_list.txt`, `spells_list_eberron.txt`; check each with a grep first) move to `SourceTexts/`. |

Each class commit also updates the Character Creator's registry to walk
`content/classes/*/subclasses*/`, the `subclass-implementer` agent's
instructions (one file per subclass now) and the `new-content-check`
baseline's file mapping. The commit for the first class is the test of the
whole pattern: look at it in the Character Creator before doing the rest.

**Check per commit:** the suite, the snapshots unchanged, the creator tests;
after 6d's last class, the Character Creator window (`run-apps`).

### Step 7. `building/`, `builds/` and `character_creator/`

- `builds/character_builder.py`, `starting_equipment.py` and `item_sheet.py`
  move to `building/`.
- `builds/character_creator/` becomes the top-level `character_creator/`;
  its `model.py` becomes `build_spec.py`, after the class it holds.
- `builds/` keeps only build files: `characters/`, `examples/`,
  `test_characters/`, `item_sheets/`, and `generated_builds/` becomes
  `generated/`. Its README and QUICKSTART follow.
- `pytest.ini`'s `norecursedirs` and the creator's output folder follow.

**Check:** the suite, the creator tests, generating and loading one build in
the Character Creator.

### Step 8. `campaigns/` and the simulator's own names

1. Back up the campaigns' untracked logs. `combat/campaigns/` becomes the
   top-level `campaigns/`, with `combat_logs/` and `player_logs/` inside
   each campaign; `.gitignore` and the log paths in `combat/logs/` follow.
   The registry (`combat/encounters/campaigns.py`) moves to
   `campaigns/__init__.py`; only the entry points and tools import it, so
   `combat/` no longer imports any campaign. (This one `__init__.py` holds
   code: it is the registry, and nothing below `campaigns/` imports it.)
   `combat/CHEATSHEET.md`, which only points at each campaign's own cheat
   sheet, becomes `campaigns/CHEATSHEET.md`.
2. `combat/effects/` becomes `combat/lasting_effects/` (its own docstring:
   "Lasting effects in a fight"), so it no longer reads like
   `combat_effects/`. `combat/combat_ui_qt/` becomes `combat/ui/`, matching
   `tests/combat/ui/`. `combat/definitions.py` splits into `turns.py`
   (`Phase`, `ActionCost`), `logged_actions.py` (`Action`) and `statuses.py`
   (`CombatStatus`, condition rules text).
3. `combat/tools/` moves to `tools/` (`tools/monsters/` for the monster
   scripts), and `combat/data/` is gone (emptied in Steps 3 and 6e).

**Check:** the suite, `combat-ui-explore`'s sweep, and reopening a logged
fight of each campaign: the logs must load unchanged.

### Step 9. `sheets/` and `tools/`

- `presentation/` becomes `sheets/`; `utils/item_sheet_settings.py` moves in.
- `scrapers/` becomes `tools/scrapers/`. Every script in `tools/` runs with
  `python -m tools.<...>` from the repo root.

**Check:** the suite, and one character sheet, an item sheet and the monster
sheets rendered (`run-apps`).

### Step 10. Keep it that way

- `test_layering.py` names the target's layers and their order, with empty
  allowlists.
- The test folders follow the code where its folder was renamed:
  `tests/core/` to `tests/rules/`, `tests/model/` to `tests/engine/`,
  `tests/presentation/` to `tests/sheets/`, `tests/creator/` to
  `tests/character_creator/`, `tests/combat/monsters/` to
  `tests/content/monsters/`, `tests/combat/effects/` to
  `tests/combat/lasting_effects/`. This overrides the naming plan's
  Decision 5 for these six, because after the moves their names would point
  at folders that no longer exist. `test_test_layout.py` follows.
- `test_layering.py` also fails on a package `__init__.py` outside
  `campaigns/` that imports a project module (see **Import cycles**), with
  an allowlist of today's re-exports (`content/monsters/`, `combat/ui/`, ...)
  that shrinks as they're removed.
- A new top-level `ARCHITECTURE.md` (the common name for this kind of file):
  the layer list above, one paragraph per layer, and "where do I put X?"
  answers for a new subclass, spell, monster, campaign and build. CLAUDE.md
  and README.md link to it, and each top-level package's `__init__.py`
  docstring says what it holds and what it may import.
- The `coding-guidelines` skill states the layout's rules: content grouped by
  the thing; a base type in `engine/`, its instances in `content/`; no module
  named `definitions`, `utils` outside `utils/`, or after its folder; a
  class's modules never import its subclasses; a package's `__init__.py`
  holds only its docstring; a cycle is fixed by moving a name down.
- The agents and skills listed above are read once more against the final
  layout, and the `agent-index` is rebuilt.

## Order and verification

Steps 0-10 in order, after the naming plan, each while no agent edits code.
After the last step, run every app once (`run-apps`): the Character Creator
for a new and a loaded build, a reopened fight of each campaign in the
combat UI, and the sheets. Then a `code-reviewer` pass over the whole range
of commits, against this plan.

## Status

- [x] Step 0. Agree the target (2026-12-20: the user, "Do Notes\done\folder-structure-plan.md")
- [x] Step 1. Teach the rename tool to move, merge and split (2026-12-20)
- [x] Step 2. Make every import point down (2026-12-20)
  - [x] 2.1 Content describes a creature, the sheet draws it (2026-12-20)
  - [x] 2.2 `feature_label` moves to `model/feature_labels.py` (2026-12-20)
  - [x] 2.3 Item sheet files become data (2026-12-20)
  - [x] 2.4 The cycles inside `combat/` (2026-12-20)
  - [x] 2.5 Level progressions leave `utils/` (2026-12-20)
  - [x] 2.6 `building/` names no build folder (2026-12-20)
  - [x] 2.7 The monster effect draft CLI leaves the simulator (2026-12-20)
  - [x] 2.8 The Druid stops naming the Circle of the Moon (2026-12-20)
- [x] Step 3. `rules/` and `utils/` (2026-12-20)
  - [x] 3a `core/` becomes `rules/`, `core/definitions.py` split (2026-12-20)
  - [x] 3b `rules/odds.py` and `rules/reference.py` (2026-12-20)
- [x] Step 4. `combat_effects/` (2026-12-20)
- [x] Step 5. `engine/` (2026-12-20)
- [x] Step 6. `content/` (2026-12-20)
  - [x] 6a The folder rename and the small moves (2026-12-20)
  - [x] 6b Feats (2026-12-20)
  - [x] 6c Species (2026-12-20)
  - [x] 6d Classes (2026-12-20)
    - [x] The Bard and the shared modules (2026-12-20)
    - [x] The other classes (2026-12-20)
  - [x] 6e Monsters (2026-12-20)
  - [x] 6f Generators and text files (2026-12-20)
- [x] Step 7. `building/`, `builds/` and `character_creator/` (2026-12-20)
- [x] Step 8. `campaigns/` and the simulator's own names (2026-12-20)
  - [x] 8a `campaigns/` (2026-12-20)
  - [x] 8b The simulator's own names (2026-12-20)
  - [x] 8c `combat/tools/` to `tools/` (2026-12-20)
- [x] Step 9. `sheets/` and `tools/` (2026-12-20)
- [x] Step 10. Keep it that way (2026-12-20)

## Decisions

Proposed 2026-12-19 by Claude, following the user's standing "follow best
practice". Agreed 2026-12-20, when the user asked for the plan to be carried
out (Step 0).

1. **Layers by role, top level**, in the order of the target layout,
   enforced by `test_layering.py`. No single root package.
2. **`content/` grouped by the thing:** a class's folder holds its levels,
   its features and its subclasses; **one module per subclass** and per
   species, levels and features merged.
3. **2024 subclasses in `subclasses/`, 2014 in `subclasses_2014/`**, each
   named by its short name. The edition stays visible in the path, as the
   build files' `Y2014_` / `Y2024_` prefix keeps it visible there.
4. **Base types in `engine/`, split by kind** (`features/`, `spells/`,
   `items/`, `creatures/`); the combat effect vocabulary in its own
   `combat_effects/` below the engine, except `combat_adjustments.py`,
   which reads a character and stays with the features.
5. **Monsters are content** (`content/monsters/`).
6. **The user's files apart from code:** `builds/` holds only build files,
   `campaigns/` the campaigns and their logs.
7. **Dev scripts in `tools/`**, scrapers included.
8. **No module named `definitions`**: `core/definitions.py` and
   `combat/definitions.py` split by topic, the invocations' becomes
   `names.py`.
9. **The test folders follow renamed code folders** in Step 10 (six
   folders), overriding the naming plan's Decision 5 for them.
10. **Inside `combat/`, only names and cycles change.** Its packages' design
    stays with the combat plans.
11. **No hidden cycles.** A cycle that a merge, split or moved name would
    make is fixed by moving a name down before the move, never with
    `if TYPE_CHECKING:`, a function-level import or a quoted annotation.
    The rename tool checks the graph after the whole map and stops on a new
    cycle.
12. **A class never imports its subclasses**, and **a package's
    `__init__.py` holds only its docstring** (the campaign registry
    excepted). These two keep the merged subclass modules and the split
    `engine/` free of cycles.
13. **Content describes, the sheets render.** A stat block in a feature is a
    `StatBlock` holding the creature, not HTML.

## Open questions

(none yet; Step 0 may raise some)

## Revisions

1. **A check against the repo** (2026-12-20). An import scan mapped every
   module to its target layer, and a module-level import graph was rebuilt
   with the planned merges applied. It found:
   - Four upward imports the first draft missed: `string_utils` → `core.rules`,
     `CharacterBuilder` → `Builds.Examples`, the monster effect draft CLI →
     `SpellClassConverter`, and `combat_adjustments` → the engine. They became
     Steps 2.5-2.7, plus `combat_adjustments.py` staying in `engine/features/`.
   - Two cycles the merges would make: the Circle of the Moon (Step 2.8) and
     `standard_action` with `standard_actions` (kept apart, the second
     renamed `standard_action_effects.py`). Added **Import cycles**, Goal 3,
     the tool's cycle check (Step 1.4) and Decisions 11-12, so no step
     reaches for `if TYPE_CHECKING:`.
   - Step 2.1 moved `format_creature_stat_block` into the engine, but it
     returns HTML (P14). Now `StatBlock` holds the creature and the sheet
     renders it (Decision 13).
   - Goal 2 had the direction backwards. Goal 6 (no shared vague names) was
     broken by two `summons.py`; the content one keeps `spell_summons.py`, and
     the goal now allows a base type and its instances to share a stem
     across layers.
   - Smaller gaps: `badge_text` and the item sheets don't point up in the
     target order (Steps 2.2 and 2.3 stay, for other reasons);
     `engine/creatures/` named files that don't exist; `feature_label`'s
     destination; `ThirdCasterSpellcasting.py`, `species.txt`,
     `combat/CHEATSHEET.md`, a campaign's `players.py` and `.gitignore`
     line 231 had no place; `Die` goes to `dice.py`; `tests/combat/effects/`
     follows its code folder (six test folders, not five); 2014 Druid
     subclasses pair with their features by import, not by name.
2. **Step 2 before Step 1** (2026-12-20). Step 2's design changes need no
   tool, and with them done, Step 1's dry run should report no new cycle at
   all instead of "none except those Step 2 removes".
3. **Step 2.1 as built** (2026-12-20). `StatBlock` holds the creature and the
   Wild Shape options; `presentation/creature_stat_blocks.py` draws it
   (`render_stat_block`). A plain description that showed stat blocks now
   returns them from a new `Feature.stat_blocks()` hook, and
   `feature_description()` in the same module joins the text and the drawn
   blocks, one per line, for the source-text sheets, the combat UI's
   feature panels, badges and picker, and the Character Creator. Sheets are
   byte-identical except the Beast Master's Primal Companion: its three
   beasts were one HTML string, and are now three `StatBlock`s, so the three
   tables sit on three lines (markup only, text identical; goldens updated).
4. **Steps 2.2 and 2.6 as built** (2026-12-20). The origin-label regex moved
   with `feature_label` and is public there (`LEVEL_LABEL`), since the spell
   cards read it too. `is_example` left the character altogether: only the
   output folder used it, so `get_output_folder(character, example=...)`
   takes it from `run_character_creator.py`, which knows it loaded the
   examples.
5. **Steps 2.5, 2.7 and 2.8 as built** (2026-12-20).
   - 2.5: `compress_level_progression` was all of `utils/string_utils.py`, so
     the module is gone; the target layout's `utils/` has no `string_utils.py`.
   - 2.7: the CLI is `python -m combat.tools.draft_monster_effects`; HOWTO.md
     and the `monster-stat-blocks` skill name it.
   - 2.8: `wild_shape_forms.py` defines `WildShapeBoost`, a Feature base whose
     methods give a form's Temporary Hit Points, AC and highest Challenge
     Rating; Circle Forms is one and holds the Moon's numbers. Wild Shape
     finds it with `CharacterView.get_features_by_type` (new on the view;
     `Character` had it, its TypeVar is no longer bound to `Feature` so it
     satisfies the Protocol). The Druid's modules import nothing from a
     subclass; the sheets are byte-identical.
6. **Step 2.3 as built** (2026-12-20). Each `builds/item_sheets/` function
   returns an `ItemSheet` (title, output path, gear), a new type in
   `builds/item_sheet.py` that Step 7 moves to `building/` with the rest of
   the build-file API; `run_item_sheets.py` writes them. The item sheets are
   byte-identical to HEAD's.
7. **Step 2.4 as built** (2026-12-20). The order inside `combat/`, bottom up:
   `definitions.py`; `logs/` (`files.py`, `player_log.py`, and a new
   `combatant_origin.py` holding `FROM_KEY`, `START_KEY` and
   `DefinitionKind`, moved from `fight/combatant.py`); `effects/`; `arena/`;
   `encounters/`; `campaigns/`; `fight/`; then the UI, tools and data. The
   one module that broke it the other way, `logs/encounter_log.py` (one
   encounter's log: it needs the fight's names, the arena's keys and the
   scenario), moved up to `fight/encounter_log.py`, beside `log.py` and
   `rebuild.py`; with it the fight's own log keys needed no move.
   `test_layering.py` has these as layers. One allowlist entry is left:
   the campaign registry (`encounters/campaigns.py`) imports the campaigns,
   which import the encounters' definitions; Step 8 moves it.
8. **Step 1 as built** (2026-12-20). The moves live in a script of their own,
   `move_modules.py`, beside `rename_modules.py` (whose pure helpers it
   imports): renaming in place and moving across the tree work from
   different maps, and one 2,000-line script would break the guidelines'
   small modules. Its map, `folder_structure_map.json`, has one entry per
   step, each written in the paths of the tree as that step finds it, since
   every step moves what the next one names. So instead of one dry run of the
   whole map, each step is dry-run (`apply --step S --dry-run --diff`) and
   its report read right before it's applied; the cycle check compares that
   step's new tree with the one before it. Tests:
   `tests/tooling/test_move_modules.py` (a move with absolute, relative,
   module-by-name and text references; a folder with untracked logs; a merge;
   a name two merged modules define; moved names with their imports and a
   module's `Module.Name` uses; a module emptied by its moves; a new cycle;
   the dry run).
9. **Step 3a as built** (2026-12-20). `core/definitions.py` split as planned,
   with the odd ones placed: the hit-die constants and every class-specific
   enum (`PaladinEbonBladeRune`, `DruidLandType`, `WarlockGenieKind`, the
   Vestige ones, `BarbarianStormEnvironment`) in `classes.py`; `ArmorType`
   in a new `rules/armor.py`; `enum_text` in `utils/wording.py`, beside the
   rest of `wording`. The tool learned on the way: a removed module inside a
   moving folder is removed, not moved; mentions of a removed module stay as
   they were and are listed for a person (there's no one new path to point
   them at); top-level imports from the same new module become one line, and
   a moved name's standard-library imports go with the module's own. By
   hand: the build-file codegen's registry (it read every class in
   `core.definitions`, now each `rules/` module), the two generators' import
   lines (`spell_class_converter.py`, `generate_monsters.py`), a quoted
   annotation and an `inspect` over the module, and the docs that named
   `core/definitions.py`. Plans in `Notes/` keep the old name: they're
   history. `test_layering.py`'s `core` layer is now `rules`. The generated
   `combat/monsters/cr_*/monsters.py` were rewritten by the tool like any
   module, not regenerated: `generate_monsters.py` no longer reproduces them
   (DI-156).
10. **Step 3b as built** (2026-12-20). `utils/damage_calculator.py` is
    `rules/odds.py` and the Rules dialog's loader and text are
    `rules/reference.py` and `reference.json`; `combat/data/` keeps only
    `monsters_raw.json`. `test_layering.py` now has `utils/` (helpers) at
    the bottom, under `rules/`: `rules/odds.py` writes its report with
    `utils/table_utils.py`, and nothing in `utils/` imports the project.
11. **Step 4 as built** (2026-12-20). The ten modules moved as planned, all
    references rewritten by the tool, with no hand edits beyond the tests'
    lists: `test_layering.py` has a `combat_effects` layer between `rules/`
    and the engine (it imports only `utils/`, `rules/` and itself), and the
    text-reader and reflection-site tests scan the new folder. The
    `ConditionRule` comparison found each condition's rule written twice
    (glossary text for the dialog, modifiers and Notes for the fight):
    CS-065, for later. The combat-effects skill's script was named
    `combat_effects.py`: run as a script, its folder comes first on
    `sys.path`, so `import combat_effects` found the script, not the package.
    It is `effects.py` now, its mentions rewritten (the shared logs under
    their lock). No other script shares a top-level package's name.
12. **Step 5 as built** (2026-12-20). `model/` is `engine/`, split as the
    target layout says; `ledger/`, `creatures/` and `records/` moved whole
    (`records/tools.py` became `tool_proficiency.py`), `spells.py` became
    `character/known_spells.py`. The map names those three subfolders, not
    `model` itself: `model/` scatters, and the tool learned that a scattered
    folder's name is rewritten only where it stands alone, so
    `model/content/` can't turn into a nonexistent `engine/content/`; a folder
    that moves whole now takes every path under it along in text
    (`model/ledger/x.py`, `` `model/ledger` ``). `test_layering.py`'s `model`
    layer is `engine`; the engine-import test now imports every module under
    `engine/` (it globbed `model/*.py`, so it would have passed on nothing);
    `review-house-rules`' engine folders, the comments, the agent and skill
    docs and `engine-explained.md`'s sketch say `engine/`. Plans in `Notes/`
    keep `model/` where it's history, and `tests/model/` waits for Step 10.
13. **Step 6's module names keep their prefix** (2026-12-20, Claude, while
    carrying it out). The draft named a class's features `features.py` and a
    subclass by its short name (`valor.py`, `dreams.py`), feats
    `origin.py` and `general.py`. Three things argue against that here: the
    Character Creator's build-file codegen keys modules by their bare name
    (`registry.name_to_import`), build files import modules by name and use
    them as `origin_feats.Tough()`, and the short names collide (`moon` is a
    Bard and a Druid subclass, `shadow` a Cleric's, a Monk's and a
    Sorcerer's, `swashbuckler` a 2014 and a 2024 Rogue's). A module called
    `origin` would also shadow every `origin=` the features pass. So module
    names stay unique and say what they hold: `classes/bard/bard.py`,
    `classes/bard/bard_features.py`, `classes/bard/subclasses/bard_valor.py`
    (the level module's name, its features merged in),
    `feats/origin_feats.py`, `feats/epic_boons.py`. The folders still group
    by the thing, as Decision 2 says.
14. **Step 6a as built** (2026-12-20). Two tool runs, one commit: the plain
    rename `character_content/` to `content/` first (a folder that moves
    whole, so every path and dotted name under it follows; the tool learned
    the dotted half on the way), then the moves inside it. `items/items/` is
    `items/gear/`, its `weapons.py` `weapon_items.py` (Items such as a Net or
    a +1 Weapon, not `Weapon`s). The bare word `character_content` was left
    by the tool; where it was code (three tests and the usage-tags script
    built paths from it, so they would have scanned nothing) and in
    comments, it now says `content`.
15. **Steps 6b and 6c as built** (2026-12-20), one commit, since the build
    files import both. Feats are `content/feats/` (`origin_feats.py`,
    `general_feats.py`, `epic_boons.py`, `fighting_styles.py`) and
    `content/backgrounds.py`. Each species module holds its traits now, the
    traits first and the builder after. A build that imported both
    `goliath` and `goliath_features` keeps the one import (the tool learned
    that a name already bound to the merged module isn't a conflict, and to
    merge in place: the species file stays, its features file goes). The
    creator's registry finds the feats in `content/feats/` and each species'
    traits in its module, for the build-file codegen.
16. **What 6b/6c's tests missed** (2026-12-20). A scanner that finds content
    by folder path loses what moves out of that folder without failing: the
    improved-description render test and new-content-check read only
    `content/features/`, so feats and species dropped out of them. They read
    all of `content/` now, and the layering test's Character-import check
    covers all of `content/` too (its `content/tool_proficiencies/` prefix had
    matched nothing since 6a). Each later step greps for folder paths built in
    code (`REPO_ROOT / "..."`, `rglob`) besides the tool's leftover list. The
    tool also dropped a package `__init__`'s `from . import level1` lines
    (taken for re-exports of its own names); fixed in Step 1's tool and its
    tests.
17. **Step 6d's Bard as built** (2026-12-20). The shared modules sit in
    `content/classes/` (`class_builder.py`, `class_proficiencies.py`,
    `spell_slots.py`, `spellcasting_table.py`,
    `third_caster_spellcasting.py`); the Bard is `classes/bard/bard.py` and
    `bard_features.py`, and each subclass one module with its features
    first, then its levels, under `subclasses/` or `subclasses_2014/`. The
    names keep their prefix (Revision 13): `bard_valor.py`, not `valor.py`.
    The creator's registry now walks everything under `content/classes/`: a
    class is the module whose args class extends `CustomStarterClassArgs`
    itself, a subclass the one whose args class extends a class's; a
    subclass's granted spells include its own `FeatureSpell`s. It found the
    same 13 classes, 136 subclasses and grants as before. The tool's merge
    dropped the decorator of the levels file's first class
    (`@attr.dataclass` on every `Bard<X>Level3`; the creator's round trip
    caught it); fixed in the tool, with a test, and put back by hand. Its
    leftover list no longer names a folder that keeps files (`content/`).
    The other classes go in one step after this: the pattern is checked,
    and a commit per class would leave the handout generator and
    new-content-check half on each layout for twelve commits; they move
    with the last class.
18. **Step 6d's other classes as built** (2026-12-20), one step and one
    commit (Revision 17). Each class is `content/classes/<class>/` like the
    Bard; the Druid's `wild_shape_forms.py` and the Ranger's
    `primal_companions.py` sit beside their class, the Fighter's maneuvers
    in `fighter/maneuvers.py`, the Warlock's invocations in
    `warlock/invocations/` (its `definitions.py` is `invocation_names.py`).
    The Psion has features only (`psion/psion_features.py`, and its three
    subclass modules hold only features). The 2014 Druid circles take the
    short names the rest use: `druid_dreams.py`, `druid_shepherd.py`,
    `druid_wildfire.py`. Four Artificer subclasses had a feature class
    named `Spells`, which clashed with `spell_classes as Spells` once
    features and levels shared a module; they are `AlchemistSpells`,
    `ArmorerSpells`, `ArtilleristSpells`, `BattleSmithSpells`. Three more
    (Life Domain, Draconic Sorcery, Celestial Patron) imported
    `combat_adjustments.Spells`, which the merge's `spell_classes as Spells`
    shadowed without a word from the tool; they import it as `SpellFilter`
    now, and the tool stops on a name two imports of a merge bind to
    different things. The empty
    `__init__.py` files of `subclass_features_2014/` went with it, and
    `content/features/` holds only the feature generator now (6f). The
    registry walks `content/feats/` and `content/classes/` only, and finds
    the same classes, subclasses and grants; the handout generator finds a
    class's or subclass's module by its path under `content/classes/`; the
    review-house-rules reprint check, new-content-check and the agents'
    instructions (`subclass-implementer` above all) name the new layout.
    new-content-check looks for feats in `content/feats/` only, not all of
    `content/` (Revision 16): the Champion's Survivor and the Long Death's
    Touch of Death share a feat's name. The tool learned two more things on
    the way: an import inside one function no longer counts as covering a
    module-level one (it had dropped `test_subclass_features_2024.py`'s
    imports), and a merge removes its other sources with `git rm -f`, since
    their text, uncommitted edits included, is in the merged module (git
    refused, which stopped the first run halfway; the tree was put back to
    HEAD and the step run again).
19. **Step 6e as built** (2026-12-20). `combat/monsters/` is
    `content/monsters/` and `monsters_raw.json` sits in it; `combat/data/`
    is gone (its `__init__.py` held only a docstring about that file). The
    moved `cr_*/monsters.py` files were rewritten by the tool, not
    regenerated: the generator still doesn't reproduce them (DI-156, as in
    Step 3a), so "regenerate and compare" waits for that fix. The
    generator reads the raw file beside the catalog (`MONSTERS_DIR`) and
    the scraper writes it there; both found it by a path relative to
    their own file, which the tool can't see. The layering test's monster
    layer follows the folder (`content.monsters`).
20. **Step 6f as built** (2026-12-20). The feature scaffolder is
    `tools/generate_features/` (its `.gitignore` line followed) and the
    spell class converter `tools/spell_class_converter.py`, run as
    `python -m tools.spell_class_converter`; `tools` and, until Step 8
    moves them, `combat.tools` are layered as apps (the monster tools import
    the converter). The text files no code imports went to `SourceTexts/`:
    `FeatTexts/` (general and origin feats), `SpeciesTexts/species.txt`,
    `SpellTexts/` (the two spell lists); new-content-check reads them there.
    `content/features/` is gone. Step 10's `tests/combat/monsters/` to
    `tests/content/monsters/` came forward to here: 6e's run had already
    rewritten mentions of `tests/combat/monsters/...` to the new folder,
    because the tool took `combat/monsters/` inside a longer path for the
    moved folder. It no longer does (a path preceded by `name/` is someone
    else's tail; `../content/` in a link still counts), with a test.
    The converter's one listed `getattr` probe left test_reflection_sites'
    PROBES: `tools/` is a hand-run tool, outside the folders it scans, like
    `combat/tools/`. test_species reads `species.txt` from `SourceTexts/`.
21. **Step 7 as built** (2026-12-20). `building/` holds
    `character_builder.py`, `starting_equipment.py` and `item_sheet.py`;
    the Creator is the top-level `character_creator/` with `build_spec.py`;
    `builds/` keeps only build files, the Creator writing to
    `builds/generated/`. Two paths the tool can't see were fixed by hand:
    the registry's `REPO_ROOT` (one parent fewer; CS-066 logs the parent
    count and its `sys.path` insert) and `ui.py`'s `GENERATED_DIR`.
    `pytest.ini` needed no change (`norecursedirs` names only
    `builds/test_characters`). Layers: `building` sits on content and
    imports only below it; `presentation` imports `building` (item sheets)
    and no longer `builds`; `builds` imports `building` and `presentation`;
    `character_creator` is a layer of its own over everything below the
    simulator. test_text_readers and test_reflection_sites scan `building/`
    and `character_creator/` too, so the moved code stays checked. Checked:
    a loaded build in the Creator's window, and a Generate into
    `builds/generated/` that validates and loads back the same.
22. **Step 8a as built** (2026-12-20). `combat/campaigns/` is the top-level
    `campaigns/`, the registry its `__init__.py`, `combat/CHEATSHEET.md`
    `campaigns/CHEATSHEET.md` (its links, stale since the naming plan, now
    point at each campaign's cheat sheet, A Christmas Guest added). Every
    folder in a campaign is snake_case now, not only the two logs folders:
    `combat_logs/`, `player_logs/`, `combat_logs/between_encounters/` and
    `maps/`. A player log names each fight's log by a path relative to
    itself (`../CombatLogs/x.json`), as do the restart copies of an
    encounter log, so those references were rewritten in the 12 logs that
    hold one, after a full copy of the logs went to
    `C:/Users/46768/Scripts/DungeonsAndDragonsBuilds_campaign_logs_backup_2026-12-20/`
    (the move tool keeps its own copy too). Checked by opening a copy of
    every logged fight in the real combat window before and after: all
    10 rebuild the same state, and the two player logs replay the same
    sessions but for the renamed folder in their references.
    `combat/` imports no campaign (the `combat` layer lost `campaigns`, and
    the registry's allowlist entry is gone); the map tool's
    `ROOT / "combat" / "campaigns"` was fixed by hand.
23. **Step 8b as built** (2026-12-20). `combat/lasting_effects/`,
    `combat/ui/`, and `combat/definitions.py` split by the tool's name moves
    into `turns.py` (`Phase`, `ActionCost`), `logged_actions.py` (`Action`)
    and `statuses.py` (`CombatStatus`, `tracked_condition_names`,
    `ConditionRule`), each given a docstring. The layering test places the
    three in `combat_names`; test_combat_ui_structure keeps them as the
    files allowed loose in `combat/`, and its `UI` folder (a path segment
    the tool can't see) is `combat/ui`. The real fights rebuild the same as
    after 8a.
24. **Step 8c as built** (2026-12-20). The monster scripts, their template
    and their reports are in `tools/monsters/` (two levels below the root,
    as before, so their `parents[2]` roots hold); `prepare_encounters.py`
    and `create_player_statistics_report.py`, which serve the campaigns, sit
    in `tools/` itself. The files moved one by one, so the tool rewrote no
    mention of the folder `combat/tools/`; those were done by hand:
    test_layering lost its `combat.tools` entry, test_reflection_sites and
    test_text_readers their `combat/tools/` skip (they never scan `tools/`),
    and test_combat_ui_structure's "tools aren't runtime code" check now
    watches the top-level `tools` package. HOWTO's stale row for the
    one-time `migrate_monster_*` scripts (long gone) was dropped. The
    allowed `monster_score.py` / `monster_cr_compare.py` commands in
    `.claude/settings.json` follow the move.
25. **Step 9 as built** (2026-12-20). `presentation/` is `sheets/` (with
    `item_sheet_settings.py` from `utils/`), and `scrapers/` is
    `tools/scrapers/`. By hand: the layering test's `presentation` layer is
    `sheets` and its `scrapers` entry is gone (`tools` covers it); the two
    scan tests list `sheets`; pyrightconfig excludes `tools/scrapers`; four
    scrapers find the repo root at `parents[2]`, one level deeper than
    before. Every script under `tools/` imports by absolute module path,
    so `python -m tools.<...>` runs each from the root. Checked: a
    character sheet, the item sheets and a monster sheet render.
26. **Step 10 as built** (2026-12-20).
    - The five test folders follow their code: `tests/rules/`,
      `tests/engine/`, `tests/sheets/`, `tests/character_creator/`,
      `tests/combat/lasting_effects/` (`tests/content/monsters/` came in 6f).
      test_test_layout gained a check that each test folder names a code
      folder, `tests/combat/<x>/` one in `combat/`. Exempt are `codebase/`,
      `tooling/` and `snapshots/`, and two fight topics, `picker/` and
      `triggers/` (the test-layout plan's choice). That list may only shrink.
    - test_layering names `LAYER_ORDER` from the bottom up and fails when
      `MAY_IMPORT` lets a layer import one above it. Its allowlists were
      already empty. It now also fails on a package `__init__.py` that
      imports a project module, `campaigns/__init__.py` excepted. Nine
      re-exporters are allowlisted: `combat/ui/`, the three item packages,
      `content/monsters/` and its tiers, the spell packages, and
      `engine/creatures/monster_abilities/`.
    - `ARCHITECTURE.md` is new, and CLAUDE.md, README.md and HOWTO.md link
      to it. Each top-level package now has an `__init__.py` holding only its
      docstring (what it holds, what it may import). They were namespace
      packages before; the Creator's registry finds the same classes,
      subclasses, grants and species.
    - The coding guidelines state the layout's rules. The "no module named
      after its folder" rule was not taken: the target layout itself names
      `content/classes/<class>/<class>.py`, and the naming plan keeps that
      prefix (Revision 13).
    - The agents' and skills' docs were searched once more for every old
      path. The Creator agent's `model.py` and two `CharacterContent`
      mentions were stale.
27. **After the code review** (2026-12-20). A review of the whole range
    found the product code sound and four things to fix:
    - `campaigns/` had dropped out of the regex and `getattr` scans when it
      left `combat/`. Both scans list it again; it was clean.
    - The `monsters`/`tools` skips and the campaign/monster name-clash
      exemptions under `combat/` were dead and would have hidden a new
      folder there; they are gone.
    - A player log that still names `../CombatLogs/` (one restored from the
      backup, say) lost its fights silently. `resolve_log` now reads the old
      folder names too, with a test.
    - The `__init__.py` check tested only project imports. It now fails on
      any statement after the docstring, as ARCHITECTURE.md says.
    - The move tool leaves a moved file's relative import pointing at its
      old package when the target stays put. No move in this plan was
      affected; it is DI-172.
