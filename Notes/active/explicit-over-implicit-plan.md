# Plan: explicit rather than implicit

## How to use this document

This is a living plan. Tick **Status** in the same change as the step it
records. Write better solutions into **Revisions**, move answered **Open
questions** to **Decisions**, and log bugs found along the way with the
`discovered-issues` skill. Between edits, run only the test files a step
lists, and run the full suite before ticking a step.

**It no longer waits for [sheet-testing-plan.md](sheet-testing-plan.md)**:
the build list the two plans shared now lives in its own file. See "Order
and verification".

## Goal

The user (2026-12-20): "This code base have some parts related to 'auto
discovery', where you find modules and character builds not explicitly but
rather implicitly by searching a folder. I don't like having implicit
finding, I would like it to be explicit instead. Overall, I don't like
implicit solutions. [...] I want clean, easy to maintain, understandable
solutions even if some refactoring is required."

Today the code finds builds, item sheets, monsters, classes, subclasses,
species and feats by scanning folders and modules. The Character Creator
also infers facts by parsing source code. Replace each of these with a list
written in code, or with a fact declared where it belongs.

## The rule

1. **What exists is a list in code.** When code needs "every X" (every build
   to render, every subclass the Creator offers, every monster in the
   catalog, every feat a picker lists), it reads one explicit tuple or dict
   of X. That list lives in the module that owns X and is built from
   ordinary imports. Adding an X means adding one line there.
2. **Facts are declared, not inferred.** Nothing is learned from a folder's
   files, a class or function name's prefix or suffix, what a module happens
   to define, or a module's source text. A parameter's choices are in its
   annotation. A subclass's class and levels are in its entry.
3. **Only tests look at the folders.** A test may scan the source to check
   that a list from rule 1 is complete, or to check a claim about every
   class written in the source. A completeness test fails by naming what is
   missing and the list it belongs in. All such scans go through one
   helper (`tests/_source_sweep.py`, Step 1).

The repo already works this way in two places, and they are the model:
spells (`SPELLS` in each `content/spells/spell_classes/` module, `MODULES`
in its `__init__.py`, and `test_every_module_lists_its_classes`) and
campaigns (`CAMPAIGNS` in `campaigns/__init__.py`).

## Why

| Implicit today | What goes wrong | Explicit instead |
|---|---|---|
| A subclass is found only if its module has a class ending in `CustomStarterClassArgs` | The 2024 Swashbuckler has none, so the Creator doesn't offer it, with no warning (DI-174). 140 subclass modules, 136 offered | A missing entry fails the completeness test, which names it |
| Item sheets are functions whose name ends in `_item_sheet` | A typo in the name drops the sheet without a message | The list names the function, so a typo is a `NameError` |
| A build module whose name starts with `_` is skipped | The rule is in `run_character_creator.py` only, and nothing in the build folder says so | The list holds the builds that run. `_template.py` simply isn't in it |
| Tests import `BuildSelector` from an entry point (`run_character_creator.py`) | Tests depend on a script, and four copies build `{**BuildSelector.builds(), **ExampleSelector.builds()}` | `builds/catalog.py`, one name per set |
| The Creator reads skill pools, enum choices and granted spells out of source text (CS-032) | A refactor of a feature's body changes what the Creator offers. Pyright and rename tools can't see it | Annotations and the engine's own answers |
| `content/monsters/__init__.py` and each `cr_*/__init__.py` re-export everything with `import *` | Nothing uses them, and they break the "an `__init__.py` holds only its docstring" rule | Docstring-only `__init__.py` files and explicit `MONSTERS` tuples |

Explicit lists also make "where is X used?" and "which builds run?"
answerable by reading one file. Go-to-definition, find-references, pyright
and the module-rename tool all see them. Import order stops mattering.

What it costs: adding a build, subclass, monster or feat takes one more
line, always in a known place. The completeness tests name that line when
it's forgotten, and the agent prompts and docs say where it goes (each step
updates them).

## What is implicit today

Found with `grep` for `pkgutil`, `import_module`, `inspect.getmembers`,
`vars(module)`, `__subclasses__`, `getsource`, `.glob(`, `.rglob(` and
`import *` across the repo, excluding `.claude/worktrees/` and `.git/`.
Baseline on 2026-12-20: 46 registered builds, 113 example builds, 568
catalog monsters, and, as the Creator finds them, 13 classes, 136
subclasses, 37 species and 2954 importable names. There are 138 subclass
enum members.

### Builds and item sheets (Step 2)

| Where | What it does |
|---|---|
| `run_character_creator.py` `ExampleSelector.builds()` | `pkgutil.iter_modules` over `builds/examples/`, skips `_*` names, keeps each `is_build_class` it finds |
| `run_character_creator.py` `BuildSelector.builds()` | Explicit already, but it lives in an entry point that 8 test files import |
| `run_item_sheets.py` | `pkgutil.iter_modules` over `builds/item_sheets/`, keeps the functions whose name ends in `_item_sheet` |
| `tests/_example_builds.py` `build_example(module_name)` | Imports a build by module name as text, then takes the first `CharacterBuilder` subclass it finds (6 test files call it) |
| `builds/examples/_template.py` | Its instructions say to add a build to `BuildSelector` |

### Monsters (Step 3)

| Where | What it does |
|---|---|
| `content/monsters/catalog.py` `catalog_monsters()`, `cr_folders()`, `stat_block_classes()` | Checks which `cr_*` folders exist, imports their modules by name and keeps every `ExtendedCombatantData` subclass `inspect.getmembers` finds |
| `content/monsters/__init__.py`, `cr_*/__init__.py` (generated) | `from .cr_N import *` and `from .monsters import *` chains, which nothing uses |
| `tools/monsters/monster_stats.py`, `.claude/skills/balance-monster/check_monster.py` | Go through `cr_folders()` and `stat_block_classes()` |
| `tests/combat/picker/test_monster_combat_effects.py`, `tests/combat/ui/test_amounts.py`, `tests/content/monsters/test_ability_text.py`, `test_effect_text.py`, `test_stat_text.py` | Each uses `pkgutil.walk_packages` over `content.monsters` plus `inspect.getmembers`, five copies of the same walk |
| `tools/spell_class_converter.py` `package_init()` | Globs its own output folder to learn which level modules exist, although it wrote them itself |

### Classes, subclasses, species and feats (Steps 4-7)

