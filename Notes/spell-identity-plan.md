# Plan: a spell is its class

## How to use this document

A living plan, like
[getattr-cleanup-plan.md](getattr-cleanup-plan.md). Tick **Status** in the same change as the step it records,
write better solutions into **Revisions**, move answered **Open questions**
to **Decisions**, and log bugs found on the way with the `discovered-issues`
skill. Every step here must leave the character sheets byte for byte the
same. The build snapshots are the check.

## Goal

The user (2026-12-02): "I guess the problem stems from having both spell
enums (character_content/spells/SpellLists.py) and Spell classes. Is it
possible to only have spell classes maybe and skip the enums? The grouped
spells (Conjuration Level 2 spells for example) can maybe be an aggregation
of classes instead?"

**Principle.** A spell is its class: `Spells.Fireball`, the `ClassSpell`
subclass that already holds its rules. Code passes and stores the class.
A spell's name as text exists only at the boundaries: a saved fight, a
scraped record, what the UI shows, what a person types. There, one
function turns text into the class. A group of spells is a `SpellList`. It's
either a rule over what each class's own rules say ("level 1 Cleric
spells", "level 2 Conjuration spells") or a hand-picked set of classes
(Circle of the Land's arid spells). No file lists spell names a second
time.

## The problem today (2026-12-02)

One spell has four representations, and code converts between them all the
time:

| Representation | Example | Where |
|---|---|---|
| Its class | `Fireball` (`ClassSpell` subclass, with `rules: SpellRules`) | `character_content/spells/spell_classes/`, 662 classes; every spell has one, none is JSON-only |
| Enum members | `SorcererLevel3Spells.FIREBALL`, `WizardLevel3Spells.FIREBALL`, `EvocationLevel3Spells.FIREBALL` | `SpellLists.py`, generated, 2,852 lines: 156 enums with **2,278 members for 662 spells** (each spell about 3.4 times) |
| Its name as text | `"Fireball"` | `FeatureSpell.name: str`, `SpellGrant.name: str`, `SpellReplacement.old/new`, `Grants.add_spell(spell: str)`, `CombatEffect.spell`, two subclass tables typed `dict[int, str]` |
| An instance | `Fireball(ability, ruling, source)` | made from the name by `SpellFactory.create(name)` wherever a sheet or the fight needs the spell |

What that costs:

- **One spell, several identities.** `WizardLevel1Spells.DETECT_MAGIC` and
  `DivinationLevel1Spells.DETECT_MAGIC` are different objects. Fey Touched,
  typed by school (getattr-cleanup-plan R3), rejects the Wizard one,
  although it's the same spell. The Character Creator compares member
  *names* to avoid offering one spell twice, "because overlapping enums
  repeat the same spell under different enum classes" (`Ui.py`).
- **Types that say `str` while the values are enums.** `FeatureSpell.name:
  str` and `Grants.add_spell(spell: str)` take enum members, so readers
  probe or convert them (`getattr(x, "value", x)`, `_resolve_spell_enum`,
  `spell not in list(spells_map[...])`, getattr-cleanup-plan Phase 3).
- **The same facts kept twice.** The enums are generated from the classes'
  level, school and classes (`SpellGenerator.py`). A spell added or moved
  between lists needs a regeneration, or its enums disagree with its rules.
- **Groups as types grow combinatorially.** There are 120
  `<Class>SpellsUpTo<N>` type aliases in 16 files, plus
  `Level<N>Spells` unions. "Any Divination or Enchantment level 1 spell"
  is a new alias each time.
- **The school or class prefix is noise when only identity matters.** The
  Circle of the Land tables write `EvocationLevel0Spells.FIRE_BOLT` and
  `ConjurationLevel2Spells.MISTY_STEP`. The school is beside the point
  there; the table wants *that spell*.

What the enums do well, and what the replacement must keep:

1. **A typed choice.** 292 fields on the class-level builders
   (`spell_1: ClericLevel1Spells`) and the feats' parameters say which
   spells a pick may be. The Character Creator turns them into dropdowns
   (`EditorKind.ENUM`).
2. **Names checked at import.** `ClericLevel1Spells.BLES` fails at once,
   and pyright flags it.
3. **Plain text when printed.** A `StrEnum` formats as `"Fireball"`.
4. **Cheap to import.** 0.07 s for `SpellLists.py`, against 0.46 s for
   `SpellClasses` on a cold start, but only +0.05 s once a build is
   loaded, since a build already imports what the spell classes use.

## The concept

### 1. Identity: the class

```python
from character_content.spells import spell_classes as Spells

spell_1=Spells.HealingWord
FeatureSpell(Spells.MistyStep, ability)
```

- **`SpellClass = type[ClassSpell]`** is the type of "a spell" wherever
  code passes one.
- **References are qualified (`Spells.X`), not imported bare.** Five spell
  class names are also other classes' names: `Resistance` (a combat
  modifier), `Darkvision`, `SpiderClimb`, `WaterBreathing` (features and
  monster abilities) and `GiantInsect` (a monster). One import line per
  file also keeps the creator's code generation simple.
