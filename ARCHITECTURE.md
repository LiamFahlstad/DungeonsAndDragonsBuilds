# Architecture

The repo is a D&D 5e (2024 rules) character engine that writes HTML character
sheets, with a combat simulator and a Character Creator GUI on top. Its
top-level folders are **layers**: each imports only the layers below it.
`tests/codebase/test_layering.py` enforces the order (`LAYER_ORDER`, `MAY_IMPORT`).
[Notes/done/folder-structure-plan.md](Notes/done/folder-structure-plan.md) records how the
layout came about and why.

## The layers, from the bottom up

| Folder | Holds | May import |
|---|---|---|
| `utils/` | Helpers that know no D&D: wording, strings, tables, Qt message filters. | nothing of ours |
| `rules/` | The rulebook as values: abilities, classes and subclass enums, species, damage, conditions, dice, numbers (`numbers.py`), slot tables, weapons, odds. | `utils` |
| `combat_effects/` | What a spell, a feature's use or a monster's ability does in a fight, as data (`CombatEffect`, areas, modifiers, triggers, gates). Read by content and the simulator; knows neither. | `rules`, `utils` |
| `engine/` | The character engine and the base types every piece of content is: `character/`, `ledger/`, `records/`, `features/` (`Feature`), `spells/`, `items/`, `creatures/` (stat-block types, monster abilities). Names no content. | the three layers above |
| `content/` | Every class, subclass, species, feat, background, spell, item and monster, grouped by the thing: `classes/<class>/` holds the class's levels, its features and its subclasses. `content/monsters/` is a layer of its own beside the rest of `content/` (neither imports the other). | `engine` and below |
| `building/` | What a build file uses: `CharacterBuilder`, starting equipment, item sheets. | `content` and below |
| `sheets/` | The HTML character sheets, feature and spell cards, stat blocks, compendiums. | `building` and below |
| `builds/` | Build files only: `characters/`, `examples/`, `test_characters/`, `generated/` (the Creator's output), `item_sheets/`. | `sheets` and below |
| `character_creator/` | The Character Creator GUI: it reads content and writes build files. | `builds` and below |
| `combat/` | The combat simulator, layered inside: `turns.py`, `logged_actions.py`, `statuses.py` (names), `logs/`, `lasting_effects/`, `arena/`, `encounters/`, `fight/` (with the Use / Cast `picker/`), `ui/` (the PyQt6 window). | `builds` and below; each part only the parts before it |
| `campaigns/` | The campaigns: `<campaign>/encounters.py` (party and encounters), `CHEATSHEET.md`, `maps/`, and the git-ignored `combat_logs/` and `player_logs/`. `campaigns/__init__.py` is the registry of them all. Nothing in `combat/` imports a campaign. | `combat/encounters/`, combat's names, and `builds` and below |
| `tools/` | Scripts run by hand: `monsters/` (generate, score, compare, scrape), `scrapers/`, `generate_features/`, `spell_class_converter.py`, `prepare_encounters.py`. Run each with `python -m tools.<...>` from the repo root. Nothing the apps run imports `tools`. | anything |
| `run_*.py` | The entry points. | anything |

Beside them: `tests/` mirrors the code at every depth (`tests/<path>/` tests
`<path>/`, `test_<module>.py` tests `<module>.py`),
`SourceTexts/` holds the rules texts the content was written from, and
`Notes/` the plans and the shared logs of issues and code smells.

Three rules keep the layers clean:

- **A base type lives in `engine/`, its instances in `content/`.** Every
  feature subclasses `engine.features.feature.Feature`, as every build
  subclasses `building.character_builder.CharacterBuilder`.
- **A class's modules never import its subclasses.** When a class needs to
  know about a subclass's feature, the feature tells it (an extension, or a
  value it grants that the class reads). `content/classes/catalog.py` is no
  class's module: it is the package's index, and imports every class and
  subclass module to list their entries.
- **A package's `__init__.py` holds only its docstring**, so importing one
  module never imports its whole package. The campaign registry is the one
  exception; the test lists today's other re-exports, and that list only
  shrinks.

## Where do I put...

- **A subclass:** its enum member in `rules/classes.py` (`<Class>Subclass`,
  or `<Class>Subclass2014`), and one module with its features and its level
  builders in `content/classes/<class>/subclasses/<class>_<name>.py` (2014:
  `subclasses_2014/`). The module ends with
  `SUBCLASS = class_builder.SubclassEntry(...)`: its enum member, class,
  args class and each level class by level. List the module in
  `SUBCLASSES` in `content/classes/catalog.py`, which
  `tests/content/classes/test_catalog.py` checks. An example build goes in
  `builds/examples/`. The `subclass-implementer` agent has the whole
  procedure.
- **A class:** `content/classes/<class>/<class>.py`, ending with
  `CLASS = class_builder.ClassEntry(...)` (its `CharacterClass` member,
  args class and level classes by level), listed in `CLASSES` in
  `content/classes/catalog.py`.
- **A spell:** its class in `content/spells/spell_classes/` (`cantrips.py`,
  `level1.py`, ...). Its rules name the classes that cast it, which puts it
  on their lists (`content/spells/lists.py`).
- **A feat:** its class in `content/feats/` (`origin_feats.py`,
  `general_feats.py`, `fighting_styles.py`, `epic_boons.py`), added to that
  module's list at the bottom (`ORIGIN_FEATS`, `GENERAL_FEATS`,
  `FIGHTING_STYLES`, `EPIC_BOONS`) in class-name order: the Character
  Creator offers what the list names. A maneuver goes in `MANEUVERS`
  (`content/classes/fighter/maneuvers.py`) the same way. A new kind of
  choice (a new base class a parameter is annotated with) gets its own list
  and an entry in `CHOICES` (`character_creator/registry.py`).
  `tests/character_creator/test_choices.py` names any left out.
- **A species:** one module in `content/species/`, its traits and its
  builder together, and the builder imported and added to `SPECIES` in
  `content/species/catalog.py`, which `tests/content/species/test_catalog.py`
  checks.
- **A monster:** a homebrew one in
  `content/monsters/cr_<x>/monsters_homebrew.py` (see the
  `monster-stat-blocks` skill), and its class added to that module's
  `MONSTERS` tuple. A new tier module goes in `TIERS` in
  `content/monsters/catalog.py`, which lists every stat block module. The
  official ones in `cr_<x>/monsters.py` are generated by
  `tools/monsters/generate_monsters.py`, `MONSTERS` included; never edit them.
- **A campaign:** a folder `campaigns/<campaign>/` with an `encounters.py`
  (format: [campaigns/ENCOUNTERS.md](campaigns/ENCOUNTERS.md)), and its
  `Campaign` added to `CAMPAIGNS` in `campaigns/__init__.py`.
- **A build:** `builds/characters/<file>.py`, a `CharacterBuilder`
  subclass ([builds/README.md](builds/README.md)), and its class in
  `builds/catalog.py`; or made in the Character Creator, which writes to
  `builds/generated/`.
- **A dev script:** `tools/`, run as `python -m tools.<...>`.
- **Something else:** the lowest layer whose names it needs. If it would
  need a layer above it, a name has to move down instead.