| Where | What it does |
|---|---|
| `character_creator/registry.py` `classes()`, `subclasses()` | `rglob` over `content/classes/`. Takes a class's key from its args class name minus the `CustomStarterClassArgs` suffix, and ties a subclass to its class through args class inheritance (CS-041). Finds level classes by base class and their level from an attrs field default |
| `registry.species()` | Globs `content/species/` and keeps `SpeciesBuilder` subclasses |
| `registry.concrete_subclasses(base)` | Offers every public, non-abstract subclass of `base` defined in `base`'s module (feats, fighting styles and the like) |
| `registry.name_to_import()` | Walks every module under `content/feats/` and `content/classes/`, and keeps the first class of each name where names clash (DI-171) |
| `registry.ensure_repo_on_path()`, `code_gen.validate_build_file()` | Put the repo on `sys.path`, so imports work by path mutation (CS-066) |
| `code_gen.validate_build_file()`, `tests/character_creator/test_roundtrip.py` `_builder_class()` | Take "the one `CharacterBuilder` subclass" in a generated module, although the generator wrote its name |
| `tests/builds/test_all_builds.py` `_subclass_levels_defined()` | Finds a subclass's levels by base class names that start with `SubclassLevel` |
| `tests/content/species/test_species.py` `species_builder_classes()`, `tests/content/features/test_improved_descriptions_render.py` | Each sweeps `content/` with its own copy of the scan |
| `tools/scrapers/generate_class_handouts.py` | Keeps its own roster of classes and subclasses (CS-037), finds files by case- and underscore-blind name matching, and lists each module's `Feature` classes with `inspect.getmembers` |

### Facts inferred from source text (Step 8)

| Where | What it infers |
|---|---|
| `registry.granted_member_names()` | The spells a class or subclass grants, from `add_spell` / `add_cantrip` / `FeatureSpell` calls with `Spells.X` arguments in its source and its imported feature modules (CS-032) |
| `registry.skill_pool_hints()` | A level parameter's allowed skills, from the `Skill.X` constants in the source of the feature class it's passed to |
| `registry.enum_param_hints()` | That a parameter annotated `str` holds enum members, from source where it's passed next to an enum class |

## What stays, and why

- **Lint tests that read every source file as text**: `test_layering`,
  `test_module_names`, `test_reflection_sites`, `test_roll_sites`,
  `test_text_readers`, `test_combat_ui_structure`, `test_test_layout`, and
  the source checks in `test_proficiencies` and `test_feature_apply_order`.
  Their subject is the files themselves. Rule 3 allows them.
- **Scans of data folders the app owns**: combat log backups
  (`combat/logs/files.py`), long-rest archives (`combat/fight/stats.py`),
  orphaned logs (`tools/prepare_encounters.py`), stale sheet pages
  (`sheets/character_sheet_writers.py`) and stale `Output/` folders
  (`run_character_creator.py`). These are saved files, not code. Listing
  them is how the app finds what the user saved.
- **`.claude/` scripts that list agent and skill Markdown files**: the
  files are the data. (`check_monster.py` and `multiclass_report.py`
  import code and change in Steps 3 and 2.)
- **The Creator's build-file loader** (`character_creator/loader.py`)
  parses the build file the user opened. Reading a file you were handed is
  not discovery. Whether a build should be data instead of code is Open
  question 3.
- **The spell catalog's install-on-import** is implicit, but it was decided
  on purpose (spell-identity-plan.md Q2). See Open question 2.

## Steps

Each step updates, in the same change, the docs, agent prompts and skills
that tell someone where to add the thing it lists. An agent must not learn
the new place only at Step 9.

### Step 1. Guard first: the sweep helper and the discovery-sites test

- New `tests/_source_sweep.py`, the one place tests scan the source:
  `classes_defined_under(package, base)` (public, non-abstract, defined in
  the module, not imported) and `functions_defined_under(package)`. It
  replaces the private copies in `test_species.py`,
  `test_improved_descriptions_render.py` and `test_all_builds.py` as each
  step reaches them.
- New `tests/codebase/test_discovery_sites.py`, built like
  `test_reflection_sites.py`. It finds every discovery site in the app
  folders, `tools/` and `run_*.py`: `pkgutil`, `importlib.import_module`
  with a non-literal argument, `inspect.getmembers`, `vars(<module>)`,
  `__subclasses__()`, `inspect.getsource`, `.glob(` / `.rglob(` /
  `.iterdir()`, and `from x import *`. It compares them with a
  `SITES` dict of `(file, scope, kind) -> why`. Each entry is either
  `"step N"` or `"stays: <reason>"`, for the data folders above. A new site
  fails until it's listed. A site that's gone fails until its entry goes.
  The `"step N"` entries only shrink.

Done when the test passes on today's code, and each kind was checked to
fail on a planted case.

**Who:** main session (small, and it needs care).

### Step 2. Builds: `builds/catalog.py`

New `builds/catalog.py`, the one list of builds:

```python
CHARACTERS: dict[str, BuildClass]       # today's BuildSelector, minus the test characters
TEST_CHARACTERS: dict[str, BuildClass]  # SpellSlotTest*
EXAMPLES: dict[str, BuildClass]         # {cls.__name__: cls for cls in (...113 classes...)}
ALL_BUILDS: dict[str, BuildClass]       # the three together, what the tests iterate
ITEM_SHEETS: tuple[Callable[[], ItemSheet], ...]
```

- Keep every key as it is today, so `tests/snapshots/build_stats.json`
  doesn't change. Example keys are the class name, as `ExampleSelector`
  gives them now. Unifying the keys is Open question 1.
- `run_character_creator.py` reads `CHARACTERS | TEST_CHARACTERS` (today's
  default set) or `EXAMPLES` (`--example`). `BuildSelector` and
  `ExampleSelector` go. `get_build(name)` becomes `ALL_BUILDS[name]()` at
  its callers.
- `run_item_sheets.py` loops over `ITEM_SHEETS`.
- Tests import `builds.catalog` instead of `run_character_creator`
  (`test_all_builds`, `test_cleric_order`, `test_monk_features`,
  `test_sorcerer_draconic`, `test_subclasses`, `test_wizard_bladesinger`,
  `test_proficiencies`, `test_feature_apply_order`, and `tests/_builds.py`,
  which holds `ALL_BUILDS`, `BUILD_PARAMS` and `build(name)` for every
  test).
- `tests/_example_builds.build_example()` takes the build class instead of
  a module name. Its 6 callers import the class.
- `is_build_class()` loses its last discovery caller. Delete it if nothing
  else uses it.
- New `tests/builds/test_catalog.py`: every `CharacterBuilder` subclass
  defined in `builds/characters/`, `builds/examples/` and
  `builds/test_characters/` is in exactly one list, and every function
  defined in `builds/item_sheets/` is in `ITEM_SHEETS`. `builds/generated/`
  is the Creator's output and is not listed. The Creator loads those files
  by path.
