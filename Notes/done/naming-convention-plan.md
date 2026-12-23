# Plan: one naming convention for folders and modules

## How to use this document

This is a living plan. Tick **Status** in the same change as the step it
records. Write better solutions into **Revisions**, move answered **Open
questions** to **Decisions**, and log bugs found along the way with the
`discovered-issues` skill. Every step renames files other work imports, so
no other agent may be editing code while a step runs: a renamed module and an
agent's edit to its old path collide, and its imports stop resolving.

## Goal

The user (2026-12-19), on the folders of the new `tests/` tree: "Why are the
folder and subfolders in tests not Caps on first character?", then: make a
plan for "unifying" the convention in the repo and fixing all the files.

After this plan, one rule says how every folder and every module is named,
the guidelines state it, a test enforces it, and no file breaks it except the
few the rule lists as exceptions.

## Where the repo is now (2026-12-19)

Counted from `git ls-files`, outside `.claude/` and `tests/`:

| | Count | How they are named |
|---|---|---|
| Code folders | 112 PascalCase, 2 lowercase | PascalCase almost everywhere: `Core/`, `Model/Content/`, `CharacterContent/Features/`, `Combat/Fight/`. The two lowercase ones are `Combat/Fight/picker/` and `Combat/CombatUIQt/use_cast/`. |
| Monster tiers | 27 | `Combat/Monsters/CR_0/` ... `CR_30/` |
| Doc and data folders | 7 | kebab-case: `Notes/active/combat-effects-plan/`, `SourceTexts/RulesGlossary/D20-Tests/` and others |
| Python modules | 710 PascalCase, 188 snake_case | Split by area. PascalCase in `Core/`, `Model/`, `CharacterContent/`, `Presentation/`, `Builds/`, `Scrapers/`, `Utils/` and the `Run*.py` entry points. snake_case in all of `Combat/` (`Combat/Fight/attack_rolls.py`), except `Combat/Definitions.py`. |
| Build files | 151 | `Builds/Examples/` and `Builds/Characters/`: `Y2024_Bard_Valor_Clover.py`, named by the Character Creator (`Builds/CharacterCreator/Model.py` line 80) |
| Notes | all | kebab-case Markdown: `test-layout-plan.md` |
| `tests/` | all | `tests/` and `test_*.py`, lowercase (pytest's convention) |

The split is deliberate today. The `coding-guidelines` skill says "Module
names follow their folder: CamelCase in `Core/`, `Model/` and
`CharacterContent/`; snake_case in `Combat/`'s packages. A new top-level
folder's modules are snake_case (PEP 8). An old module is renamed only when
it moves anyway." This plan replaces that rule.

## The convention

Decided 2026-12-19 (Decision 1): **PEP 8, everywhere in the code.**

- **Folders (packages) are lowercase, words joined by `_`:** `core/`,
  `model/content/`, `character_content/features/class_features/`,
  `combat/combat_ui_qt/use_cast/`, `combat/monsters/cr_5/`.
- **Modules are lowercase, words joined by `_`:** `core/dice.py`,
  `model/character_sources.py`, `builds/character_builder.py`. An acronym is
  one lowercase word (`qt_messages.py`, `dnd2024_spell_scraper.py`,
  `wikidot_class_scraper.py`).
- **Classes are PascalCase and functions, methods and variables
  snake_case**, as they are now. Nothing inside a file is renamed.
- **Entry points too:** `RunCharacterCreator.py` becomes
  `run_character_creator.py` (Decision 2).
- **Build files too:** `Y2024_Bard_Valor_Clover.py` becomes
  `y2024_bard_valor_clover.py` (Decision 3). A build's name on its sheet
  comes from its class, not its file.
- **Not code, so not covered:** folders that are not Python packages
  (`Notes/`, `SourceTexts/`, `Guides/`, `Output/`), and Markdown, JSON and
  text files. `Notes/` is kebab-case already, and `SourceTexts/`' folders
  copy the source's headings (the `rules-glossary` skill writes them).
- **Names set by tools** are already PEP 8: `tests/`, `test_*.py`,
  `conftest.py`, `__init__.py`, `.claude/`, `.vscode/`.

### Why this one

The user (2026-12-19): "My only opinion is that you should follow best
practice." Three ways to unify were considered:

| | Folders | Modules | Renames | Against |
|---|---|---|---|---|
| **A, PEP 8 (decided)** | lowercase | snake_case | 114 folders, 710 modules | nothing; it costs the most once |
| B | PascalCase | snake_case | 2 folders, 710 modules | PEP 8's rule for packages |
| D | PascalCase | PascalCase | 2 folders, 188 modules | PEP 8, and the guidelines' rule for new code |

- **A is the standard.** PEP 8: "Modules should have short, all-lowercase
  names. Underscores can be used in the module name if it improves
  readability. Python packages should also have short, all-lowercase
  names." Linters (pylint's `invalid-name`, ruff's `N999`), the standard
  library and every library the repo uses follow it, so it is the one
  convention that needs no explanation and no list of exceptions.
- **It removes a real trap.** When a module and its class share a name, an
  import can't show which one it gets. `from Builds import CharacterBuilder`
  imports the *module*, and `from Builds.CharacterBuilder import
  CharacterBuilder` the class. 1299 import lines import a PascalCase module
  by name like that. `from builds.character_builder import CharacterBuilder`
  reads at a glance.
- **B and D were cheaper, not better.** B kept the PascalCase folders
  because 112 of 114 already are, and lowercasing them on Windows takes extra
  steps. D renamed the fewest files. Neither is what a Python reader expects,
  and the extra cost of A is paid once, by a script.

## What a rename touches besides `import` lines

Checked 2026-12-19:

- **Saved data doesn't name modules.** A combat log rebuilds a combatant
  from its kind and name (`FROM_KEY`, `DefinitionKind` in
  `Combat/Fight/combatant.py`), not from a module path.
  `tests/snapshots/build_stats.json` is keyed by class name. No tracked
  JSON holds a dotted module path. Logs, maps and snapshots should survive
  the renames unchanged. Step 3's suite checks that.
- **Code that reads a file name as data.** It breaks on a rename even when
  the imports are right, so Step 2 fixes it first:
  - `Builds/CharacterCreator/Registry.py`: subclass keys are module stems
    (`"ClericKnowledge"`, line 45), base classes are found with
    `glob("*Base.py")` and `path.stem[: -len("Base")]` (lines 338-341), and
    a subclass is matched to its class by `path.stem.startswith(k)`
    (line 404). About 20 module paths are built as strings in this file.
  - `Builds/CharacterCreator/Ui.py:1185`: `module_prefix` is the last part
    of a module name.
  - `Builds/CharacterCreator/Model.py:80` and `CodeGen.py`: the file name a
    new build gets, and the import lines written into it.
  - `CharacterContent/Spells/SpellClassConverter.py`: writes each spell
    class into `<module>.py` (lines 818, 920) and names 46 module paths in
    strings.
  - `RunCharacterCreator.py`, `RunItemSheets.py`, `Combat/Monsters/catalog.py`,
    `Combat/Tools/monster_stats.py`: `importlib.import_module` by name.
  - `Builds/CharacterBuilder.py:119`: `__module__.startswith("Builds.Examples")`.
  - About 105 module paths written as strings in all (`"CharacterContent.Features..."`).
- **Imports a regex can't rewrite safely.** In the 1299 `from <package>
  import <Module>` lines, the module's name is also used in the file's body
  (`Backgrounds.Acolyte()`), so those uses must change too. 114 files use
  relative imports (`from .Foo import Bar`). That calls for a tool that
  reads the code as Python, not as text (Step 1).
- **Paths in text:** CLAUDE.md, HOWTO.md, READMEs, skills, agents, `Notes/`,
  docstrings and comments name about 3000 code paths (`Model/Content/Foo.py`,
  `Core.Dice`).
- **Config:** `pytest.ini` (`norecursedirs = ... Builds/Tests`),
  `pyrightconfig.json`, `.vscode/` launch entries for the `Run*.py` scripts,
  and the shell scripts.
- **Generators:** `generate_monsters.py` writes `CR_*/monsters.py`, which
  is snake_case already. The Character Creator writes new build files
  (above).
- **Case-only renames:** 113 of the 710 module renames change only the case
  (`Dice.py` to `dice.py`, `Character.py` to `character.py`), and so do most
  folder renames (`Core/` to `core/`, `Combat/Arena/` to `combat/arena/`). Windows doesn't
  see those as changes unless the rename goes through a temporary name
  (`git mv Dice.py Dice.tmp.py && git mv Dice.tmp.py dice.py`). Stale
  `__pycache__` files can hide a missed import, so delete them before each
  run of the suite.

## Relation to test-layout-plan.md

[test-layout-plan.md](test-layout-plan.md) moved the tests into a tree that
mirrors the code. Its folders are lowercase already (`tests/combat/ui/`), so
they follow this convention and its move went in as planned (2026-12-19).

The test folders keep their names when the code's folders are renamed
(Decision 5). They are lowercase and still say which code they test, though
a few are shorter than the code's new names: `tests/content/` tests
`character_content/`, `tests/creator/` tests `builds/character_creator/`,
`tests/combat/ui/` tests `combat/combat_ui_qt/`.

## Relation to folder-structure-plan.md

[folder-structure-plan.md](folder-structure-plan.md) starts after this
plan is finished: it moves folders and modules into layers (`core/` to
`rules/`, `model/` to `engine/`, `character_content/` to `content/`, ...)
with this plan's rename tool, extended to merge modules and move names.
Keep the tool and its map format general enough for that. That plan also
renames five test folders whose code folders it renames (its Decision 9).

## Steps

### Step 0. Agree the convention

Done 2026-12-19: Decisions 1-6.

### Step 1. A rename tool

One script does every later step from a map of old to new module and folder
paths:

1. **Moves:** `git mv` each file or folder, through a temporary name when
   only the case changes (`git mv Core core.tmp && git mv core.tmp core`),
   so Windows sees the rename and `git log --follow` keeps the history.
2. **Python:** rewrites every `.py` with `libcst` (Decision 6), which reads
   the code as a syntax tree: `import` and `from ... import` lines, absolute
   and relative, and the body's uses of a module imported by name
   (`Backgrounds.Acolyte()` becomes `backgrounds.Acolyte()`). An alias is
   kept as written (`import Core.Dice as dice_module`).
3. **Text:** rewrites dotted module paths (`Core.Dice`) and slash paths
   (`Core/Dice.py`) in strings, comments, Markdown, config and shell
   scripts, and only for names in the map. It skips the same places as
   test-layout-plan.md Step 3: `.git/`, `.claude/worktrees/`,
   `.claude/commit-plans/` (frozen commits), `__pycache__/`, `Output/`.
   `Notes/discovered-issues.md` and `Notes/code-smells.md` are rewritten
   under their script's lock (`issues.py`'s `Lock` and `write_atomically`).
4. **Report:** lists every old name still found afterwards, and every
   `getattr`, `importlib` or `glob` call naming a module by text, for a
   person to check.

The map is generated (PascalCase to snake_case, for folders and modules),
then reviewed by hand for acronyms. A plain conversion gives
`dn_d2024_spell_scraper` where it should be `dnd2024_spell_scraper`,
`wiki_dot_...` where it should be `wikidot_...`, and `combat_u_i_qt` where
it should be `combat_ui_qt`. The reviewed map is checked in beside the tool
(Decision 4), so every step reads the same one. The tool runs with
`--dry-run` first and prints what it would change.

**Check:** run it on a throwaway copy of the repo with the `core/` map, then
the suite there.

**Done 2026-12-19.** `.claude/skills/coding-guidelines/rename_modules.py`
and its reviewed map `rename_map.json` (833 renames pending):

```bash
python .claude/skills/coding-guidelines/rename_modules.py check          # the map against the tree
python .claude/skills/coding-guidelines/rename_modules.py apply --tree Core --dry-run --diff > diff.txt
python .claude/skills/coding-guidelines/rename_modules.py apply --shallow CharacterContent --tree CharacterContent/Spells
python .claude/skills/coding-guidelines/rename_modules.py report         # old names left, for every rename done
```

- **The map** holds `pending` (current path to new name; `apply` rekeys it as
  folders move) and `done` (old path to new path, which `report` reads).
  `--tree P` selects P and everything below, `--shallow P` P and the modules
  directly in it, so each row of Step 3's table is one command. `make-map
  --update` adds modules created since and keeps the reviewed names. A value
  is a new name in the same folder; folder-structure-plan.md can let a value
  with a `/` mean a new path from the root, which the tool's path-prefix
  `new_path` already handles, without changing the format.
- **Reviewed by hand** (Decision 7): `dnd2024_`/`dnd5e_spell_scraper`,
  `wikidot_*`, `Builds/Tests` to `test_characters`, "subclass" as one word
  (`subclasses_2014`, `subclass_features`, `subclass_features_2014`), a year
  after a word as its own word (`fetch_subclass_roster_2014`).
- **What it refuses:** a module rename whose new name the file already uses
  (`from CharacterContent.Items import Armor` beside an `armor=` parameter),
  a dirty file it would touch (unless `--allow-dirty`), a map entry that
  collides with a sibling (case-insensitively) or would shadow an installed
  or standard module at the top level.
- **What it gets right that a regex wouldn't** (each found in a dry run):
  a name a package's `__init__.py` binds itself is not its submodule
  (`from ...SpellFactory import DataSpell` is the class); a link pinned to an
  old commit (`blob/<hash>/.../Core/BaseFeatures.py`) and a regex
  (`r"^Core\s+"`) are not paths; `self.Core.Dice` is not a repo path;
  shadowing by a parameter is followed by scope.
- **Speed:** about 1.5 minutes a run (libcst in 12 processes).

The check: `apply --tree Core` on a clone moved 6 modules and the folder
(as git renames) and changed 905 files. Its report listed 5 strings naming
the old folder, 1 stale docstring path and 6 old file names in finished
plans. The suite there: 25 failed, against 4 in an untouched clone of the
same commit (DI-169's three ratchets and the agent index, failing at HEAD).
All 21 new failures are on the report's list: 17 creator round-trips from
`Registry.py`'s `("Core", "Definitions")` (Step 2), and `test_layering.py`
and `test_text_readers.py`, which name the folder as the string `"Core"`
(fixed by hand in the Core commit).

A dry run of all 833 renames at once found 38 name conflicts in 26 files,
which Step 3 resolves area by area (see there).

### Step 2. No code reads a file name as data

So the renames that follow are only renames:

- `Registry.py` finds base classes and subclasses by their classes, not by
  their module stems: the key is the class's name, or a field the class
  declares. Same keys as before, so the creator's saved state still loads.
- `Ui.py`'s `module_prefix`, `SpellClassConverter.py`'s output file names
  and `CharacterBuilder.py`'s `Builds.Examples` check are read from the
  package or class, not from the case of a module name.
- `CodeGen.py` and `Model.py` name a new build file in snake_case. Existing
  build files are renamed in Step 3.

Behavior is kept. This is design, not renaming, so it is a commit of its
own (the guidelines' "moves apart from design"). **Check:** the creator
tests (`tests/creator/`), the build snapshots, and a look at the creator
window with the `run-apps` skill.

**Done 2026-12-20.** Every module name the code writes or reads now comes
from a module or class object (`__name__`, `__module__`, a package's
`__path__`), not from a string or a file-name pattern:

- `Registry.py` imports the packages it walks and names modules from them.
  A class's key is its `<Name>CustomStarterClassArgs` minus the suffix. A
  subclass belongs to the class whose args class its own args class extends
  (`issubclass`), not the one whose name its file starts with. Its key is
  its args class's name, which changed 16 keys whose file and class
  disagreed (`BarbarianBerserker`, `AbjurerWizard`, `DruidDreams`, ...). No
  saved state or test uses these keys: the loader finds a subclass by its
  args class. `name_to_import()` is built from the imported modules
  (1541 names, unchanged). `feat_module()` had no callers and is gone.
- `Model.py` has `module_name`, `import_of` and `name_in_build` helpers.
  `CodeGen.py` writes every import line from them. The default origin feat
  (`OriginFeats.Tough()`) comes from the class, for `Ui.py` as well. A new
  build's file name is snake_case (`kira_nightstep.py`). `Ui.py`'s
  `module_prefix` read the real module name already.
- `SpellClassConverter.py`: the folder is built from the one package name.
  A level's module is the one its classes are in, and it raises if a level
  has none or more than one. One `module_path()` replaces two copies, and
  the package `__init__` sorts naturally (`Level2` before `Level10`).
- `Combat/Monsters/catalog.py` owns the tier folders: `cr_to_tier` (moved
  from `generate_monsters.py`), `tier_folder_name(tier)` (`CR_5`), and
  `tier_module_name()`. `cr_folders()` lists the tiers in `CR_TO_XP`.
  `monster_stats.py`, `generate_monsters.py` and the balance-monster
  skill's `check_monster.py` use them. Step 3 changes only the spelling in
  `tier_folder_name`.
- `CharacterBuilder.py`'s example check, `RunCharacterCreator.py` and
  `RunItemSheets.py` name modules from the package's `__name__`.

Checks:
- The registry's dump is unchanged except the 16 keys.
- 2627 passed, 19 xfailed in `tests/creator`, `tests/builds` (snapshots),
  `tests/content/spells/test_classes.py`, `tests/combat/monsters`,
  `tests/presentation/test_monster_sheet.py` and
  `tests/tooling/test_skill_scripts.py`.
- `check_monster.py --all-homebrew` gives 24/48, the same as at HEAD.
- pyright is clean on every changed file.
- The creator loads a build in the `run-apps` screenshot.
- Step 1's check, repeated with these changes: after `apply --tree Core` in
  a clone, every creator round-trip passes. Only the three size guards that
  fail at HEAD and the four `"Core"` strings in `tests/codebase/` (Step 3,
  by hand) are left.

### Step 3. One area at a time: its folders and modules

One commit per area, renaming the area's folders and modules together, so
each import line changes once. Each commit holds only that area's renames
and the references the tool rewrote. Before each commit: `./typecheck.sh`,
the full suite (after deleting `__pycache__/` folders), and the tool's
report with nothing left. Smallest first, so problems with the tool show up
early:

| Area | Folders | Modules | Notes |
|---|---|---|---|
| `Core/` to `core/` | 1 | 6 | all case-only but `spellcasting_rules.py` |
| `Utils/` to `utils/` | 1 | 5 | |
| `Presentation/` to `presentation/` | 1 | 11 | |
| `Scrapers/` to `scrapers/` | 1 | 11 | acronyms |
| `Model/` to `model/` | 5 | 71 | `content/`, `ledger/`, `creatures/`, `records/` |
| `Combat/` to `combat/` | about 40 | 1 | `Definitions.py`, the one PascalCase module; `Arena/`, `CombatUIQt/` (`combat_ui_qt/`), the 27 `CR_<n>/` (`cr_<n>/`); `generate_monsters.py` writes into those |
| `CharacterContent/` to `character_content/`, with `Spells/` | 3 | 14 | `SpellClassConverter.py` writes these (Step 2) |
| `CharacterContent/Items/`, `Invocations/`, `Summons/`, `ToolProficiencies/` | 4 | 33 | |
| `CharacterContent/Species/` | 1 | 36 | |
| `CharacterContent/Features/` | about 15 | 199 | |
| `CharacterContent/Classes/` | about 5 | 151 | the creator's registry walks these (Step 2) |
| `Builds/` to `builds/`, its own modules | 4 | 14 | `CharacterBuilder.py`, `StartingEquipment.py`, `CharacterCreator/`, `ItemSheets/`; `Tests/` becomes `test_characters/` (test-layout-plan.md Decision 7) |
| `builds/characters/`, `builds/examples/` | 2 | 151 | `y2024_bard_valor_clover.py`; build names are class names, so sheets and snapshots don't change |
| `Run*.py` | | 6 | `run_character_creator.py`; HOWTO.md, CLAUDE.md, `.vscode/`, the shell scripts |

The folder counts are estimates; the tool's map gives the real ones.

Each area's run, learned from Step 1's check:

1. `apply ... --dry-run --diff` and read the diff, above all lines in docs
   that describe a rename (folder-structure-plan.md's "`Core/Dice.py` to
   `core/dice.py`" becomes nonsense); fix those by hand after the run.
2. **Conflicts first.** The tool stops while a file already uses a module's
   new name. In the all-areas dry run: `Armor`, `Items`, `Weapons`
   (`CharacterContent/Items/`) in `Builds/CharacterBuilder.py`,
   `StartingEquipment.py`, `ItemSheets/`, `ClassBuilder.py`,
   `CharacterSheetWriters.py` and three tests; `EpicBoon` in the 13
   `*Base.py`; `Html` beside the standard `html` in
   `CharacterSheetWriters.py`, `MonsterSheetWriter.py` and
   `GenerateClassHandouts.py`; `ClassBuilder` in `tests/builds/test_all_builds.py`.
   Resolve each by importing the class itself or giving the module an alias
   (`import ... as armor_types`), in the same commit.
3. `apply --skip-dirty`, then fix by hand what its report lists: strings
   naming the old folder (`tests/codebase/test_layering.py`,
   `test_reflection_sites.py`, `test_text_readers.py` list top-level folders
   by name), and old file names in docs' folder trees. `--skip-dirty` leaves
   another session's uncommitted work alone and lists it; its author updates
   it. Commit each area before the next one: the next run would skip every
   file this one changed.
4. `python .claude/skills/agent-index/build_index.py`: the tool rewrites
   paths in agents' and skills' descriptions, and the index copies them.
5. `./typecheck.sh` (228 errors before the renames, all older than them;
   the count must not grow), the full suite after deleting `__pycache__/`.
   Compare every failure with HEAD's by name: the three
   `test_combat_ui_structure.py` size guards fail at HEAD (DI-169).
6. Commit the area.

Done so far:

- **`core/`** (2026-12-20): 6 modules and the folder moved, 903 files
  rewritten, no conflicts. By hand: the four `"Core"` strings in
  `tests/codebase/`, the file names in engine-simplification-plan.md's
  folder tree, and a stale `Core.Improvements` in `Model/Content/Feature.py`
  (it is `Model.Content.Improvements`). Left alone: the uncommitted
  `Notes/done/folder-structure-plan.md`, which still says `Core/`. typecheck:
  228, as before. Suite: 15523 passed. The 4 failures were the three size
  guards and `test_every_regex_is_listed`, which Step 2 broke and this
  commit fixes: Step 2 added two regexes the test doesn't list.
  `default_file_name` is now listed as "input", and `cr_to_tier` reads the
  CR against `CR_TO_XP` with no regex.
- **`utils/`** (2026-12-20): 5 modules and the folder moved, 24 files
  rewritten, no conflicts. By hand: the three `"Utils"` strings in
  `tests/codebase/`, the module list for `utils/` in
  `character-engine-dev.md` (it also named `CharaterSheetWriters.py`, which
  lives in `Presentation/` now), and one `TableUtils.py` in
  engine-simplification-plan.md. Left as written: `Utils.Html` and
  `Utils.CreatureStatBlocks` in engine-simplification-plan.md, history of
  modules that moved out long ago. typecheck: 228. Suite: 15524 passed,
  and only the three size guards failed.
- **`presentation/`** (2026-12-20): 11 modules and the folder moved, 71
  files rewritten. The run is in two commits. First, b0cc7ea4 freed the
  name `html`: the sheet writers import `escape` from the standard
  module, and the class handout generator renamed its local `html`
  variables. Then the rename itself. By hand: the three `"Presentation"`
  strings in `tests/codebase/`, the `presentation/` row in
  `character-engine-dev.md`, and a comment naming `Html.py`. Left as
  written: bare old file names with line numbers in finished plans and
  in the history of fixed code smells, and the uncommitted
  `Notes/active/sheet-testing-plan.md` and `folder-structure-plan.md`. Before
  this area, dee739e5 fixed DI-117: the commit tool now plans case-only
  renames. typecheck: 228. Suite: 15525 passed, and only the three size
  guards failed. A rendered sheet looks right.
- Found for the `character_content/` area: `Scrapers/GenerateClassHandouts.py`
  builds `f"CharacterContent.Features.ClassFeatures.{info.name}..."` as a
  string, which Step 2 missed. Make it read the package's `__name__`
  before that rename. Done in 7c249923: it finds each feature module in the
  package's folder, so the later folder renames don't touch it.
- **`scrapers/`** (2026-12-20): 11 modules, `subclasses2014.txt` and the
  folder moved, 26 files rewritten, no conflicts. By hand:
  `pyrightconfig.json`'s exclude (a bare folder name, which the tool
  doesn't read as a path), `"Scrapers"` in `test_layering.py`, and the old
  module names (`DnD2024SpellScraper.py`, `AideddSpellScraper._candidate_names()`)
  in the content-scraper agent, its memory and two docstrings. Every scraper
  imports. typecheck: 228. Suite: 15525 passed, and only the three size
  guards failed.
- **`model/`** (2026-12-20): 72 modules and 5 folders moved, 987 files
  rewritten, no conflicts. The report listed 232 old file names. The ones
  in live text were fixed with a script that maps a unique old name to its
  new one: comments, docstrings, agents, skills, an agent memory and the
  spell modules' generated headers, which named a `ClassSpell.py` that
  moved long ago. `Improvements.py` and `Tools.py` were left alone, since
  other files still have those names. The ones in `Notes/` plans are
  history and stay. A first pass also changed `*Base.py` (the class files
  in `CharacterContent/`) to `*base.py`, which was undone. Match only after
  a space, backtick, quote or bracket. By hand: the `"Model"` strings in
  three `tests/codebase/` tests and two `tests/model/` tests, and the ledger
  folder and part names in `test_layering.py`. Also two stale dotted
  references (`Model.WornArmor`, `Model.ArmorClass.ArmorClassFormula`).
  **The report doesn't list strings equal to an old module stem.** The
  suite caught two: `test_layering.py`'s `"Skills"`/`"Bonuses"`, and the
  monster-stat-blocks skill's `MODULE_ORDER`, which now names the modules
  from their objects. typecheck: 228. Suite: 15523 passed. Only the three
  size guards and those two failed, and both pass now.
- **`combat/`** (2026-12-20): 42 folders (with the 27 `cr_<n>` tiers, the
  three campaigns and `combat_ui_qt/`) and `definitions.py` moved, 237
  files in all, and 431 files rewritten, no conflicts. Campaign names are
  their own snake_case ids, and no log or map holds a campaign folder, so
  saved data is unchanged. **The tool rewrote another folder named
  `Combat/`:** `SourceTexts/RulesGlossary/Combat/`, through the relative
  links in its `index.md` (`Combat/Actions/Attack.md`), the glossary
  scraper's `categories.json` and the rules-glossary skill. Those were
  restored from HEAD by hand. Only the remaining areas' folder names
  matter now, and no other folder is named `CharacterContent` or `Builds`.
  By hand: `tier_folder_name` (`cr_5`) and every `CR_<n>`, `CR_<tier>` or
  `CR_*` outside `Notes/`. Also the `"Data"` path in the monster generator
  and scraper, the folder strings in the map-painter skill and four tests,
  `KEPT_IN_COMBAT`'s `"Definitions.py"`, and the review script's
  generated-monster regex (`cr_[^/]+`). The generator still writes the
  package `__init__.py` byte for byte. The combat simulator opens a
  campaign's encounter. typecheck: 228. Suite: only the three size guards
  fail, after two fixes found by the first run.
- **`character_content/` and `spells/`** (2026-12-20): the top folder
  alone (`--shallow`; its other subfolders keep their names until their
  own areas) and the `Spells/` tree: 18 renames, 453 files moved, 628
  rewritten, no conflicts. The spell converter takes each level's module
  name from its classes (Step 2), so it needed no change. By hand: the
  `"CharacterContent"` strings in the three `tests/codebase/` tests and
  four other tests and the usage-tags script, old file names in docs
  (`Lists.py`, `Cantrips.py`, `SpellClassConverter.py`,
  `SpellClasses/__init__.py`), and the stand-in level modules in
  `test_classes.py`. The report's 70-odd `"Spells"` strings are table
  headers in feature and spell text, not the folder. typecheck: 228.
  Suite: only the three size guards failed.
- **The rest, in one batch** (2026-12-20): `items/`, `invocations/`,
  `summons/`, `tool_proficiencies/`, then `species/`, `features/`,
  `classes/`, and last `builds/` with the `run_*.py` scripts. 659 renames.
  To save time (the user asked), the areas ran back to back with
  `--allow-dirty`, and Black and the suite ran once at the end, so it is one
  commit. The other session's two uncommitted plans were copied aside
  before each run and put back after it. Conflicts, resolved before each
  run by aliasing the module import: `Armor`/`Items`/`Weapons` as
  `armor_types`/`item_types`/`weapon_types` (10 files), `EpicBoon` as
  `epic_boons` (the 13 class bases), `ClassBuilder` as `builder_types`
  (`test_all_builds.py`). By hand: the folder strings in the
  `tests/codebase/` tests and in four other tests, the Character Creator's
  `GENERATED_DIR` and build folder, the new-content-check script (species
  and class files by snake name, subclass files matched by their
  `<class>_<rest>` words: all 87 match as before), the review script's
  2014/2024 twin path, and the file-name patterns in subclass-implementer
  and new-content-check (`<class>_<subclass>_features.py`,
  `y2024_<class>_<subclass>_<name>.py`). `_TEMPLATE.py` is now
  `_template.py`. `run_character_creator.py` imports `builds.examples` as
  `examples_package`: the package name `builds` read like its classes'
  `builds()` methods to pyright. Old file names in live docs were mapped by
  a script to their new names where the old name was unique. typecheck: 228.
  **The first suite run found one more name Step 2 missed:** the creator's
  code generator wrote `ClassBuilder.BaseClassLevelFeatures(` as text, so
  every generated build failed with a NameError (228 round-trip tests). It
  now writes `name_in_build(class_builder.BaseClassLevelFeatures)`. The
  Character Creator loads a build (checked with a screenshot). The second
  run found `test_subclass_features_2024_arcana_unleashed.py` naming seven
  example modules as strings, now their new names. Suite: 15528 passed,
  and only the three size guards failed.

Two traps in the `builds/` rows. A test character whose module becomes
`test_<something>.py` would be collected by pytest as a test, so
`pytest.ini`'s `norecursedirs` must name `builds/test_characters` in the
same commit. And `Builds/CharacterCreator/Model.py` becomes
`builds/character_creator/model.py`, beside the top-level `model/`, which
is fine for absolute imports but worth a look in the report.

### Step 4. Keep it that way

- The `coding-guidelines` skill's module-name rule says the convention
  above, replacing "module names follow their folder".
- A test in `tests/codebase/` fails on a module or package folder whose name
  isn't lowercase with underscores, outside the names set by tools.
- The agents that create files (`subclass-implementer`,
  `character-engine-dev`, `monster-designer`, `content-scraper`,
  `test-bughunter`) and their skills name new files by the rule. The tool
  rewrites their examples in Step 3, but check them by hand.

**Done 2026-12-20.**

- The guidelines' rule (Repo conventions) is the convention above: PEP 8
  for every module and package folder, an acronym one word, classes
  PascalCase, folders without Python not covered.
- `tests/codebase/test_module_names.py` checks every `.py` file's name and
  every folder above one, outside `.claude/`, `.git/`, `Output/`, virtual
  environments and `__pycache__/`. In `.claude/` it checks only the skills'
  scripts: Claude Code names the skill and agent folders (kebab-case). Its
  message points to `rename_modules.py make-map --update` and `apply`. It
  passes on the tree: no file broke the rule after Step 3. A stray
  `combat/BadPkg/SomeModule.py` failed both checks.
- Agents and skills, checked by hand: placeholders that still read as
  PascalCase (`subclasses_2024/<Class>*.py`, `<Class><Name>.py`,
  `spell_classes/<Level>.py`) now give the snake_case shape
  (`<class>_*.py`, `<class>_<subclass>.py`, `<level>.py`). The
  character-creator-gui agent still ran `builds/CharacterCreatorUI.py` and
  loaded `OptimizedBarbarianBerserker.py`, both long gone: it now runs
  `run_character_creator_ui.py` on a build that exists and imports
  `code_gen`. content-scraper named `SpellClassConverter.class_name()` and
  `Lists.CLERIC`. The guidelines' `Run*.py` is `run_*.py`. Old names in
  sentences that tell history (`MonsterAbilities.py` became a package, the
  deleted `SpellGenerator.py`) stay.

## Order and verification

Steps 1-4 in order, each step while no agent is editing code. Each commit is
self-contained: it builds, typechecks and passes the suite on its own, so
any one of them can be reverted. After the last step, run every app once
(`run-apps` skill), the Character Creator for a build and a reopened fight
in the combat UI, since those read files by name at runtime, where a missed
rename shows first.

## Status

- [x] Step 0. Agree the convention (2026-12-19)
- [x] Step 1. A rename tool (2026-12-19)
- [x] Step 2. No code reads a file name as data (2026-12-20)
- [x] Step 3. One area at a time: its folders and modules (all areas done 2026-12-20)
- [x] Step 4. Keep it that way (2026-12-20)

## Decisions

All 2026-12-19. The user: "My only opinion is that you should follow best
practice. Do as you see fit with that information."

1. **PEP 8 everywhere in the code** (option A): lowercase folders and
   modules, words joined by `_`. See "Why this one".
2. **The `Run*.py` entry points are renamed too**, last
   (`run_character_creator.py`), so the rule has no exception people see
   every day. Every command in HOWTO.md and CLAUDE.md changes with them.
3. **Build files are snake_case** like every module
   (`y2024_bard_valor_clover.py`). The build's name comes from its class.
4. **The rename tool lives in
   `.claude/skills/coding-guidelines/rename_modules.py`**, with its reviewed
   map beside it. It is useful again whenever a module moves, and
   `tests/tooling/test_skill_scripts.py` keeps it running.
5. **The test folders keep their names** (`tests/content/`,
   `tests/creator/`, `tests/combat/ui/`). They are PEP 8 already and say
   which code they test; renaming them to the code's longer new names would
   move 200 files again for no reader's gain.
6. **`libcst` is a development dependency** (a new `requirements-dev.txt`).
   A text-only rewrite can't safely rename a module's uses in a file's body
   after the 1299 lines that import a module by name. `rope`, the other
   standard tool, renames one module at a time over the whole project, which
   is slow for 710 renames.
7. **Names the plain conversion gets wrong** (2026-12-19, reviewing the
   map): an acronym is one word (`dnd2024`, `wikidot`, `ui`); "subclass" is
   one word, as in D&D (`subclasses_2014`, `subclass_features`); a year after
   a word is a word of its own (`subclasses_2014`,
   `fetch_subclass_roster_2014`), but a year glued to a one-word tag stays
   (`y2024_bard_valor_clover`, `dnd2024_spell_scraper`); `Builds/Tests`
   becomes `test_characters` (test-layout-plan.md Decision 7).

## Open questions

(none)

## Revisions

1. **From B to A** (2026-12-19). The first draft suggested PascalCase
   folders with snake_case modules (B), to spare renaming the folders. Asked
   to follow best practice, the plan now follows PEP 8 for folders too.
   Steps 3 and 4 of the first draft (the two lowercase folders, then the
   modules) became one Step 3 that renames each area's folders and modules
   in the same commit.
2. **Step 1's report, narrowed** (2026-12-19). "Every old name still found"
   listed labels such as `"Dice"` and `"Weapons"` and file names other
   folders still use (`Combat/Definitions.py`). It now lists old paths,
   file names no file has any more, strings equal to an old *folder* name,
   and loaders (`import_module`, `glob`, `.stem`, `__module__`) naming an
   old name. That caught every one of the check's new failures.
3. **Step 3 gets a per-area checklist** (2026-12-19), from the check: the
   conflicts to resolve first, the report's strings, and rebuilding the
   agent index.
4. **Subclass keys follow the args class** (2026-12-20). Step 2 first said
   "same keys as before". Keys taken from the class rather than the file
   differ for 16 subclasses whose file name and class name disagree. Nothing
   stores the keys, so following the class won over keeping a second name.
5. **`--skip-dirty`** (2026-12-20, the `core/` run). The tool would have
   rewritten another session's uncommitted folder-structure-plan.md. It now
   leaves uncommitted files alone when asked and lists them. A file that
   would move still stops the run.