- **A misspelled spell still fails at import and in pyright**
  (`Spells.HealingWord` is an attribute of a module), so point 2 above is
  kept.
- **Renaming is a refactor, not a regeneration.** The class name is the
  identifier, so the IDE's rename finds every use. `rules.name` is what the
  sheet prints, and it can change on its own.

### 2. A spell and a character's spell

Nothing changes in how a character's copy works. The class is the spell. An
instance is that spell as one character has it: its casting ability, ruling
and grant label (`Fireball(ability, ruling, source)`, as
`SpellFactory.create` makes it today). The sheet and the fight call
`grant.spell(ability, ruling, source)` instead of
`SpellFactory.create(grant.name, ...)`.

### 3. Groups: `SpellList`

A `SpellList` is a set of spell classes, defined in one of two ways:

- **by a rule over their own rules:** which classes, levels and schools;
- **by naming them:** a hand-picked set.

```python
@attr.frozen
class SpellList:
    """Spells chosen by what their rules say (any of `classes`, any of
    `levels`, any of `schools`; an empty one doesn't restrict), or named
    one by one (`picks`). `|` joins two lists."""

    classes: frozenset[CharacterClass] = frozenset()
    levels: frozenset[int] = frozenset()
    schools: frozenset[School] = frozenset()
    picks: frozenset[SpellClass] = frozenset()
    label: str = ""  # "level 1 Cleric spell", for messages and the creator
    either: tuple["SpellList", ...] = ()  # a union: in any one of them

    def __contains__(self, spell: SpellClass) -> bool:
        """Read from the class's own rules: no registry needed."""

    def __iter__(self) -> Iterator[SpellClass]:
        """Every spell in it, by level then name, from the spell catalog."""

    def __or__(self, other: "SpellList") -> "SpellList": ...
    def __getitem__(self, level: int) -> "SpellList": ...   # CLERIC[1]
    def up_to(self, level: int) -> "SpellList": ...         # CLERIC.up_to(3)

    def check(self, spell: SpellClass, what: str) -> None:
        """ValueError: "Fey Touched: Wish isn't a level 1 Divination or
        Enchantment spell"."""
```

Named lists replace the 156 generated enums with a short, hand-written
module:

```python
# character_content/spells/lists.py (Q3)
CLERIC = SpellList.of_class(CharacterClass.CLERIC)
WIZARD = SpellList.of_class(CharacterClass.WIZARD)
...
CONJURATION = SpellList.of_school(School.CONJURATION)
...
ANY = SpellList()

CLERIC[1]                       # level 1 Cleric spells (ClericLevel1Spells)
CLERIC[0]                       # Cleric cantrips (ClericLevel0Spells)
CLERIC.up_to(3)                 # ClericSpellsUpTo3, levels 1 to 3
CONJURATION[2]                  # ConjurationLevel2Spells
DIVINATION[1] | ENCHANTMENT[1]  # Fey Touched's choice
ANY[3]                          # Level3Spells
```

Design points:

- **Membership needs no list.** `spell in CLERIC[1]` asks
  `CharacterClass.CLERIC in spell.rules.classes and spell.rules.level ==
  1`. A check made while a build loads therefore never builds the catalog.
- **One identity makes the overlap problem disappear.** Detect Magic is in
  `WIZARD[1]` and in `DIVINATION[1]` because its rules say both, and it's
  the same object in each. The creator can drop its member-name trick.
- **Lists can't drift from the rules.** Adding a class to a spell's
  `rules.classes` puts it on that list, with nothing to regenerate.
- **Hand-picked groups are plain data.** The Circle of the Land tables
  become `dict[DruidLandType, tuple[SpellClass, ...]]`, written as
  `(Spells.FireBolt, Spells.BurningHands, Spells.Blur)`. The Ebon Blade
  and Demon Hunter tables stop being `dict[int, str]`. A list made of
  picks is `SpellList(picks=...)` when something needs to check against
  it.

### 4. Choices: the type and the list together

A choice is a spell class, annotated with the list it must be in:

```python
SpellChoice = Annotated[SpellClass, ...]  # the list goes in the metadata

@attr.dataclass
class ClericLevel1(ClassBuilder.BaseClassLevel1):
    cantrip_1: Annotated[SpellClass, CLERIC[0]]
    spell_1: Annotated[SpellClass, CLERIC[1]]
    ...

class FeyTouched(_AbilityScoreFeat):
    def __init__(self, character_level: int, ability: Ability,
                 spell: Annotated[SpellClass, DIVINATION[1] | ENCHANTMENT[1]] | None = None):
        ...
```

- **pyright** sees `type[ClassSpell]`. It catches a string, an enum member
  or a feature passed where a spell goes. It doesn't check list
  membership; see the trade-off below.
- **The runtime check is generic, not written per field.** One
  `__attrs_post_init__` on the class-level builder base reads each field's
  `Annotated` list and calls `list.check(value, ...)`, so the 292 fields
  need nothing of their own. A feat's `__init__` calls `check` in one line,
  in place of today's hand-written `in list(A) + list(B)`.
- **The Character Creator** reads the same metadata
  (`typing.get_type_hints(..., include_extras=True)`). A new
  `EditorKind.SPELL` lists `iter(the_list)` by `rules.name`, shows the
  description from the class itself (not `SpellFactory.create(member.value)`),
  and writes `Spells.HealingWord`.

### 5. Grants and records hold classes

| Today | Then |
|---|---|
| `Grants.add_spell(spell: str, ...)` | `add_spell(spell: SpellClass, ...)` |
| `FeatureSpell(name: str, ...)` | `FeatureSpell(spell: SpellClass, ...)` |
| `SpellGrant.name: str` | `SpellGrant.spell: SpellClass`, sorted by `spell.rules.name` |
| `SpellReplacement(old: str, new: str)`; `replace_spells={A.X: B.Y}` (68 builds) | `SpellReplacement(old: SpellClass, new: SpellClass)`; `{Spells.HealingWord: Spells.Augury}` |
| `SpellFactory.create(name, ability, ruling)` | `grant.spell(ability, ruling, source)`; `SpellFactory` only turns text into a class at a boundary |

### 6. Boundaries keep text

| Boundary | Text to class | Class to text |
|---|---|---|
| A saved fight, a player log | `ClassSpell.named(text)` as it loads | `spell.rules.name` |
| A scraped record, the converter | the converter writes the class | (the record is text) |
| The sheet and the UI | (nothing) | `spell.rules.name` |
| `CombatEffect.spell` (shared with monster stat blocks; round-trips through a log dict) | stays text (Q5, revised) | stays text |
| What a person types (a scroll's spell, the creator's search) | `ClassSpell.named(text)`, which names the closest spells on a typo | |

### 7. Layering

`Model` may not import `CharacterContent` (`tests/codebase/test_layering.py`), and
`FeatureSpell`, `SpellGrant` and `Grants` are in `Model`. So the base types
move down, as `Feature` already sits in `engine/features/feature.py` with the
features in `CharacterContent`:

- **To `model/content/`:** `Spell`, `ClassSpell`, `SpellRules`, the
  `SpellFields` dataclasses, `School`, `SpellList` and `SpellClass`.
- **Stay in `character_content/spells/`:** the 662 spell classes, the
  named lists, `SpellFactory` and the converter.
- **One import to invert:** `Spell.py` imports
  `character_content.summons.spell_summons`. The summoning spells' classes
  (content) can override `summons()` instead, as features do.
- **The catalog (iterating every spell):** `ClassSpell.__init_subclass__`
  registers each class into a registry in `Model`, which content fills by
  being imported. The alternative is that iteration lives only in content.
  See Q2. Membership never needs it.

### 8. What goes away

- `SpellLists.py` (2,852 generated lines) and `SpellGenerator.py`.
- The 120 `SpellsUpTo<N>` aliases and the `Level<N>Spells` unions.
- `_resolve_spell_enum`, the `spells_map` membership checks, and the
  `enum_text` / `str(...)` calls on spell names (getattr-cleanup-plan R3).
- The creator's `SpellLists` special cases: `Registry`'s enum mapping, the
  `SpellDefinitions` aliases, `Ui`'s member-name deduplication and its
  enum-to-description lookup.
- DI-135 and getattr-cleanup-plan step 3.4. This plan does that step for
  every spell choice at once.

## Trade-offs