- Docs: `builds/README.md`, `builds/QUICKSTART.txt`, `_template.py`,
  `ARCHITECTURE.md` ("A build: ... and its class in `builds/catalog.py`"),
  `HOWTO.md`, and the `subclass-implementer`, `character-engine-dev`,
  `multiclass-builds` (and `multiclass_report.py`) and
  `equipment-inventory` entries that mention `BuildSelector` or the
  examples folder.

Verify: `build_stats.json` unchanged, 46 + 113 builds, and every item
sheet rendered.

**Who:** `character-engine-dev`.

### Step 3. Monsters, and generators that write what they know

- `tools/monsters/generate_monsters.py` ends each generated
  `cr_*/monsters.py` with `MONSTERS: tuple[type[ExtendedCombatantData], ...] = (...)`.
  It writes `cr_*/__init__.py` and `content/monsters/__init__.py` as
  docstrings only, with no `import *`. Then regenerate.
- Each hand-written `monsters_homebrew.py` gets a hand-written `MONSTERS`
  tuple, as spell modules have `SPELLS`.
- Split `content/monsters/catalog.py`:
  - `content/monsters/tiers.py` keeps the light helpers tools import to
    decide where a monster is written: `cr_to_tier`, `tier_folder_name`,
    `MONSTERS_DIR`. The generator must not import the modules it is about
    to overwrite.
  - `catalog.py` imports every tier's modules explicitly and lists them:
    `OFFICIAL_MODULES`, `HOMEBREW_MODULES`, and `catalog_monster_classes()`
    and `catalog_monsters()` read their `MONSTERS`. `cr_folders()`,
    `tier_module_name()` and `stat_block_classes()` go.
- `monster_stats.py` and `check_monster.py` read the two module lists.
- The five test copies of `pkgutil.walk_packages` read
  `catalog_monster_classes()`.
- `tests/content/monsters/test_catalog.py`: every `ExtendedCombatantData`
  subclass defined in a `cr_*` module is in that module's `MONSTERS`, and
  every `cr_*` module is in one of the two lists.
- `tools/spell_class_converter.py` `package_init()` lists the modules it
  writes (`module_name(level)` for levels 0-9) instead of globbing its
  output folder.
