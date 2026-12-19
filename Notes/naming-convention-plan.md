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
| Doc and data folders | 7 | kebab-case: `Notes/combat-effects-plan/`, `SourceTexts/RulesGlossary/D20-Tests/` and others |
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

**Suggested** (Open question 1):

- **Folders are PascalCase**, as 112 of the 114 code folders already are.
  An acronym keeps its capitals (`CombatUIQt`). The monster tiers stay
  `CR_<n>`, since the number needs a separator.
- **Modules are snake_case** (PEP 8), as all of `Combat/` already is:
  `Core/dice.py`, `Model/character_sources.py`,
  `CharacterContent/Features/ClassFeatures/cleric.py`. An acronym is one
  lowercase word (`qt_messages.py`, `dnd2024_spell_scraper.py`).
- **Classes are PascalCase and functions snake_case**, as they are now.
- **Not code, so not covered:** Markdown, JSON and text files, `Notes/` and
  its folders (kebab-case), and `SourceTexts/` (its folders copy the source's
  headings, and the `rules-glossary` skill writes them).
- **Names set by tools:** `tests/`, `test_*.py`, `conftest.py`,
  `__init__.py`, `.claude/`, `.vscode/`. Below `tests/`, the folders mirror
  the code and are PascalCase like it (`tests/Combat/Arena/`).

### Why this one

Three ways to unify were considered:

| | Folders | Modules | Renames | Against |
|---|---|---|---|---|
| **B (suggested)** | PascalCase | snake_case | 2 folders, 710 modules | PEP 8 for package names |
| A, all PEP 8 | lowercase | snake_case | 114 folders, 710 modules | nothing, but costs the most |
| D, all PascalCase | PascalCase | PascalCase | 2 folders, 188 modules | PEP 8, and the guidelines' rule for new code |

- **B over D.** D renames the fewest files, but it keeps a real trap.
  When a module and its class share a name, an import can't show which one
  it gets. `from Builds import CharacterBuilder` imports the *module*, and
  `from Builds.CharacterBuilder import CharacterBuilder` the class. 1299
  import lines import a PascalCase module by name like that. With snake_case
  modules, `from Core.dice import Dice` reads at a glance. All of `Combat/`,
  the newest code, is snake_case already, as is every library the repo uses.
- **B over A.** A is the full standard, but it renames every folder. Most
  of those renames change only the case (`Core` to `core`), which needs two
  steps on Windows and breaks open editors and other checkouts. Every one of
  the 8524 import lines and about 3000 paths in the docs would change. PEP 8
  only *recommends* lowercase package names, and the repo's PascalCase
  folders are what people and agents already type (`Combat/Fight/`,
  `CharacterContent/Features/`).

## What a rename touches besides `import` lines

Checked 2026-12-19:

- **Saved data doesn't name modules.** A combat log rebuilds a combatant
  from its kind and name (`FROM_KEY`, `DefinitionKind` in
  `Combat/Fight/combatant.py`), not from a module path.
  `tests/snapshots/build_stats.json` is keyed by class name. No tracked
  JSON holds a dotted module path. Logs, maps and snapshots should survive
  the renames unchanged. Step 4's suite checks that.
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
  (`Dice.py` to `dice.py`, `Character.py` to `character.py`). Windows doesn't
  see those as changes unless the rename goes through a temporary name
  (`git mv Dice.py Dice.tmp.py && git mv Dice.tmp.py dice.py`). Stale
  `__pycache__` files can hide a missed import, so delete them before each
  run of the suite.

## Relation to test-layout-plan.md

[test-layout-plan.md](test-layout-plan.md) moves the tests into a tree that
mirrors the code. Its Step 2 is done in the working tree but not committed
(2026-12-19): 201 files `git mv`ed into lowercase folders (`tests/combat/ui/`),
verified with 15550 tests collected and the full suite passing, apart from
the three DI-169 failures that already fail at HEAD.

Under this convention its folders become PascalCase and mirror the code's
own names. Redo its Step 2 with these names before it is committed: update
its tables and move the 201 files once more from the uncommitted paths. That
plan finishes first, since it is small and independent of the module
renames.