| | Enums today | Classes |
|---|---|---|
| A misspelled spell | import error, pyright | import error, pyright |
| A spell from the wrong list | pyright, at the call site | a `ValueError` when the build is constructed, naming the list. Every build is constructed by `tests/builds/test_all_builds.py` and the snapshot tests, so CI catches it, and the creator only offers valid picks |
| One spell on several lists | several members, compared by text | one object |
| A spell moved between lists | regenerate `SpellLists.py` | nothing |
| Reading a build | `ClericLevel1Spells.BLESS` says the list | `Spells.Bless`; the field it's passed to says the list |
| Import cost | 0.07 s | 0.46 s cold, +0.05 s inside a build |

The real loss is the static check of list membership. It's weaker today
than it looks: plain `str` parameters, `dict[int, str]` tables and
cross-enum identity already slip past pyright. A construction-time check
that every build runs is a fair price for one identity.

## Alternatives considered

- **A. One `SpellName` StrEnum (662 members), with lists as data.** This
  fixes the identity problem and keeps cheap, printable constants. But it
  is still a generated, parallel index of names, and every use still goes
  name → class. It's the fallback if classes as identity hit a wall
  (for example the layering move in §7).
- **B. Marker base classes per list** (`class Bless(ClassSpell,
  ClericLevel1, PaladinLevel1, Enchantment)`). Python has no intersection
  types, so "level 1 *and* Cleric" still needs a class per pair, which is
  the enums again as inheritance. It also writes `rules.classes` twice.
  Rejected.
- **C. `Literal["Bless", ...]` types per list.** Generated, huge, and still
  text. Rejected.
- **D. Keep the enums and fix the symptoms** (getattr-cleanup-plan R3 and
  step 3.4). That works for each case, but the four identities stay, and
  each new feat or list adds another conversion. Rejected as the end
  state; it's what happens meanwhile.

## Migration

Each step keeps the sheets identical. Verify every step with the build
snapshots (`tests/presentation/test_build_snapshots.py`), `tests/builds/test_all_builds.py`, the
creator's round trip (`tests/creator/test_roundtrip.py`) and the picker
goldens (`tests/combat/picker/test_picker_rows.py`).

1. **`SpellList` beside the enums.** Add the type and the named lists, with
   tests that each named list holds exactly its enum's spells
   (`set(CLERIC[1]) == {named(m) for m in ClericLevel1Spells}`), for all
   156. No caller changes. This proves the lists before anything depends
   on them.
2. **The layering move (§7),** if Q1 says so. The base classes go down to
   `model/content/` with re-exports left behind, so no caller changes.
3. **Grants accept classes.** `Grants.add_spell`, `FeatureSpell`,
   `SpellGrant` and `SpellReplacement` take `SpellClass | str` and convert
   text or an enum member to the class as it enters, so everything after
   them holds classes. The sheet and the fight make the instance from
   `grant.spell`.
4. **Choices.** `Annotated[SpellClass, LIST]` on the class-level builders
   and the feats, the generic check on the builder base, and
   `EditorKind.SPELL` in the creator. During this step a field takes the
   class or an enum member, converted as it enters.
5. **The codemod.** A one-off AST script in the scratchpad rewrites the
   2,682 `<Enum>.<MEMBER>` references (1,884 in `builds/`, 732 in
   `character_content/`, 66 in `tests/`) to `Spells.<ClassName>`, through
   `ClassSpell.named(member.value).__name__`, and the imports with them.
   The creator writes the new form. Hand-edit the 120 aliases and the
   tables. Sheets must stay byte-identical.
6. **Delete** the enums, the generator and the `| str` / enum-member
   acceptance from step 3. Text is accepted only at the boundaries in §6.

Steps 1 and 2 can land alone. Steps 3 to 6 change shared core files
(`engine/character/grants.py`, `engine/character/known_spells.py`, the builder base, the creator), so
they run one after another, not in parallel with other work on those files.

## Status