- Docs: the `monster-stat-blocks` and `balance-monster` skills and the
  `monster-designer`, `monster-balancer` and `monster-ability-converter`
  agents ("add the class to the module's `MONSTERS`"). Also
  `ARCHITECTURE.md` "A monster", and its note on `__init__.py` re-exports
  (the test's list of them shrinks).

Verify: still 568 catalog monsters, the same classes in the same order.
`monster_score.py` output is unchanged for a few monsters.

**Who:** `character-engine-dev`. The generator's output format follows the
`monster-stat-blocks` skill.

### Step 4. Species and choice lists

- `content/species/catalog.py`: `SPECIES: tuple[type[SpeciesBuilder], ...]`,
  imported explicitly. `registry.species()` reads it.
- Each module that defines picker choices lists them, as spells do:
  `ORIGIN_FEATS`, `GENERAL_FEATS`, `FIGHTING_STYLES` and `EPIC_BOONS` in
  `content/feats/`. Do the same for every other base the Creator's
  `ClassPickerEditor` is opened with. Find those by logging
  `concrete_subclasses()`'s argument once over every level class's and
  species builder's parameters, before changing anything.
- The Creator keeps one explicit table, `CHOICES: dict[type, tuple[type, ...]]`
  (base -> its list), and `concrete_subclasses()` goes. A guard test
  checks that every base appearing in a parameter annotation has an entry.
- Completeness tests through `_source_sweep`: every `SpeciesBuilder` in
  `content/species/` is in `SPECIES`, and every public, non-abstract
  subclass of a listed base in its module is in its list.
  `species_builder_classes()` in `test_species.py` goes.
- Docs: `ARCHITECTURE.md` "A species" and "A feat", and the
  `character-engine-dev` agent.

Verify: the Creator offers the same 37 species and the same choices per
picker (compare the dumps from before and after). `test_roundtrip` passes.

**Who:** `character-engine-dev` for the content lists,
`character-creator-gui` for the registry.

### Step 5. Class and subclass entries

- Two small frozen value objects in `content/classes/class_builder.py`,
  next to `CustomStarterClassArgs` and `LevelFeatures`, in the repo's
  current style (see [attrs-to-dataclasses-plan.md](attrs-to-dataclasses-plan.md)):

  ```python
  class ClassEntry:
      character_class: CharacterClass
      args_class: type[CustomStarterClassArgs]
      levels: Mapping[int, type[LevelFeatures]]       # {1: ClericLevel1, ...}

  class SubclassEntry:
      subclass: Subclass                              # ClericSubclass.KNOWLEDGE
      character_class: CharacterClass
      args_class: type[CustomStarterClassArgs]
      levels: Mapping[int, type[LevelFeatures]]       # {3: ClericKnowledgeLevel3, ...}
  ```

- Each class module ends with `CLASS = ClassEntry(...)`, and each subclass
  module with `SUBCLASS = SubclassEntry(...)`. The facts sit next to the
  code they describe.
- `content/classes/catalog.py` imports the 13 class modules and every
  subclass module explicitly: `CLASSES`, `SUBCLASSES`, `class_entry()` and
  `subclasses_of()`. It is an index of the package, not a class's module,
  so "a class's modules never import its subclasses" still holds. Say so
  in `ARCHITECTURE.md`.
- Completeness tests:
  - every member of every `Subclass` enum has exactly one entry. The enum
    is already an explicit list, so this needs no folder scan. Members with
    no code yet go in a listed known-missing set;
  - every module under `content/classes/*/subclasses*/` defines `SUBCLASS`
    and is in `SUBCLASSES`;
  - each `levels` value subclasses the matching `SubclassLevelN` /
    `BaseClassLevelN`.
- `test_all_builds._subclass_levels_defined()` reads the entry's `levels`.
- Expect this step to surface what discovery hid: the Swashbuckler
  (DI-174) and the three Psion subclasses, whose class has no class module
  yet. Fix DI-174 here. List the Psion subclasses as known-missing until
  the Psion class exists.
- Docs: `ARCHITECTURE.md` "A subclass", the `subclass-implementer` agent
  (its procedure gains "add `SUBCLASS` and list it in the catalog"), and
  `character-engine-dev`.

**Who:** `character-engine-dev`. Write the 153 entries with a scratch
script in the scratchpad, then review the diff by hand.

### Step 6. The Creator reads entries, not names

Done in two commits, the move apart from the design change:

- **6a.** `registry.classes()` and `subclasses()` build `ClassInfo` /
  `SubclassInfo` from `content.classes.catalog`. `_modules_in`,
  `_modules_under`, `_args_classes_in`, `_collect_level_classes` and
  `_level_of` go. Keys stay the same strings for now. The Creator offers
  the same choices, plus the Swashbuckler.
- **6b.** Key by the rules enums: `BuildSpec.class_key: CharacterClass`,
  `subclass_key: Subclass`. `ARGS_CLASS_SUFFIX` goes. The loader maps a
  build file's `XCustomStarterClassArgs` to its entry by an exact
  `entry.args_class.__name__` match, which is reading the file it was
  given. If a `BuildSpec` is saved anywhere, convert at that boundary.
- `name_to_import()` builds its index from the catalogs (class, subclass,
  species, feat and choice lists) and the explicit list of rules modules
  it has today. It no longer walks every module. Report name clashes
  instead of keeping the first (DI-171).
- `validate_build_file()` and `test_roundtrip._builder_class()` take the
  class by the name the generator wrote (`build_spec`'s class name).
- Remove `ensure_repo_on_path()` and the subprocess's `sys.path.insert`.
  The Creator runs from the repo root like every other entry point
  (CS-066).
- Close CS-041 and CS-066.

Verify: `tests/character_creator/`, a Creator screenshot with the
`run-apps` skill, and generating and reloading one build per class.

**Who:** `character-creator-gui`.

### Step 7. Each class and subclass lists its features, and the handouts read the catalog

- A class's or subclass's features are the ones its level builders
  grant: that list already exists, so it isn't written a second time
  (one fact, one field; revised 2026-12-23, see Revisions). One helper,
  shared with Step 8's granted spells, builds each class and subclass
  to level 20 with the Creator's default choices and reads the features
  granted. `ClassEntry` and `SubclassEntry` don't gain a `features` field.
- Completeness test: every public, non-abstract `Feature` subclass defined
  in a class's or subclass's modules is granted by exactly one class or
  subclass at some level. A feature no builder grants is dead code or a
  missing grant, and the test names it. Shared private bases (`_X`) are
  exempt by rule 3's helper. A feature only a choice grants (a pick
  between two features) is listed in the test with the choice that grants
  it.
- `test_improved_descriptions_render.py` reads the class, subclass, feat
  and species lists. Only what no list covers (species traits, for one)
  still comes from `_source_sweep`.
- `tools/scrapers/generate_class_handouts.py` reads `content.classes.catalog`:
  its roster (`CLASSES`, `SUBCLASSES`, `LEGACY_2014_SUBCLASSES`, keyed by
  `py_stem` strings) becomes the entries plus the handout-only text (flavor
  file, summary). `_loose()`, `feature_module()` and the `getmembers` walk
  go. Close CS-037. CS-038 (guessing constructor arguments) is a separate
  fix: note it, don't widen.

**Who:** `character-engine-dev` for the lists (scripted first draft,
reviewed). `content-scraper` for the handouts.

### Step 8. Declare what the Creator infers (CS-032)

First, print what each inference produces today over every level class
and species builder. That output is the worklist and the expected result.

- **Enum parameters:** annotate each parameter that holds enum members
  with the enum (or a union of enums) instead of `str`. Pyright gains from
  this too. `enum_param_hints()` goes.
- **Skill pools:** the feature declares its pool
  (`SKILL_CHOICES: ClassVar[tuple[Skill, ...]]`) and uses it in its own
  check. The level parameter names it the way spell picks name their list:
  `Annotated[Skill, BlessingsOfKnowledge.SKILL_CHOICES]`.
  `resolve_annotation()` already reads `Annotated` metadata for spells.
  `skill_pool_hints()`, `_skill_constants_in_source()` and
  `_resolve_attr_chain()` go.
- **Granted spells:** ask the engine instead of the source. Build the
  class (and subclass) to level 20 with the Creator's default choices
  (Step 7's helper), and read the spells granted with a source other than
  `CHOSEN`. Then the
  Creator shows what the build will really get. Write a short design note
  in **Revisions** before coding. If building is too slow or needs
  choices the Creator can't fill, the fallback is a declared
  `granted_spells` on the entry. `granted_member_names()`,
  `_spell_member_names()`, `_imported_modules()` and `_parse_module()` go.
- Close CS-032.

Verify: the worklist's before and after match. `tests/character_creator/`
passes.

**Who:** `character-creator-gui`, with `character-engine-dev` for the
content annotations.

### Step 9. Keep it that way

- `test_discovery_sites.py` holds only `"stays: ..."` entries. Make the
  `"step N"` kind an error.
- The `coding-guidelines` skill gains a principle: **say what exists: a
  list in code, not discovery** (rule 1-3 above, with the spells and
  campaigns as examples). Add "discovery" to its signals to grep for.
- Check that every doc, agent and skill named in Steps 2-8 says where to
  add things (`grep -rn "BuildSelector\|ExampleSelector\|cr_folders\|concrete_subclasses\|_item_sheet"`,
  excluding `.claude/worktrees/`, `.git/` and finished plans).
- `ARCHITECTURE.md` "Where do I put..." names the list for every kind of
  content.

**Who:** main session.

## Order and verification

**Independent of the sheet-testing plan.** The build list
(`ALL_BUILDS`, `BUILD_PARAMS`, `build(name)`) moved out of
`tests/_snapshot_helpers.py` into `tests/_builds.py`, so Step 2 here edits
`tests/_builds.py` and that plan's Step 5 edits the snapshot machinery left
in `_snapshot_helpers.py`. Neither waits for the other.

Within this plan:

- Step 1 first, so every later step shows up as entries leaving `SITES`.
- Steps 2 and 3 touch disjoint files, but both edit `SITES`. Run them one
  after the other.
- 4 -> 5 -> 6 -> 7 in order. Each builds on the lists the one before made.
- Step 8 after 6. Step 9 last.
- Agents run one after another: Steps 4-8 share `content/` and
  `character_creator/registry.py`.

Per step, run the step's own tests, then before ticking:

```bash
./run_tests.sh -q -x
./typecheck.sh
```

Record each step's before and after counts in **Revisions** (builds,
monsters, species, classes, subclasses, picker choices, importable names),
and say why any count changed.

## Status

- [x] Step 1. Guard first: the sweep helper and the discovery-sites test
  (2026-12-20, before the sheet-testing plan finished: it touches none of
  that plan's files)
- [x] Step 2. Builds: `builds/catalog.py` (2026-12-21; two build classes
  were never listed, see Revisions and DI-175)
- [x] Step 3. Monsters, and generators that write what they know
  (2026-12-21; every tier's `MONSTERS` added by hand, see Revisions)
- [x] Step 4. Species and choice lists (2026-12-21; the Fighting Style
  picker now offers the 13 styles, see Revisions and DI-176)
- [x] Step 5. Class and subclass entries (2026-12-21; DI-174 was
  misdiagnosed and stays open, see Revisions)
- [x] Step 6. The Creator reads entries, not names (6a, 6b; 2026-12-21,
  one name clash kept as it was, DI-177, see Revisions)
- [x] Step 7. Features listed per class and subclass; handouts read the catalog
  (7a 2026-12-23: helper, completeness test; 7b 2026-12-23: handouts, see
  Revisions)
- [ ] Step 8. Declare what the Creator infers (CS-032)
- [ ] Step 9. Keep it that way

## Decisions

- **Explicit lists plus completeness tests**, not self-registration
  (`__init_subclass__`, decorators). Registration on import is implicit
  too: what's in the registry depends on what happens to be imported.
  spell-identity-plan.md Q2 ruled it out for the same reason (test classes
  and re-imports registering twice). (2026-12-20)
- **Each fact lives next to its code** (`SUBCLASS`, `MONSTERS`, `SPELLS`),
  and a package-level `catalog.py` lists the modules. That avoids one huge
  table far from the code it describes. (2026-12-20)
- **Data-folder scans stay** (logs, archives, output pages). They list
  saved files, not code. (2026-12-20)
- **Keys stay as they are during the move** (Step 2, Step 6a), so goldens
  and tests don't change in the same commit as the structure. (2026-12-20)
- **The 2014 Swashbuckler goes** (the user, 2026-12-21). CLAUDE.md says a
  subclass with a 2024 reprint doesn't get its 2014 version, and its args
  class had the 2024 one's name, which hid the 2024 Swashbuckler in the
  Creator (DI-174). Its example build, Cosimo Duelaire, was rebuilt on the
  2024 Swashbuckler (`y2024_rogue_swashbuckler_cosimo_duelaire`) with no
  change in stats.

## Open questions

1. **One key scheme for builds?** Registered builds use hand-typed keys
   (`"Y2024_Paladin_Devotion_ElricPactsworn"`) and examples their class
   name. A hand-typed key is a second copy of the build's name.
   **Suggestion:** after Step 2, in its own commit, key every build by its
   class name (`{cls.__name__: cls for cls in (...)}`), rename the keys in
   `build_stats.json` and the tests that name a build. That's a pure
   rename, checked by the stats values staying equal.

2. **The spell catalog's install-on-import.** `ClassSpell.named()`,
   `find()` and `all_classes()` work only once something has imported
   `content.spells`. Until then they raise a clear `RuntimeError`, so it
   fails loudly, but it is still implicit. The engine needs it in one
   place: iterating a rule `SpellList` (`engine/spells/spell_list.py`).
   **Suggestion:** leave it for this plan, and look at it afterwards as its
   own small plan. The explicit design is to iterate rule lists in
   `content/spells/lists.py`, which can import the catalog, and to have
   callers above `engine/` name `content.spells` directly. That revisits a
   recorded decision, so it needs its own look.

3. **Should a build be data instead of code?** The Creator reads build
   files by parsing their Python (`loader.py`, with warnings for what it
   can't map). A data format would make loading exact, but it's a redesign
   of builds, the Creator and every build file. **Suggestion:** out of
   scope here. Raise it after Step 6, when the Creator's registry is
   explicit and simpler to reason about.

4. **Is Step 7 worth it?** It lists about 1,100 feature classes, for the
   handouts and one test. **Suggestion:** yes. "Which features does the
   Cleric have" is a real fact, the completeness test keeps it right, and
   it removes the last module scan from `tools/`. If it turns out too
   heavy, the fallback keeps the handouts' module scan as a listed
   `"stays: ..."` entry. That would be a documented exception, not a
   silent one.

## Revisions

- **Step 1 (2026-12-20).** `tests/_source_sweep.py` has `modules_under`,
  `classes_defined_in`, `classes_defined_under` and
  `functions_defined_under`. Checked against today's private copy: it finds
  the same 37 species builders as `test_species.species_builder_classes()`,
  and the 6 item-sheet functions. `tests/codebase/test_discovery_sites.py`
  sweeps the app folders, `tools/` and `run_*.py`, and found **61 sites**:
  6 `"stays: ..."` and 55 `"step N"` (step 2: 6, step 3: 33, of which 28
  are the `import *` re-exports, step 4: 1, step 6: 7, step 7: 3, step 8: 5).
  Each kind is checked on a planted source in the test itself
  (`test_each_kind_is_found_in_a_planted_file`), including a literal
  `import_module("x")` and a bare `vars()` that must not count.
  - Two kinds the plan didn't name are swept too: `os.listdir` /
    `os.scandir` / `os.walk` / `glob.glob` count as "folder listing", and
    `__import__` counts as `import_module`.
  - Sites the inventory above missed, now in `SITES`:
    - `character_creator/ui.py` `_instantiate_from_expr` imports a module
      by the name string `name_to_import()` maps to (step 6). When Step 6
      rebuilds `name_to_import()` from the catalogs, let it hold the object
      next to its import text, so the UI takes the object instead of
      importing by string.
    - `registry._classes_defined_in` (`vars`) serves both Step 4
      (species, `concrete_subclasses`) and Step 6 (classes). It goes with
      its last caller, in Step 6.
    - `registry.name_to_import.add_classes_of` (`vars`) lists what the
      rules enum modules define. Step 6 decides whether that stays (a
      listed module's own names) or becomes explicit too; if it stays,
      its entry becomes `"stays: ..."`.
    - `tools/spell_class_converter.py` `_write_checked` globs its output
      folder to back up the files before writing (step 3: back up the
      files it's about to write instead). Its `import_module(PACKAGE)` is
      a re-import of its own package by a fixed name, listed as `stays`.
  - Not swept: `.claude/` scripts (`check_monster.py`,
    `multiclass_report.py`). Steps 2 and 3 change them by hand, as listed.
- **Step 3 (2026-12-21).** Catalog before and after: **568 monsters**
  (513 official, 55 homebrew), the same `(module, class)` list in the same
  order, compared in full. `monster_score.py -v` (Goblin Warrior, Accursed,
  Aboleth), `check_monster.py --all-homebrew` and `extract_all()`'s whole
  output are unchanged. The 33 `"step 3"` entries left `SITES`.
  - **No tier was regenerated.** The generator as it was reproduced none
    of the 27 `cr_*/monsters.py` files, not even after Black (DI-156: every
    file has drifted, not only the hand-edited cr_0, cr_10 and cr_17). So
    each file's `__all__` list was replaced by hand with the `MONSTERS`
    tuple the generator now writes, and a scratch check confirmed that
    generator + Black gives the same tail for every tier. Only the
    `__init__.py` files were rewritten from the generator. "Then
    regenerate" waits for DI-156.
  - `__all__` is gone: with no `import *` left it was a second list of the
    same classes.
  - **Order:** the catalog was tier by tier, official then homebrew within
    a tier. Two flat tuples can't say that, so `catalog.py` lists
    `TIERS: tuple[CatalogTier, ...]`, one line per tier
    (`CatalogTier(cr_0_monsters, cr_0_homebrew)`), and derives
    `OFFICIAL_MODULES` and `HOMEBREW_MODULES` from it. `listed_monsters(module)`
    is the one place that reads a module's `MONSTERS`. Every tuple is in
    class-name order, the order `inspect.getmembers` gave.
  - `tests/combat/fight/test_combatant_keys.py` also read the re-exports
    (`vars(content.monsters)`, official monsters only). It reads
    `catalog_monsters()` now, so it checks the homebrew ones too. The five
    test walks covered exactly the 568 catalog classes, so nothing was
    dropped; `test_effect_text`'s official-only check iterates
    `OFFICIAL_MODULES` instead of matching module names.
  - `test_layering`'s `INIT_CODE_ALLOWLIST` lost `content/monsters/`.
  - `tools/spell_class_converter.py` names the levels in a local
    `SPELL_LEVELS = range(10)`; `rules/numbers.py` has no spell-level
    constant yet (`engine/spells/spell_list.py` keeps a private `_LEVELS`).
- **Step 4 (2026-12-21).** `content/species/catalog.py` lists **37
  species** in `SPECIES`, in the order `registry.species()` found them
  (module name, then definition order), so its dict and `name_to_import()`
  (2954 names) are unchanged. `CHOICES` in `character_creator/registry.py`
  maps each of the **13 bases** a class picker opens with to its list.
  Before -> after, compared in full by a scratch dump that walks every
  class's, subclass's and species' parameters and each choice's own:
  `OriginFeat` 58, `GeneralFeat` 112, `EpicBoon` 30, `Maneuver` 24,
  `ArcaneShotOption` 8, `CharacterImprovement` 54 (all the same names),
  `FeatureActivation`, `Item`, `ToolProficiency` and a bare `list` 1 each
  (the class itself, as the UI's fallback gave), `AbstractArmor` and
  `AbstractWeapon` 0, and **`FightingStyle` 0 -> 13**.
  - **The one change:** `FightingStyle` lives in
    `engine/features/fighting_style.py`, so `concrete_subclasses()`, which
    looked in the base's module, offered no fighting style at all. Its entry
    is `fighting_styles.FIGHTING_STYLES`. The equipment and tool pickers
    have the same cause (bases in `engine/`, choices in `content/items/`
    and `content/tool_proficiencies.py`); they keep today's behavior and
    are logged as DI-176, since listing every item is its own change.
  - Lists the plan didn't name: `MANEUVERS` (`fighter/maneuvers.py`),
    `ARCANE_SHOT_OPTIONS` (`fighter_arcane_archer.py`) and
    `CHARACTER_IMPROVEMENTS` (`engine/features/improvements.py`). Each
    tuple is in class-name order.
  - The UI's fallback ("a concrete base with no subclasses is its own
    choice") is now data: those bases' entries name the class itself.
    `ClassPickerEditor` reads `CHOICES[base]`, so a base without an entry
    raises, and `tests/character_creator/test_choices.py` names it first.
  - `_modules_in` had no caller left and went with its two `"step 6"`
    `SITES` entries; `_classes_defined_in` stays for `classes()`.
- **Prep for Step 2 (2026-12-21).** `ALL_BUILDS`, `BUILD_PARAMS` and
  `build(name)` moved unchanged from `tests/_snapshot_helpers.py` to the new
  `tests/_builds.py` (159 builds before and after), and every test importer
  switched. Step 2 rewrites the build list and the sheet-testing plan's
  Step 5 the snapshot machinery; split, neither plan waits for the other.
- **Step 2 (2026-12-21).** Builds before and after: **159** (42 characters,
  4 test characters, 113 examples), the same keys and the same classes,
  compared in full; `build_stats.json` unchanged. Item sheets: the same **6**
  functions, in the same order. The 6 `"step 2"` entries left `SITES`.
  - **Two build classes were in no list** and still aren't (DI-175):
    `builds/test_characters/multiclass_test.py` and
    `builds/characters/y2024_fighter_bard_valor_clover.py`. Listing them
    would change the count and the snapshots, so `tests/builds/test_catalog.py`
    names them in `NOT_IN_CATALOG`, with a test that fails once either is
    listed. `multiclass_report.py` reads the catalog now, so it can't report
    on them until then.
  - `test_catalog.py` leaves out `builds/examples/_template.py` by module
    name: its placeholder class is public and is a `CharacterBuilder`.
    `functions_defined_under` needed no exclusion; `_source_sweep.py` was
    not changed.
  - `is_build_class` is gone. Its one other caller, `test_roundtrip`'s
    lookup in a generated file loaded by path, uses `classes_defined_in`.
  - `build_example()` had 5 callers, not 6. `test_cleric_order` derived class
    names from file stems and now imports the 7 classes; the
    `test_arcana_unleashed_subclasses` parameters are classes (ids are the
    class names).
  - `test_proficiencies` in the step's list is `test_class_proficiencies`.
    `test_roundtrip` already read `tests/_builds.py`.
  - `multiclass_report.py` takes a catalog key, a class name or a build
    file, and `run-apps/screenshot.py` and `snapshot-diffs/snapshot_diff.py`
    read `builds.catalog`.
- **Step 5 (2026-12-21).** **13 class entries** (`CLASSES`) and **137
  subclass entries** (`SUBCLASSES`), not 153: the 3 Psion subclass modules
  have no `SUBCLASS` until the Psion class exists, and are listed as
  known-missing in `tests/content/classes/test_catalog.py`. One `Subclass`
  enum member has no module: `SorcererSubclass2014.DRACONIC`, reprinted by
  the 2024 `SorcererSubclass.DRACONIC`, so the 2014 version is not added
  (known-missing too). 138 members, 140 subclass modules. The Creator's
  `registry.classes()` / `subclasses()` are unchanged (13 / 136, compared
  in full): Step 5 changes nothing it reads. No `SITES` entry left.
  - **DI-174 was misdiagnosed.** The 2024 `rogue_swashbuckler.py` already
    has `RogueSwashbucklerCustomStarterClassArgs`. The 2014 module defines
    a class of the same name, the registry keys subclasses by args-class
    name, and the 2014 one overwrites the 2024 one. Both modules have their
    own entry now; the fix (rename the 2014 args class, key by entry in
    Step 6, or drop the 2014 reprint) waits for a decision. The
    `subclass-implementer` prompt's "no year suffix needed, the folder
    disambiguates" is what allows the clash.
  - The entries were written by a scratch script from today's code (each
    level class's `SubclassLevelN` / `BaseClassLevelN` base, the args
    class's `subclass=` member, the class whose args class it extends),
    then spot-checked. 84 modules gained `CharacterClass` in their
    `rules.classes` import.
  - The records sit after `CustomStarterClassArgs`, not beside
    `LevelFeatures`: their annotations name it.
  - `Subclass` enums are `str` enums, so `ClericSubclass.SHADOW ==
    MonkSubclass.SHADOW` and `RogueSubclass.SWASHBUCKLER ==
    RogueSubclass2014.SWASHBUCKLER`. The tests and `catalog.py` compare
    members and entries by identity; a set or dict keyed by members would
    merge them.
  - `catalog.py` imports the 2014 Swashbuckler `as rogue_swashbuckler_2014`
    (the one file name both editions share).
  - `test_all_builds._subclass_levels_defined` finds the catalog entry that
    lists the build's level class, so its `inspect` and `sys` imports went.
- **Step 6a (2026-12-21).** `registry.classes()` and `subclasses()` read
  `CLASSES` and `SUBCLASSES`, in the catalog's order: **13 classes, 136
  subclasses**, compared in full with the dump taken before (keys, args
  classes, modules, level numbers and classes, skills blocks, the order of
  each). A subclass's class comes from its entry's `character_class`, no
  longer from which class's args class it extends. The 2014 Swashbuckler
  went first, in its own commit (see Decisions), so the Creator's
  `RogueSwashbuckler` is the 2024 one.
  - `_args_classes_in`, `_collect_level_classes`, `_level_of`,
    `_classes_defined_in` and the `_base_level_bases` /
    `_subclass_level_bases` lookups (with `ALL_LEVELS`) went; the
    `_classes_defined_in` `SITES` entry left. `_modules_under` stays for
    `name_to_import()` until 6b. Keys are still the args class's name minus
    `ARGS_CLASS_SUFFIX`, now in one helper, `_key_of`.
  - `ClassInfo.module` / `SubclassInfo.module` come from
    `inspect.getmodule(entry.args_class)`. Besides the source readers Step 8
    removes (`granted_member_names`), `code_gen` reads them to write the
    build file's import, so they outlive Step 8 unless it changes that too.
  - `skills_block` is unchanged: it reads `CLASS_SKILL_CHOICES` by key and
    never scanned modules.
- **Step 6b and the rest of Step 6 (2026-12-21).** Keys are the rules
  enums: `BuildSpec.class_key: CharacterClass`, `subclass_key: Subclass |
  None`; `registry.classes()` is keyed by `CharacterClass`, and subclasses
  come per class (`subclasses_for`, keyed by `Subclass`; `subclasses()`,
  `subclass_by_args_class_name`, `ARGS_CLASS_SUFFIX` and `_key_of` went).
  The loader matches the args class name over `SUBCLASSES`, then `CLASSES`;
  two new tests in `test_catalog.py` check the args class names are unique
  and no class has two equal subclass members. Compared with the dump taken
  before: the same 13 classes and 136 subclasses (args classes, levels), and
  all 158 builds' generated files byte-identical.
  - UI labels show the enum value ("the Elements", "Scion of the Three").
    The subclass menu keeps today's order, by args class name: sorting by
    the value would reorder 7 classes ("Path of Wild Magic" before "Path of
    the ...").
  - `name_to_import()`: **2956 names before, 1811 after.** It no longer
    walks modules (`_modules_under` went); it reads `CLASSES`/`SUBCLASSES`
    (args and level classes), `SPECIES`, the `CHOICES` lists, the new
    `BUILD_RULES_TYPES` tuple (the rules modules' classes, written out;
    `rules.dice._Random` left out) and the named modules as before. Not in
    the brief but needed: **the types those classes' parameters are
    annotated with** (`ElvenLineage`, `DivineOrderProtectorChoice`,
    `InvocationsLevel2`, ...), which the enum editors write bare; without
    them the round trip broke. The 1208 names dropped are feature classes
    and helpers in class modules that no build or editor names; 63 were
    added (the `improvements` classes from `CHOICES`); 5 now name another
    object than the old first-found one (`ArcaneRecovery`,
    `DamageResistance`, `EmpoweredHealing`, `SpellResistance`: the
    `improvements` class; `FightingStyle`: `engine.features.fighting_style`).
    Each value is an `ImportedName` holding the object too, so
    `ui._instantiate_from_expr` no longer imports by string.
  - **One real clash:** `PotentSpellcastingChoice` is two enums (cleric
    and druid modules). The index keeps the first (the Cleric's) as before,
    listed in `_KNOWN_NAME_CLASHES`, so Druid builds still import the
    Cleric's (DI-177). Any other clash raises. DI-171 (the Swashbuckler
    module names) is fixed.
  - `validate_build_file(path, spec)` and `test_roundtrip._builder_class`
    take the builder by `builder_class_name(spec.name)`.
    `ensure_repo_on_path()` and the subprocess's `sys.path.insert` went; the
    subprocess runs with `cwd=REPO_ROOT`. CS-041 and CS-066 closed.
  - Generate, reload the generated file, generate again: 32 builds differ
    (imports of names used only above the build's level), the same on HEAD
    before this step: DI-178.
  - The `Y2024_Rogue_ShadowMonk_KagenVoidstep` xfail now fails only for
    multiclassing: the loader finds `RogueCustomStarterClassArgs` in
    `CLASSES`.
- **Design review (2026-12-23).** Step 7's `features` tuple on each entry
  would have been a second list of what the level builders already grant,
  and nothing would have kept the two in step (P2, P13). The step now
  reads the features from a level-20 build, with the same helper Step 8
  uses for granted spells, and its completeness test also finds feature
  classes no builder grants. If a level-20 build of every class and
  subclass turns out too slow for the handouts and the test, cache the
  result per test session; don't go back to a hand-written list.
- **Step 7a (2026-12-23): the helper and the completeness test.**
  - *Design.* The helper is `content/classes/default_builds.py`:
    `build_with_defaults(entry, choices) -> DefaultBuild`. It sits in
    `content`, below the Creator, so the Creator (Step 8) and the handouts
    tool can both import it, and it imports neither Qt nor
    `character_creator`. It builds each level with `DefaultChoices` and
    grants the levels through the engine's own `MulticlassBuilder.create()`
    at level 20 (a subclass on its class). `DefaultBuild.feature_grants()`
    and `features()` read the grants stamped with the entry's kind (CLASS or
    SUBCLASS), each with its level. Step 8 reads `DefaultBuild.sources`
    for the spells. `DefaultChoices` makes the Creator's picks as values:
    the first spell or enum member not yet used (class skills first), and
    the first class pick by name, its own required parameters made the
    same way. For a pick between classes (`A | B`) it takes the first,
    where the Creator leaves the field for the player to type. The
    Creator's `CHOICES` live above `content`, so the caller passes them in.
    `ui.py` still holds its own copy of these rules as widget
    expressions. Step 8 should make it read `DefaultChoices` instead, so
    the rule lives in one place.
  - *Declared picks.* Six parameters accept less than their annotation
    says, and the allowed values are checked only in code: Primal Lore,
    Blessings of Knowledge (2), Enchanting Conversationalist, Genie's
    Splendor and Otherworldly Glamour (skill pools), plus Arcane Warrior's
    ability. The helper's `_PICKS` names a valid pick for each, from the
    feature's own `SKILL_POOL`/`VALID_SKILLS` where it has one. It goes
    when Step 8 puts each pool in its annotation. The Creator's own default
    Arcane Warrior (Strength) is refused: DI-194.
  - *Counts.* 13 classes and 136 subclasses, all of which build. The class
    packages (`content/classes/<class>/`) define 962 feature classes; the
    shared modules beside them are out of scope. Of those 962, 880 are
    granted by exactly one class or subclass with the defaults (none by
    two), and 35 only by a choice: 30 options of a list pick (23 maneuvers
    and 7 arcane shots, read from the field's annotation and `CHOICES`) and
    5 picks between classes, listed in `CHOSEN` (Thaumaturge, the Cleric's
    Potent Spellcasting, Primal Strike, Horde Breaker, Multiattack
    Defense). The remaining 47 are known gaps: DI-190 (Psion, 26: no
    `CharacterClass` member, no entry), DI-191 (11 domain and oath spell
    features; the levels use `add_spell`), DI-192 (7 replaced or text-only)
    and DI-193 (3 public bases).
  - *Time.* All 149 builds take about 3 s, cached once per session in
    `tests/_class_features.py` (`default_builds()`).
  - *Descriptions test.* `test_improved_descriptions_render.py` now reads
    the default builds, `CHOSEN` and every Feature option in `CHOICES`;
    only species traits and the two background features are swept. Before
    and after: 1,281 and 1,237 features with an improved description, and
    13 fighting styles in both. The 44 dropped are all known gaps.
  - *Surprises.* `tests/_class_features.py` is new because a test may not
    import another test file (`test_test_layout`). A class pick defaults to
    the first by name every time, as in the Creator, so the Battle Master
    gets Ambush eleven times. A class's `features()` also hold the two
    features its builder grants at level 1 besides its levels (SpellSlots,
    MulticlassProficiencies). For the handouts: `CHOSEN` sits in tests,
    and a tool must not import tests. If the handouts need the pick
    alternatives, move `CHOSEN` into the helper. `discovery_sites` needed
    no change. Unrelated: the More Info goldens for arcanaloth and sphinx
    fail on HEAD since d8829799 (DI-195).

- **Step 7b (2026-12-23): the handouts read the catalog and the default builds.**
  - *What changed.* `tools/scrapers/generate_class_handouts.py` takes its
    classes and subclasses from `content.classes.catalog` (`CLASSES`,
    `subclasses_of`) and each section's features from
    `build_with_defaults`: every feature granted, once, at the level of its
    first grant. `_loose()`, `feature_module()`, the `getmembers` walk and
    the py_stem roster are gone. What no entry holds is one table,
    `SUBCLASS_TEXTS[class][subclass]` (display name, flavor file and its
    layout, summary, legacy flag), plus `CLASS_TEXT_FILES`; a catalog
    subclass with neither text nor a `LEFT_OUT` reason stops the run. The
    2024 and legacy sections share one `subclass_section()`. Picks the
    default build doesn't make are shown too: every option of the class's
    own lists (`Maneuver`, `ArcaneShotOption`, from the level field's
    annotation and `CHOICES`), and the other member of each `CHOSEN` pick,
    granted by that level with the pick made the other way. `Pick` and
    `CHOSEN` moved into `content/classes/default_builds.py`;
    `tests/_class_features.py` imports them from there. Not shown:
    `SpellSlots`, `MulticlassProficiencies` and the level-19 epic boon.
    Cards render against a stat block with the entry's own spellcasting
    ability from its build (None for non-casters, Wisdom for Mystic Arts),
    no longer the roster's. CS-037 closed.
  - *CS-038.* Obsolete: every feature is now a granted instance or made by
    `DefaultChoices`, so `_auto_fill_args`, `_instantiate_feature` and the
    Skill-permutation retry had no caller and are deleted. Closed as fixed.
  - *Counts.* Feature cards 901 before, 910 after; 135 subclass sections in
    both, same order. Gone, 18, all known gaps: DI-191 (11 domain and oath
    spell cards) and DI-192 (Expertise, Additional Known Forms, Epic Boon,
    Combat Superiority, Unarmored Defense, Paladin Fighting Style, Abjure
    Foes). New, 27, fixes: the 23 Battle Master maneuvers (in
    `fighter/maneuvers.py`, which the module walk never read), and 4 cards
    HEAD skipped because it couldn't guess their constructor arguments
    (Divine Order: Thaumaturge, Student of Arcana, Magical Mastery, Arcane
    Archer Lore). HEAD's 5 `[skip]` lines are now 0. About 20 cards
    changed text: they show the default build's picks (class skills, not
    a generic list; Djinni, not Dao), Paladin's Channel Divinity carries
    its Divine Sense extension as on the sheet, and a few moved within
    their level.
  - *Surprises.* `Subclass` is a `str` enum, so `ClericSubclass.SHADOW ==
    MonkSubclass.SHADOW`. Keyed flat, the Monk's text overwrote the
    Cleric's, so the table is keyed by class first. The Monk's 2014 Astral
    Self is in the catalog but was never in the handouts; it is in
    `LEFT_OUT` as reprinted by Warrior of the Mystic Arts. Whether that
    2014 subclass should exist at all is the house rule's call (CLAUDE.md).
    Three new issues from the diff: `CHOICES[Maneuver]` offers the nameless
    base `ManeuverWithSavingThrow` (DI-196, skipped by name in the tool), the
    Ambush maneuver is named "Ambush:" (DI-197), and level 19 grants the
    epic boon as a class feature while general feats go through the feat
    scope (DI-198, left out by type). One Primal Knowledge card still
    renders empty, as on HEAD.