| test-layout folder | Becomes | Mirrors |
|---|---|---|
| `core/` | `Core/` | `Core/` |
| `model/` | `Model/` | `Model/` |
| `content/features/` | `CharacterContent/Features/` | same |
| `content/spells/` | `CharacterContent/Spells/` | same |
| `content/items/` | `CharacterContent/Items/` | same |
| `content/species/` | `CharacterContent/Species/` | same |
| `builds/` | `Builds/` | `Builds/` |
| `creator/` | `Builds/CharacterCreator/` | same |
| `presentation/` | `Presentation/` | same |
| `combat/arena/` | `Combat/Arena/` | same |
| `combat/effects/` | `Combat/Effects/` | same |
| `combat/triggers/` | `Combat/Effects/Triggers/` | `Combat/Effects/triggers.py`, a module, not a folder (Open question 5) |
| `combat/fight/` | `Combat/Fight/` | same |
| `combat/picker/` | `Combat/Fight/Picker/` | `Combat/Fight/picker/`, `Picker/` after Step 3 |
| `combat/monsters/` | `Combat/Monsters/` | same |
| `combat/encounters/` | `Combat/Encounters/` | same |
| `combat/ui/` | `Combat/CombatUIQt/` | same |
| `combat/ui/arena/` | `Combat/CombatUIQt/Arena/` | no folder: the battle map is spread over `CombatUIQt` modules (Open question 5) |
| `codebase/` | `Codebase/` | the whole code |
| `tooling/` | `Tooling/` | `.claude/`, scripts |

A test file keeps its `test_*.py` name. `tests/Builds/` beside the
top-level `Builds/` doesn't clash, since `tests/` is a package
(`tests.Builds`).

## Steps

### Step 0. Agree the convention

Answer Open questions 1-6, then finish test-layout-plan.md with the
PascalCase test folders above. Nothing else is renamed until then.

### Step 1. A rename tool

One script does every later step from a map of old to new module or folder
paths:

1. **Moves:** `git mv` each file or folder, through a temporary name when
   only the case changes, so `git log --follow` keeps the history.
2. **Python:** rewrites every `.py` with `libcst` (Open question 6), which
   reads the code as a syntax tree: `import` and `from ... import` lines,
   absolute and relative, and the body's uses of a module imported by name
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

The map for modules is generated (PascalCase to snake_case), then reviewed
by hand for acronyms. A plain conversion gives `dn_d2024_spell_scraper`
where it should be `dnd2024_spell_scraper`, and `wiki_dot_...` where it
should be `wikidot_...`. The reviewed map is checked in beside the tool, so
every step reads the same one. The tool runs with `--dry-run` first and
prints what it would change.

**Check:** run it on a throwaway copy with the Step 3 map, then the suite.

### Step 2. No code reads a file name as data

So the renames that follow are only renames:

- `Registry.py` finds base classes and subclasses by their classes, not by
  their module stems: the key is the class's name, or a field the class
  declares. Same keys as before, so the creator's saved state still loads.
- `Ui.py`'s `module_prefix`, `SpellClassConverter.py`'s output file names
  and `CharacterBuilder.py`'s `Builds.Examples` check are read from the
  package or class, not from the case of a module name.
- `CodeGen.py` and `Model.py` name a new build file in snake_case. Existing
  build files are renamed in Step 4.