| Step | State |
|---|---|
| Concept (this document) | Drafted 2026-12-02 |
| 1 `SpellList` beside the enums | Done 2026-12-02: `SpellList.py` (now `engine/spells/spell_list.py`), `character_content/spells/lists.py`, `tests/content/spells/test_spell_list.py` (all 156 enums, the 10 `Level<N>Spells` unions and the 120 `SpellsUpTo<N>` aliases compared; the only differences are DI-136's 15 Dunamancy spells) |
| 2 Base classes to `model/content/` | Done 2026-12-02: the five modules moved, with re-export shims left at `character_content/spells/spell_factory/{Enums,Spell,ClassSpell,SpellFields}.py`, which step 5's codemod removes. Content installs the catalog (`install_catalog`). `Spell.summons()` is `[]` unless a class overrides it (the empty `SPELL_SUMMONS` table is gone). `CombatAdjustments.py` imports `School` plainly, which fixes two of DI-134's three layering failures. Build snapshots unchanged |
| 3 Grants hold classes | Done 2026-12-02, but for two readers in `combat/`: `SpellGrant.spell`, `FeatureSpell.spell`, `SpellReplacement.old/new` are `SpellClass`, converted from text or an enum member as they're made (`engine/character/known_spells.py`, `to_spell_class`); `.name` is `spell.rules.name`. `Grants.add_spell` / `add_cantrip` and `CharacterSources.add_spell` / `replace_spell(s)` take `SpellClass \| str`. The sheet makes each spell from `grant.spell`. Tests: `tests/model/test_spell_grants.py::TestGrantsHoldClasses`. Build snapshots unchanged. Finished 2026-12-04: `combat/PlayerCombatant.py` makes each spell from `grant.spell` (no `SpellFactory`, no swallowed `except Exception`), and `combat/WildShape.py` reads a spell's material from `ClassSpell.find(name).rules` |
| 4 Choices as `Annotated` | Done 2026-12-04. `SpellPick`, `SpellList.pick()`, `choice_list()` and the `SpellChoices` mixin in `engine/spells/spell_list.py` (with `to_spell_class`, moved there from `engine/character/known_spells.py`). `LevelFeatures` is a `SpellChoices`, so the 302 builder fields (`Annotated[SpellPick, Lists.CLERIC[1]]`, rewritten by a script from the enum and alias types) hold the checked class once a level is made. The feats and the one fighting style with a pick check it in `__init__` with `pick()`. The creator has `EditorKind.SPELL` and `SpellEditor`. Build snapshots, the creator round trip and the picker goldens unchanged; full suite fails only the known DI-131, DI-134, DI-137 and DI-138 |
| 5 Codemod | Done 2026-12-04. The AST script rewrote 2,675 `<Enum>.<MEMBER>` references to `Spells.<Class>` and added the import (Builds, CharacterContent, tests). Hand edits followed for what reads a spell as text or types it as an enum: the table annotations (Circle of the Land, Ebon Blade, Demon Hunter, Vestige domain spells), the feats' spell constants (the Adepts, Inscription Adept, the Dragonmarks, the `_SPELL` origin feats, Boon of Revelry), Fiendish Legacy, `replace_spells` (`dict[SpellPick, SpellPick]` on every builder) and `Scroll`, which takes a `SpellPick`. Each reader prints `rules.name`. Step 2's four shims are deleted and their importers read `model.content`. Unused `SpellLists` imports are pruned. Build snapshots, creator round trip and picker goldens unchanged; pyright clean but for three `combat/` errors this step doesn't touch |
| 6 Delete the enums | Done 2026-12-04. `SpellLists.py` and `SpellGenerator.py` are deleted, and so are the 120 `SpellsUpTo<N>` aliases (16 class files). `SpellPick` is `SpellClass` alone. `to_spell_class` became `require_spell_class`, which passes a class through and raises `TypeError` on text (naming `ClassSpell.named()`); `SpellGrant`, `FeatureSpell` and `SpellReplacement` use it, and `Grants` / `CharacterSources` take `SpellClass`. `SpellChoices` and `pick()` only check. Features handed a pick (Thaumaturge, Student of Arcana, Magical Mastery) and `Scroll` store it as given. Boon of Siberys's `SiberysDragonmarkSpell` StrEnum is gone: `SIBERYS_SUGGESTED_DRAGONMARKS` is keyed by class. Magic Connoisseur, which step 4 missed, picks from `MAGIC_INITIATE_LISTS[1]` / `[2]`. The creator lost `Registry.spell_enums`, the `SpellLists` import aliases, `EnumEditor`'s spell panel and the enum-member reading and dedup in `Ui.py`. Tests: the enum comparisons in `test_spell_list.py` became a Dunamancy check (DI-136 fixed); `test_spell_lists_invocations.py` checks each spell class's level and classes against the raw JSON, plus `Lists` spot checks; tests that passed names as text pass classes. Build snapshots, creator round trip and picker goldens unchanged; full suite fails only the known DI-131, DI-134, DI-137 and DI-138; pyright has no spell-type errors (3 known `combat/` errors outside tests) |

## Open questions

None open. Q1 to Q7 were decided on 2026-12-02 (below).

## Decisions

All taken as suggested by the user (2026-12-02: "Take your suggestions and
continue"), except where a revision says otherwise.

- **Q1. The spell base types move to `model/content/`.** Done in step 2:
  `Spell.py`, `ClassSpell.py` (with `SpellRules`, `RecordStamp`,
  `UnknownSpell`), `SpellFields.py`, `SpellEnums.py` (the old `Enums.py`:
  `School` and the other spell enums) and `SpellList.py` (with
  `SpellClass`), flat beside `Feature.py`.
- **Q2. The catalog stays in content and is installed into `Model`.** See
  the revision below: not a registry filled by `__init_subclass__`.
- **Q3. The named lists are `character_content/spells/lists.py`**, read as
  `Lists.CLERIC[1]`. It also has `BY_CLASS` and `BY_SCHOOL` maps for code
  that starts from the enum. (Taken when step 1 landed.)
- **Q4. Always qualified:** `Spells.Bless`, after `from
  character_content.spells import SpellClasses as Spells`.
- **Q5. `CombatEffect.spell` holds the class**, and its `to_dict` /
  `from_dict` write and read the name, as with `Dice`. *Revised 2026-12-04:
  it stays text.* See the revision "Q5: `CombatEffect.spell` stays the
  spell's name".
- **Q6. One class per spell name.** Already enforced:
  `SpellClasses/__init__.py` raises on two classes with one name.
- **Q7. No switch to turn the check off.** The list says what a pick may
  be (`ANY[1]`), and a house rule gets its own named list in the build.
- **`SpellClass = type[ClassSpell]`** lives in `engine/spells/spell_list.py`.

## Revisions

- **"Doesn't restrict" is `None`, not an empty set** (§3's sketch said an
  empty set doesn't restrict). Otherwise narrowing to nothing reads as
  everything: `CLERIC[1][2]` would hold every level 2 spell. Now each of
  `classes`, `levels`, `schools` and `picks` is `Optional[frozenset]`, and
  an empty one lets nothing in. This also makes `picks` combine with the
  rest: `arid[1]` is the arid picks of level 1.
- **A union sets only `either`.** `(A | B)[1]` narrows each part, giving
  `A[1] | B[1]`, so a union never carries its own filters.
- **`in` refuses text and enum members** with a `TypeError` that names
  `ClassSpell.named()`, instead of a quiet `False`. Pyright already flags
  them (`Operator "in" not supported`). The migration must convert
  before it asks.
- **`label` is optional.** `describe()` writes one from the fields ("level
  1-3 Druid spell", "Wizard cantrip", "one of: Burning Hands"), and
  `check()` puts the article in front ("isn't an Abjuration cantrip").
- **Q2: the catalog is installed, not self-registered** (step 2). A
  registry filled by `ClassSpell.__init_subclass__` would also hold every
  throwaway subclass the tests define (`tests/content/spells/test_classes.py` has
  several, some exec'd from strings), and the converter drops
  `SpellClasses` from `sys.modules` and imports it again, which would
  register each class a second time. So the catalog stays the explicit
  `SPELLS` lists that `SpellClasses/__init__.py` collects into `_BY_NAME`.
  `engine/spells/class_spell.py` has `install_catalog(fn)`, and
  `character_content/spells/spell_factory/__init__.py` installs a function
  that imports `SpellClasses` when first asked (as `_by_name()` did). Every
  spell class module imports that package, so the catalog is in place
  before any class exists. `Model` code that asks before content has
  loaded gets a `RuntimeError` naming the import, not an empty catalog.
- **Re-export shims for step 2, not an import rewrite.** About 65 files
  import the old paths, some of them the generated spell modules and the
  converter's template, and other sessions are editing some of them now.
  Step 5's codemod rewrites these imports when it rewrites the enum
  references in the same files. New code imports from `model.content`.
- **`UsageTag` and `FeatureTarget` moved to `engine/features/feature_tags.py`**
  (step 3). `engine/character/known_spells.py` now imports `ClassSpell`, which used them
  from `Feature.py`, and `Feature.py` imports `engine/character/known_spells.py`: a cycle.
  `Feature.py` re-exports both, so no caller changed.
- **`SpellGrant` keeps a `name` property** (`spell.rules.name`), so the
  sheet's and the fight's readers didn't change in step 3. It's derived
  text, one shape, and stays after step 6.
- **Summons: the spell's class says it.** `Spell.summons()` looked a
  spell up by name in `character_content/summons/spell_summons.py`'s
  `SPELL_SUMMONS`, which `Model` can't import. The table was still empty,
  so it's gone, and the summon plan's Phase 4 steps add a `summons()`
  override to each spell's class instead. The summon plan (3.2 and its
  changelog), phase-09 9.9 and missing-combat-effects §10 now say this.
- **Step 4: `SpellPick = SpellClass | str`, not `SpellClass`,** in the
  annotations (§4 wrote `Annotated[SpellClass, LIST]`). The builds still pass
  enum members until step 5, and pyright would flag every one of them. Step 6
  makes `SpellPick` the class alone, and pyright then finds anything still
  passing text.
- **The check is a mixin, `SpellChoices`, not code on the builder base.**
  `LevelFeatures` inherits it, and so does a nested choice class with a
  spell field (`DivineOrderThaumaturgeChoice.extra_cantrip`). A subclass
  with its own `__attrs_post_init__` calls `super()`. It converts each
  field to the class as well as checking it, so `add_features` and the
  features it builds get the class.
- **A feat checks with `LIST.pick(spell, "Fey Touched")`,** which converts
  and checks in one call, and keeps its list in a module or class constant
  that the annotation also names (`FEY_TOUCHED_SPELLS`, `FeyPact.VALID_CANTRIPS`).
  Where the list depends on another argument (Boon of Magic School Mastery's
  school, Magic Initiate's class), the annotation narrows by level only
  (`Lists.ANY[1]`) and `__init__` checks the rest.
- **A feature given a pick holds the class and prints `rules.name`.** Once
  the builders convert, an f-string of the pick prints the class's repr,
  which the sheet's HTML escaping turned into an empty string (Divine Order:
  Thaumaturge's "Extra cantrip | , from the Cleric spell list"). Fixed in
  Thaumaturge, Student of Arcana, Magical Mastery, Arcane Archer Lore, and
  every converted feat.
- **Two picks follow the rules text instead of the enum.** Arcane
  Undertaker's cantrip is "a Cleric or Wizard cantrip from the Necromancy
  school" (`SpellList(classes={CLERIC, WIZARD}, schools={NECROMANCY},
  levels={0})`, where the enum allowed every Necromancy cantrip), and Ritual
  Caster's spells must have the Ritual tag. No build uses either feat.
  `SpellList` has a `rituals` filter (added 2026-12-04, read from
  `rules.casting_time.ritual`), so Ritual Caster's annotation and check are
  one list, `Lists.RITUALS[1]`, and the creator offers only the 12 level 1
  rituals.
  Arcane Archer Lore's two cantrips are `SpellList.of_picks(Spells.Druidcraft,
  Spells.Prestidigitation)`.
- **The Wizard Savant lists are the Wizard spells of the school**
  (`Lists.WIZARD_<SCHOOL>`, fixed 2026-12-04, DI-140), as the rules say.
  They were school-wide at first because narrowing them rejected one
  build's picks, which changes its sheet. That build is an Example, so it
  got valid picks instead.
- **An unknown name in a pick raises `UnknownSpell` (a `LookupError`), not
  `ValueError`.** `tests/content/features/test_feats.py`'s off-list Magic Initiate cantrip is
  now a real Cleric cantrip ("Sacred Flame") rather than a made-up name.
- **The creator writes `Spells.<Class>` and reads either form.**
  `SpellEditor` lists `iter(list)` by name and level, shows
  `rules.description`, and maps an older `ClericLevel1Spells.BLESS`
  expression to `Spells.Bless` when a build loads. `replace_spells` uses
  `SpellEditor(Lists.ANY)`: 662 spells instead of the 2,278 enum members it
  listed. Default picks still avoid spells already used (`enum_used`) by
  both their class name and their enum member name until step 6.
- **Left for step 5, not choices:** fixed grants
  (`data.add_spell(ClericLevel1Spells.X)`, the Adept feats' `_SPELLS`,
  Fiendish Legacy, the Circle of the Land tables), `EpicBoon`'s
  `SiberysDragonmarkSpell` (a feat's own StrEnum of spell names), and the
  120 `SpellsUpTo<N>` aliases, which no annotation uses any more but
  `tests/content/spells/test_spell_list.py` still compares (step 6 deletes both).

- **Step 5: the catalog is installed by `character_content/spells/__init__.py`**
  (new), not by the `SpellFactory` package. The spell modules imported
  `SpellFactory`'s shims, which is what installed it; they now import
  `model.content`. Any content spell import (`SpellClasses`, `Lists`,
  `SpellFactory`) runs the package init first, so iterating a `Lists` list no
  longer needs `SpellFactory` imported beforehand.
- **Step 5 left the enums where a test is about them:** `tests/content/spells/test_spell_list.py`
  (lists against enums), `tests/content/spells/test_spell_lists_invocations.py` (enum spot
  checks) and `test_spell_grants.py`'s `TestGrantsHoldClasses` (a name, an enum
  member and the class are one spell). Step 6 deletes or rewrites them with
  the enums. The 120 `SpellsUpTo<N>` aliases also stay until then.
- **Two choices step 4 missed** are now picks too: Boon of Siberys
  (`SIBERYS_SPELLS`: Sorcerer spells of level 8 or lower, or the table's;
  its `SiberysDragonmarkSpell` StrEnum stays for the table's Dragonmark
  column) and Bard Lore's Magical Discoveries fields
  (`(Lists.CLERIC | Lists.DRUID | Lists.WIZARD).up_to(3)`), a multi-line,
  module-prefixed union the step 4 script didn't match.
- **The creator's grant seeding reads `Spells.<Class>`**
  (`Registry._spell_member_names`), so default picks still avoid the spells a
  class grants by itself.
- **A class printed by mistake doesn't fail; it renders as `<class ...>`**
  (or nothing, once escaped). Step 5 checked for it by rendering every feat
  and fighting style's descriptions and combat effects and searching the
  text, besides the snapshots.

- **Step 6: text fails loudly where it enters a grant, but not in a
  feature made by hand.** `SpellGrant` and friends raise `TypeError` on text.
  A feature constructed directly with a name (a test's
  `StudentOfArcana(skill, "Fire Bolt", ...)`) stores the text and only fails
  once its spells are granted. Pyright flags every such call, and that's how
  step 6 found the remaining ones (tests, and Magic Connoisseur's `str`
  parameters).
- **Step 6: `SpellPick` stays as a name** for `SpellClass` in choice
  annotations, rather than a rename across about 200 annotations. It says
  what the annotation is for.
- **Q5: `CombatEffect.spell` stays the spell's name** (`str | None`), a
  boundary like a monster's `MonsterCast.spell`. Tried on 2026-12-04 and
  undone before committing. `CombatEffect` is the one model that feature
  rows and monster stat blocks share, and holding the class hit two walls:
  - **The import cycle.** A spell's `combat_effects()` returns
    `CombatEffect`s, so `CombatEffect` can't import `ClassSpell`.
    `tests/codebase/test_layering.py` forbids hiding that with `if TYPE_CHECKING:`,
    and a pyright `Protocol` doesn't match a class object's `ClassVar rules`,
    or tell a class from an instance. What worked was a `NamedSpell` base
    (`SpellRules` plus the catalog) below both, with `ClassSpell.of()`
    narrowing back.
  - **Monster stat blocks** (`combat/monsters`, the creatures layer) may not
    import content, because content imports them for wild shapes. So the CR_0
    Dwarf Life Cleric's Bless row, whose badge links to the spell
    (`tests/combat/picker/test_monster_combat_effects.py`), can't write `Spells.Bless`.
    The catalog can't be relied on at their import either. Every way around
    it (a layering exception, matching a row to the ability's `casts` by
    name, two fields for one spell) is a new smell.

  The text is checked instead: `effects.py check`'s feature pass
  (the `combat-effects` skill) reports a use that casts a spell there isn't,
  and the fight finds the spell by name as it always has. Revisit if the
  monster catalog ever moves above content, or monster rows stop naming
  spells.

## Discovered issues

- **DI-136:** the school enums of `SpellLists.py` miss the 15 Dunamancy
  spells, because the generator groups by the school *text* with its note.
  `SpellList` has them. Fixed by step 6, which deleted the enums;
  `tests/content/spells/test_spell_list.py` checks each of the 15 is on its school's list.
- **DI-135** (feat spell choices typed `str`): fixed by steps 4 to 6. Magic
  Connoisseur was the last one.
- **DI-130 / DI-134** (fixed): `tests/codebase/test_layering.py` failed on
  HEAD. Step 2 fixed the `CombatAdjustments.py` part (it imported `School`
  from content behind `TYPE_CHECKING`). The `typing.cast` part
  (`cast(CharacterView, None)` in six tests) became a blank
  `Character(CharacterSources())` on 2026-12-04.
- **DI-140** (fixed): the Wizard Savant picks were checked against the
  whole school, not the Wizard spells of it. Alistair Formbend (an Example
  build) had three off-list picks: Regenerate (level 13), Animal Shapes (15)
  and Earthquake (17). They're now Reverse Gravity, Control Weather and True
  Polymorph, from the Wizard Transmutation list. True Polymorph is level 9,
  which level 17 opens.
- **DI-131, DI-137** (not this plan's): the combatant snapshots and
  `test_linked_badges.py` fail on the index tree without this plan's
  changes. They come from work in progress elsewhere.