Behavior is kept. This is design, not renaming, so it is a commit of its
own (the guidelines' "moves apart from design"). **Check:** the creator
tests (`test_creator_*`, `test_window_roundtrip`), the build snapshots, and
a look at the creator window with the `run-apps` skill.

### Step 3. The two lowercase folders

`Combat/Fight/picker/` becomes `Combat/Fight/Picker/`, and
`Combat/CombatUIQt/use_cast/` becomes `Combat/CombatUIQt/UseCast/`. That is
2 folders, 17 modules, named in about 75 Python files: a small first run
of the tool. One commit.

### Step 4. Modules, one area at a time

One commit per area. Each commit holds only that area's renames and the
references the tool rewrote. Before each commit: `./typecheck.sh`, the full
suite, and the tool's report with nothing left. Smallest first, so problems
with the tool show up early:

| Area | Modules | Notes |
|---|---|---|
| `Core/` | 6 | all case-only except `spellcasting_rules.py` |
| `Utils/` | 5 | |
| `Combat/Definitions.py` | 1 | the one PascalCase module in `Combat/` |
| `Presentation/` | 11 | |
| `Scrapers/` | 11 | acronyms |
| `Model/` | 71 | `Model/`, `Content/`, `Ledger/`, `Creatures/`, `Records/` |
| `CharacterContent/Spells/` | 14 | `SpellClassConverter.py` writes these (Step 2) |
| `CharacterContent/Items/`, `Invocations/`, `Summons/`, `ToolProficiencies/` | 33 | |
| `CharacterContent/Species/` | 36 | |
| `CharacterContent/Features/` | 199 | |
| `CharacterContent/Classes/` | 151 | the creator's registry walks these (Step 2) |
| `Builds/` own modules | 14 | `CharacterBuilder.py`, `StartingEquipment.py`, `CharacterCreator/`, `ItemSheets/`, `Tests/` |
| `Builds/Characters/`, `Builds/Examples/` | 151 | `y2024_bard_valor_clover.py`; build names are class names, so sheets and snapshots don't change |
| `Run*.py` | 6 | `run_character_creator.py` (Open question 2); HOWTO.md, CLAUDE.md, `.vscode/` |

test-layout-plan.md's Decision 7 (rename `Builds/Tests/` to
`Builds/TestCharacters/`) fits into the `Builds/` row.

### Step 5. Keep it that way

- The `coding-guidelines` skill's module-name rule says the convention
  above, replacing "module names follow their folder".
- A test in `tests/Codebase/` fails on a PascalCase module, or a folder
  that isn't PascalCase, outside the exceptions listed above.
- The agents that create files (`subclass-implementer`,
  `character-engine-dev`, `monster-designer`, `content-scraper`,
  `test-bughunter`) and their skills name new files by the rule. Their
  examples are rewritten by the tool in Step 4, but check them by hand.

## Order and verification

Step 0, then test-layout-plan.md, then Steps 1-5 here, each step while no
agent is editing code. Each commit is self-contained: it builds, typechecks
and passes the suite on its own, so any one of them can be reverted. After
the last step, run every app once (`run-apps` skill), the Character Creator
for a build and a reopened fight in the combat UI, since those read files
by name at runtime, where a missed rename shows first.

## Status

- [ ] Step 0. Agree the convention
- [ ] Step 1. A rename tool
- [ ] Step 2. No code reads a file name as data
- [ ] Step 3. The two lowercase folders
- [ ] Step 4. Modules, one area at a time
- [ ] Step 5. Keep it that way

## Decisions

(none yet)

## Open questions

1. **Which convention?** **Suggestion: B**, PascalCase folders and snake_case
   modules (see "Why this one").
2. **Rename the `Run*.py` entry points** (`RunCharacterCreator.py` to
   `run_character_creator.py`)? Every command in HOWTO.md and CLAUDE.md
   changes, and so does muscle memory. **Suggestion: yes, last**, so the
   rule has no exception that people see every day.
3. **Build files** (`Y2024_Bard_Valor_Clover.py`): snake_case like every
   module (`y2024_bard_valor_clover.py`), or an exception because the file
   name reads like the build's title? **Suggestion: snake_case.** The
   build's name on the sheet comes from its class, not its file.
4. **Where the rename tool lives.** **Suggestion:**
   `.claude/skills/coding-guidelines/rename_modules.py`, with its reviewed
   map beside it. It is useful again whenever a module moves later, and
   `tests/Tooling/test_skill_scripts.py` keeps it running.
5. **Test folders that mirror no folder** (`combat/triggers/` and
   `combat/ui/arena/` in test-layout-plan.md). **Suggestion:** fold
   `triggers/` into `tests/Combat/Effects/`, which then holds 19 files,
   since `triggers.py` is one of that package's modules. Keep
   `tests/Combat/CombatUIQt/Arena/`, since 17 battle map tests in one
   folder are easier to find than mixed into 28 others.
6. **`libcst` as a new development dependency** (in `requirements.txt` or
   a new `requirements-dev.txt`)? A text-only rewrite can't safely rename a
   module's uses in the body of a file, after the 1299 lines that import a
   module by name. `rope` is the other standard
   tool, but it renames one module at a time over the whole project, which
   is slow for 710 renames. **Suggestion: libcst, development only.**

## Revisions

(none yet)
