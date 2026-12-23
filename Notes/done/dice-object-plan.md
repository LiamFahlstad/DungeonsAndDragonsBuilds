# Plan: a `Dice` object instead of dice text

## How to use this document

This is a living plan, like [explicit-attributes-plan.md](../active/explicit-attributes-plan.md).
Tick **Status** in the same change as the step it records. Write better
solutions into **Revisions**, move answered **Open questions** to
**Decisions**, and log bugs with the `discovered-issues` skill. Keep the
overhead low between edits by running only the test files a step lists.
Run the full suite (about 6 minutes) before ticking a step: a `Dice`
compared with text raises only in tests that run it. Step 3 ran only its
own files and left `auras.py` and three test files broken, which step 4
found.

## Goal

The user (2026-11-30): "I don't really like that dice is free text everywhere
"1d8", "2d6 +3" it leaves it all to the consumer. Instead, I would like to
wrap it into some object maybe "Dice(2d6, bonus=3)"."

**Principle.** Every amount the engine stores or computes with is a `Dice`
value. Text becomes a `Dice` once, where it enters:

| Boundary | Example |
|---|---|
| Content as written | `CombatDamage("2d6 + 3", DamageType.FIRE)`: the field turns it into `Dice` as the object is built |
| A fight log or JSON file | `from_dict` reads text, `to_dict` writes `str(dice)` |
| What the GM types | the combat UI's Damage box |
| Rules text | `monster_effect_text.py`, the monster stat-block parser, the scrapers |

Past those boundaries nobody splits on `"d"`, matches a dice regex or glues
`" + "` onto a string. A `Dice` turns back into text only for display, as
`str(dice)`.

**What this plan doesn't do:** rewrite the ~1,200 content call sites.
`"2d6 + 3"` written in a spell is readable, and it is already checked the
moment its object is built. The problem is consumers handling text, not
authors writing it (Decision D1).

## Inventory (2026-11-30)

### Fields that hold dice as `str`

| Where | Field | Uses |
|---|---|---|
| [combat_effects/combat_effect.py](../../combat_effects/combat_effect.py) | `CombatDamage.dice`, `.upcast`, `.cantrip` steps | ~1,200 calls in 78 files |
| same | `CombatHitPoints.dice`, `.upcast` | 67 in 34 files |
| same | `damage_reduction` (dice or `HALF_DAMAGE`) | a few |
| [combat_effects/modifiers.py](../../combat_effects/modifiers.py) | `D20Bonus.amount` (`"1d4"`, `"-1d4"`, `"+2"`), extra-damage amounts, `HitPointMaximum.amount`/`.upcast` | ~36 |
| [engine/features/feature.py](../../engine/features/feature.py) | `FeatureDice.progression` steps, `from_function` | 33 in 21 files |
| [combat/fight/monster_actions.py](../../combat/fight/monster_actions.py) | `DamageRoll.dice` | 41 in 18 files |
| [combat/fight/effect_options.py](../combat/fight/effect_options.py) | `HitPointGain.dice`, `.upcast` | a few |

### Helpers that each do dice arithmetic on text

| Helper | Does | Becomes |
|---|---|---|
| `CombatEffect.with_bonus`, `MonsterAbilities.dice_plus`, `CombatAdjustments._join` | the same "add a flat bonus", written three times | `dice + n` |
| `CombatAdjustments._split`, `_plus`, `_highest` | parse, add, maximise | `dice.bonus`, `+`, `.maximum` |
| `saves.with_dice` | add more dice for an upcast, special-casing `" + "` | `dice + more * n` |
| `effect_options._at_cantrip_level` | swap the first die with `DIE.sub` | `dice.with_first_die(step)` |
| `monster_actions.roll_dice`, `tidy_dice` | roll, and normalise the text | `.roll()`, `str()` |
| `MonkFeatures._rolls_of` | builds dice text | `Dice(n, die)` |
| `Weapon._average_roll`, `MonsterAbilities._format_dice_notation` | average and notation | `.average`, `.stat_block_average`, `str()` |
| regexes `DICE`, `_UPCAST_DICE`, `_UPCAST_DICE_OR_NUMBER`, `BONUS_AMOUNT`, `EXTRA_DAMAGE_AMOUNT`, `_AMOUNT`, `DIE` | each checks what "dice" means in its own place | one grammar, in `Dice.parse` |

### Three die enums that overlap

- `core.definitions.Die` (D1-D20, `average`, advantage averages): 7 uses.
- `engine.creatures.monster_abilities.DiceType` (D4-D20, `notation`,
  `average(count)`): 216 uses, mostly the stat blocks' `dice_count`,
  `dice_type` and `damage_bonus` fields.
- `rules.weapons.WeaponDamageRolls` (string values `"1d8"`, `"2d6"`; its
  `number_of_dice` and `die_size` are parsed from the string): 225 uses.

### Places that compare or test dice as text

13 lines in `model/`, `combat/`, `content/` and `sheets/`,
such as `roll.dice != "0"` ([weapon_rows.py:172](../combat/fight/weapon_rows.py#L172))
and `if gain.upcast`. These are the silent-failure risk: after the change,
`Dice == "0"` would just be `False`. See Risks.

### Not in scope

- **Prose stays prose:** feature descriptions, `improved_description`
  blocks, monster `description` sentences and the scraped spell JSON. They
  may format a `Dice` in an f-string, but nobody parses them back.
- **The stat-block fields:** `MeleeAttack` and its siblings already keep
  dice as a count, a die and a bonus, not as text (Decision D3).

## Design

### The value

`rules/dice.py` holds one attrs class. This is the form step 5 gives it;
steps 1-4 built a hand-written class with its own `__slots__`, freezing
and pickling, plus a free function `d()` and the aliases `Dice.flat` and
`Dice.ZERO`, which the user found overly complex (D10). Step 5 is done.

```python
@attr.frozen(init=False, repr=False)
class Dice:
    """An amount: groups of dice plus a flat bonus. "2d6 + 1d4 + 3" is
    terms ((2, D6), (1, D4)) with bonus 3; "5" is no terms and bonus 5."""

    terms: tuple[tuple[int, Die], ...]
    bonus: int

    def __init__(self, count: int = 0, die: Die | None = None, bonus: int = 0):
        self._set(() if die is None else ((count, die),), bonus)  # normalises,
        # then sets both fields with object.__setattr__
```

The fields are real attrs fields, so attrs writes the freezing, slots,
`__eq__`, `__hash__` and pickling. Only the constructor is written by
hand, so that code can say `Dice(2, Die.D6, bonus=3)`, close to the
user's first idea of `Dice(2d6, bonus=3)`. The arithmetic builds a value
from terms with a private `Dice._of(terms, bonus)`.

You build one in one of these ways, with one constructor and no aliases:

```python
CombatDamage("2d6 + 3", DamageType.FIRE)   # content: text, converted by the field
Dice(2, Die.D6, bonus=3)                   # code that computes the dice: 2d6 + 3
Dice(count, Die.D8) + modifier             # the same, adding as it goes
Dice(1, Die.D8) + Dice(1, Die.D6)          # more than one kind of die: 1d8 + 1d6
Dice(bonus=5)                              # "5"
Dice()                                     # "0": Green-Flame Blade's modifier-only damage
Dice.parse(text)                           # the boundaries, explicitly
Dice.coerce(value)                         # a Dice, text or an int: what a converter calls
```

The constructor doesn't take text. Text goes through `Dice.parse`, so
every place that reads text says so, and the constructor's types stay
plain.

**Rules for the value:**
- **Terms are normalised.** Groups with the same die and the same sign
  merge (`2d8 + 1d8` is `3d8`), and order is first seen. `2d4 - 1d4` stays
  two groups, because it rolls three dice and isn't `1d4`. The bonus is
  always one number, so `"2d4 + 4 + 10"` is `2d4 + 14` (Open question 2).
- **The dice are `Die`'s:** d1, d4, d6, d8, d10, d12 and d20. `parse`
  rejects any other die, such as `1d100` or `1d3`, and lists the known
  ones in the error. Nothing in the code rolls another die today. The only
  `1d100` is a Wild Magic table heading.
- **Text form.** `str()` gives exactly what the code writes today:
  `"2d6 + 3"`, `"1d8 - 1"`, `"2d6"`, `"5"`, `"0"`. Sheets, snapshots and
  logs don't change. `Dice.parse(str(d)) == d` for every value.
- **Parsing.** `parse` accepts spaces or none around a sign, and `−`/`–`
  as minus. It also accepts a leading sign (`"+5"`, `"-1d4"`), a bare die
  (`"d8"` is one d8) and `"0"`. It rejects `""`, because "no amount" is
  `None`. It raises `ValueError` with the text and an example.
  `signed` writes the sign every time (`"+5"`, `"+1d4"`), for the
  `D20Bonus` text that has one today.
- **Arithmetic** takes `Dice` or `int`: `+`, `-`, unary `-`, `* n`, and
  `with_first_die(step)`. `coerce` takes a `Dice`, text or an `int`.
  `coerce_optional` also turns `None` or `""` into `None`.
- **Negative dice.** Only Bane's `-1d4` needs them: a term may have a
  negative count, written `-Dice(1, D4)` (D6).
- **Rolling.** `roll(rng=random, critical=False)`. A critical hit doubles
  the dice, not the bonus. `roll` returns the raw total; rules such as
  "damage can't go below 0" stay with the code that applies damage.
- **Statistics.** `average` (exact, a float), `stat_block_average`
  (rounded down, as the 5e convention), `minimum`, `maximum`.
- **No truthiness.** `bool(dice)` raises `TypeError`, because `if
  upcast:` with a zero `Dice()` is a real trap. Code must say `dice is
  None`, `dice.is_zero` or `dice.is_flat`.
- **Equality.** Through step 4, `dice == "..."` raised too, as a guard
  that turned each of the 13 text comparisons into a loud test failure.
  With attrs' own `__eq__` (step 5), text is just unequal, like any other
  type: `Dice(bonus=5) != "5"` and `Dice(bonus=5) != 5` (D12).
- **Hashable and frozen**, so it works as an enum value, a dict key and
  inside frozen classes.
- **`repr`** stays `Dice('2d6 + 3')`, written by hand, rather than attrs'
  `Dice(terms=((2, <Die.D6: 6>),), bonus=3)`.

### The field that converts text

Content writes text, and the class that takes it holds a `Dice`. From
step 5 on, that's an attrs converter, the library's own feature for it:

```python
@attr.frozen
class CombatDamage:
    dice: Dice = attr.field(converter=Dice.coerce)
    damage_type: DamageType | None
    upcast: Dice | None = attr.field(default=None, converter=Dice.coerce_optional)
    cantrip: tuple[tuple[int, Dice], ...] = attr.field(default=(), converter=coerce_steps)
```

Pyright reads `__init__`'s parameter as the converter's input
(`Dice | str | int`) and the attribute as `Dice`. attrs is what the rest
of the repo uses (168 files import it). The combat-effect model in
`model/content/Combat*.py`, on stdlib dataclasses, is the exception, so
step 5 moved it to attrs. `replace()` and `fields()` on a model object
are `attr.evolve` and `attr.fields` (Risks: two kinds of record).

**What steps 2-4 used instead (replaced in step 5).** To keep the model
on stdlib dataclasses (D4), they used `Converted`, a hand-written
descriptor that converts on assignment, in classes made with
`converting_dataclass`, a wrapper around `dataclasses.dataclass`:

```python
@converting_dataclass(frozen=True)
class CombatDamage:
    dice: Converted[Dice | str, Dice] = Converted(Dice.coerce)
    damage_type: DamageType | None
    upcast: Converted[Dice | str | None, Dice | None] = Converted(Dice.coerce_optional, default=None)
    cantrip: Converted[tuple[tuple[int, Dice | str], ...], tuple[tuple[int, Dice], ...]] = Converted(coerce_steps, default=())
```

The user (2026-12-01) didn't like it: it is our own machinery for
something attrs already does, and the field types read twice (`In`,
`Out`). The rest of this section is why the wrapper existed.

**Why the wrapper.** Under a plain `@dataclass`, pyright counts any
`= Converted(...)` as a default. `CombatDamage` then fails with "Fields
without default values cannot appear after fields with default values",
because `damage_type` follows `dice`, and a missing `dice` goes unflagged.
`D20Bonus`, `ExtraDamageFrom`/`ExtraDamageOnHit` and `DamageRoll` have the
same shape. `converting_dataclass` is marked `@dataclass_transform`, with
`Converted` as a field specifier, so pyright reads a `Converted()`
without `default=` as required. At runtime it's the same class
`@dataclass` makes.

Checked with pyright 1.1.411 and Python 3.11 in `tests/rules/test_dice.py`'s
`_Damage`, plus a probe on 2026-11-30:
- `__init__` is `(dice: Dice | str, kind: str, upcast: Dice | str | None = None, cantrip: tuple[tuple[int, Dice | str], ...] = (), ...)`;
- the fields read back as `Dice`, `Dice | None` and
  `tuple[tuple[int, Dice], ...]`;
- pyright flags a `float` dice, a `float` cantrip step and a missing
  `dice`;
- at runtime, `replace()`, `fields()`, freezing, a missing required
  argument, hashing, equality and pickling all work.

Step 1 rejected attrs `field(converter=...)`: pyright handles it too, but
every `dataclasses.replace` and `fields` on those classes would have
become `attrs.evolve` and `attrs.fields`, mixing two libraries in one
model (D4). Step 5 avoids the mix by moving the whole model, not only
the classes with dice fields (D13).

### One die enum

`Dice` uses `core.definitions.Die`, which gains `notation` (done in
step 1).
- `Die` doesn't gain `average(count)`. `Die.average` is already a
  property (`rules/odds.py`), so one name can't be both. The
  three `DiceType.average(count)` callers (`MonsterAbilities.py:189, 226`,
  `generate_monster_cr_distributions.py:101`) become
  `Dice(count, die).average` in step 7.
- `DiceType` becomes `DiceType = Die`, so its 216 uses keep working. It
  also gains `D1`, which no stat block uses.
- `WeaponDamageRolls` keeps its member names, and each value becomes a
  `Dice` (`D8 = Dice(1, Die.D8)`). `number_of_dice` and `die_size` then
  read fields instead of splitting text.

## Steps

Run the steps one after another, never in parallel: steps 2-5 all go
through `CombatEffect.py` and `combat/fight/`. Each step is one commit that
leaves the tests and snapshots green. Look at any snapshot diff with the
`snapshot-diffs` skill. No step should change a sheet, so any change there
is a bug. The one exception is step 6's `d8` to `1d8` on five card tracks
(D14).

### 1. `Dice` and `Converted`

- Add `rules/dice.py` with `Dice`, `d()`, `parse`, `coerce`,
  `coerce_optional` and the `Converted` descriptor. Add `notation` and
  `average(count)` to `Die`.
- Add `tests/rules/test_dice.py` with:
  - a parse/str round-trip over every dice string in the repo today
    (collect them with a scratch script into a fixture list);
  - merging, `+`, `*`, negation and `with_first_die`;
  - rolls and critical rolls with a seeded RNG, averages, minimum and
    maximum;
  - parse errors, and the `bool` and `==` text errors;
  - `Converted` used in a frozen dataclass with `replace` and `fields`.
- Run pyright on the new test file to confirm the typing claims above.
- No callers yet. Agent: `character-engine-dev`.

### 2. The combat-effect model (the model side only)

Done 2026-11-30. What it did:
- `CombatDamage` (`dice`, `upcast`, `cantrip`) and `CombatHitPoints`
  (`dice`, `upcast`) use `Converted` in `converting_dataclass` classes. A
  `CombatHitPoints` with no dice (the user types the amount) holds `None`,
  and `""` is still accepted for it. The regex checks are gone. The
  cantrip check (one group of dice, no bonus, at `CANTRIP_LEVELS`) stays.
  Bare dice and missing spaces are now accepted (`"d6"`, `"1d6+3"`), and
  `str()` writes them one way.
- `to_dict`, the log encoder (`combat/EncounterLogs.py`) and the spell
  converter's `source_of` write `str(dice)`, and `from_dict` reads text.
  Old logs still load.
- `CombatAdjustments` uses `Dice`: `_split`, `_join` and `_plus` are gone,
  `_highest` is `Dice.flat(dice.maximum)`, and `AddHealing` adds with `+`.
- `effect_options` is the boundary. It turns `Dice` into the `DamageRoll`
  text, and `""` for no upcast, that the rows still carry. A cantrip's
  dice use the new `step_at(steps, level)` and `with_first_die`.
  `monster_actions.parse_action` does the same with `str()`.
- `with_bonus` stays in step 2: 11 content files call it, and
  `damage_reduction` (still text until step 3) takes its result. It
  computes with `Dice` and returns text.
- 25 test lines that compared `.dice` or `.upcast` with text now use
  `str(...)`. `test_every_field_survives_json` writes through the log's
  encoder instead of `dataclasses.asdict`. The `rules/dice.py` parser is
  registered in `tests/codebase/test_text_readers.py`, and the three deleted
  regexes are no longer listed.

Moved to step 4: `HitPointGain`, `saves.with_dice`, the `DIE` regex in
`effect_options`, and everything that holds a `DamageRoll` or a row's
`upcast`. They are the runtime: text from the rules-text reader
(`EffectText`) and from the GM, as well as the model, ends up there.
Converting them alone in step 2 would have meant `str()` and `parse()` at
every place a row is built or rolled.

### 3. Modifiers

Done 2026-11-30. What it did:
- `D20Bonus.amount`, `ExtraDamageFrom`/`ExtraDamageOnHit.amount` and
  `HitPointMaximum.amount`/`.upcast` use `Converted`, in
  `converting_dataclass` classes. The regexes `BONUS_AMOUNT`,
  `EXTRA_DAMAGE_AMOUNT` and `HIT_POINT_AMOUNT` are gone. The checks are now
  by value: extra damage and an upcast are at least 1 on every roll
  (`minimum >= 1`), and a Hit Point maximum's change is all up or all down,
  so its upcast goes the same way. Bare dice (`"d4"`) are accepted, as in
  step 2, and so is `"1d6 + 2"` extra damage.
- `modifier_to_dict` writes `str(amount)`, not `.signed`. Content writes
  Bless's `"1d4"` unsigned, and only Sacred Weapon wrote `"+2"`, so
  `str()` changes one picker snapshot entry (`"+2"` to `"2"`) where
  `.signed` would have changed every Bless. Where the amount is shown, it's
  `.signed`: the "not counted" note still reads "+2 if ...".
- What the modifiers hand the fight carries `Dice` too: `RollPlan.bonuses`
  and `HitPlan.extras` (a total rolled at the table is `Dice.flat`).
  `saves.roll_bonuses` and `roll_extra_damage` call `.roll()` and
  `.critical`. `bonus_reminder` and the dialog's notes use `.is_flat` and
  `.signed`, and the `signed()` text helper is gone. `rolled_modifiers`
  takes a `Callable[[Dice], int]`, which defaults to `Dice.roll`. The Hit
  Point maximum helpers read `.bonus` instead of `int()`.
- `damage_reduction` is `Dice | HalfDamage | None`, from the fight model
  down to the rows (`saves` row, `TriggerRow`), `trigger_prompt`,
  `row_notes` and `attacks.answered_reduction`. `HALF_DAMAGE` is
  `HalfDamage.HALF`, a plain `Enum` whose `str()` is `"half"` (Decision
  D7). `with_bonus` returns a `Dice`. `attacks.py` still rolls it with
  `roll_dice(str(dice))`, since tests monkeypatch `attacks.roll_dice`
  (step 4).
- `Converted` puts the class and field in a conversion error
  (`HitPointMaximum.amount: '2d0' has a d0; ...`). `Dice.critical` was
  added. The log encoder writes a plain `Enum` as its value.
- `tests/codebase/test_roll_sites.py` counts `roll` (`Dice.roll`) as a roller, so
  every new `.roll()` in `combat/` needs its `ROLL_SITES` entry.

### 4. The fight's runtime: rows, rolls and the combat UI

Done 2026-12-01. What it did:
- `DamageRoll.dice` is a `Converted` field, since tests and rules text
  build rows from text. `HitPointGain.dice`/`.upcast` are plain `Dice`
  fields, because one function builds them. A row's `upcast` is
  `tuple[Dice | None, ...]`, with `None` instead of `""`. The `str()`
  calls step 2 left in `_effect_amounts`, `_damage_roll` and
  `parse_action` are gone.
- `saves.with_dice` is gone. Its replacement is one method,
  `EffectOption.rolls_at(slot_level)` (each roll `+ more * levels_up`).
  `damage_at`, a monster's spell rows and a trigger's Hit Points use it,
  so the upcasting is done in one place. `_with_modifier` is `+` (and
  `Dice.flat` for the modifier alone), `_with_cantrip_level` is
  `with_first_die`, and `weapon_rows` uses `.is_zero` and `Dice + bonus`.
- Rolls are `.roll()`: the turn button's damage, a trigger's Hit Points and
  `answered_reduction`. `ROLL_SITES` lists `roll` in place of
  `roll_dice`. The tests that patched `roll_dice` patch `Dice.roll` now.
  They type their damage, so the reduction is the only `Dice` they roll,
  while patching `random.randint` (the draft's plan) would have faked the
  d20s too.
- `roll_dice`, `tidy_dice`, `DIE` and `dice_plus` are deleted. Rules
  text (`EffectText`, `monster_effect_text.py`) goes through `Dice.parse`.
  The 8 summon features that called `dice_plus` write
  `d(1, Die.D8) + modifier`.
- The Damage box stays text. What the GM types mixes dice with types
  ("8d6 fire + 1d4 co"), and `rolled_damage` is already the single place
  it's read. It now rolls each group of dice with `Dice.parse(...).roll()`.
  A die that doesn't exist (`1d3`) is an `AmountError`, which shows in the
  status line instead of crashing. The draft's "parse once on Apply, Dice
  behind it" would have meant a new parsed-damage type for no gain.
- `_format_dice_notation` moved to step 7 (then numbered 6): it's built
  on `DiceType`.
- The picker-rows snapshots didn't change. Their writer turns `upcast`
  into text (`""` for `None`).

### 5. Simplify `Dice`, and attrs converters instead of `Converted`

The user's review of `rules/dice.py` (2026-12-01): `Dice.ZERO = Dice()`
looks overly complex, `d(...)` looks weird (use the constructor, or
`Dice.coerce`, whichever fits best), `__slots__` is unclear, a class
with field annotations that isn't a dataclass looks weird, and they
don't like `converting_dataclass`.

Done 2026-12-01, with Open questions 4 and 5 taken as recommended (D12,
D13). What it did:

**5a. The `Dice` class.**
- `Dice` is `@attr.frozen(init=False, repr=False)` with the fields
  `terms` and `bonus` (the repo writes `import attr`, so it's `attr.`, not
  `attrs.`). attrs writes the freezing, slots, `__eq__`, `__hash__` and
  pickling. The hand-written `__init__` sets the two fields with
  `object.__setattr__`, attrs' documented way for a frozen class: pyright
  doesn't know attrs' `__attrs_init__` (probe, 2026-12-01).
- One constructor, `Dice(count, die, bonus=0)`; `Dice(2)` without a die
  is a `TypeError`. The arithmetic and `parse` build through
  `Dice._of(terms, bonus)`. `d`, `Dice.flat` and `Dice.ZERO` are gone:
  11 content calls, 5 lines in `combat/` and 3 in `CombatAdjustments`
  changed, plus the tests.
- `==` with text is `False`, as attrs makes it (D12). `bool()` still
  raises.

**5b. attrs converters.**
- The probe held: pyright reads an `attr.field(converter=Dice.coerce)`
  parameter as `Dice | str | int`, the attribute as `Dice`, and flags a
  missing `dice` and a `float`.
- All 58 classes in `model/content/Combat*.py` and `monster_actions.py`
  (`DamageRoll`, `MonsterAction`) are `@attr.frozen`. The 10 `Converted`
  fields are `attr.field(converter=...)`, and `__post_init__` is
  `__attrs_post_init__`. Inside those files every `replace` is
  `attr.evolve` and every `fields(x)` is `attr.fields(type(x))`.
- **Correction: pyright does not flag `dataclasses.replace` on an attrs
  instance.** It treats attrs classes as dataclass-like, so the plan's
  "let pyright list them" didn't work. The runtime does raise
  (`TypeError`). The call sites were found by running the full suite
  with a scratch pytest plugin that recorded every
  `dataclasses.replace`/`fields`/`asdict` on an attrs instance by caller
  (12 sites), plus a reading of the other 49 `replace(` lines outside the
  model. That reading found 9 the tests never reach, such as
  `modifiers._distance_asked` on Prone's `AttacksAgainst`. In all, 23
  lines in 12 files are `attr.evolve`. A file that also replaces its own
  dataclasses (`EffectOption`, `RollPlan`, `CustomEffect`, `Firing`, the
  arena's) keeps `dataclasses.replace` for those.
- The log encoder writes attrs instances field by field too
  (`_is_record`), after its `Dice` checks. `SpellClassConverter.source_of`
  reads either kind of class (`_fields_with_defaults`).
  `test_hit_triggers`' "every field written" log is the encoder's output
  instead of `dataclasses.asdict`.
- `Converted`, `converting_dataclass` and `_Missing` are deleted.
  `tests/rules/test_dice.py`'s `_Damage` is an attrs class, checked with
  `evolve`, `fields`, freezing, a missing argument, hashing and pickling.
- Lost: a conversion error no longer starts with the class and field
  (`HitPointMaximum.amount: '2d0' has a d0`), because attrs converters
  don't know them. The value checks in `__attrs_post_init__` still name
  their class, and the traceback shows the constructor call.
  `test_stat_changes` matches any `ValueError` now.
- Two tests that step 4 left reading `Dice` as text failed on a clean
  HEAD too (checked on a `git archive` of HEAD), and step 4's status
  missed them. Fixed here: `test_weapon_cantrips` (`.dice.endswith(...)`
  is `.dice.bonus ==`) and `test_uses_spent` (`str(roll.dice)`).

### 6. Feature dice tracks

Done 2026-12-02. What it did:
- `FeatureDice` is `@attr.frozen`, and `progression` has the converter
  `coerce_steps`, so content still writes `(5, "1d8")`. `at_level` and
  `at` return `Dice` (`at_level` through `step_at`), `steps()` gives
  `(levels, Dice)`, and `from_function`'s callable may return text or
  `Dice`. The card writes `str()` of each step.
- Only four files computed with the dice text. `MonkFeatures._rolls_of` and
  the `f"3d{die.split('d')[1]}"` in Elements and Mystic Brews are
  `MARTIAL_ARTS_DIE.at(character) * n`, simpler than the planned
  `Dice(n, die)`. The `with_bonus(TRACK.at(character), n)` calls in Monk,
  Mercy, Open Hand and Cleric are `+ n`. The other readers only print
  the dice in an f-string or hand them to `CombatDamage`/`CombatHitPoints`,
  which take a `Dice`, so they didn't change.
- **One deliberate sheet change (D14).** Five tracks wrote one die as a
  bare `"d8"`: Superiority Die, Arcane Shot Die, Despairing Strike Die and
  both Psionic Energy Dice. `str(Dice)` always writes the count, so their
  card tracks now read `1d8`, like Martial Arts' `1d6`. 5 builds' sheet
  hashes changed (level 3 page and full sheet), and the snapshot diff
  shows nothing else.
- 9 test lines that compared a track with text compare with `Dice` now
  (`Dice.parse(expected)`, so their `"d6"` expectations stay as written),
  and `test_feature_dice` reads `steps()` and `progression` through a
  `_text` helper.

### 7. Weapons and the die enums

Done 2026-12-02, in the main session (no agent). What it did:
- Each `WeaponDamageRolls` value is a `Dice` (`D8 = Dice(1, Die.D8)`,
  `D6x2 = Dice(2, Die.D6)`). `number_of_dice` and `die_size` are deleted
  rather than rewritten: `_average_roll` was their only caller, and it's
  `.value.average` now. No code looked a member up by its text value.
- `weapon_rows.weapon_rolls` adds the bonus to the `Dice` and tells an
  Unarmed Strike by `is WeaponDamageRolls.D1`, so `_FLAT_ONE = "1d1"` and
  its `Dice.parse` are gone. Cleave's damage is `.value + bonus` instead
  of `with_bonus(text, bonus)`. `WeaponBonuses.damage_dice` breaks a tie
  between two dice of one source by average instead of by text (`Dice`
  has no order). The f-strings that print `.value` (the weapon card,
  `ExtraDamage.format_damage`, `PlayerCombatant`) print the same text.
- `DiceType = Die`. `Die` also has `D1`, which no stat block uses.
  `_format_dice_notation` and `MeleeAttack`'s copy of it are one
  `_stat_block_damage(count, die, bonus)`, which writes `"7 (1d10 + 2)"`
  from `Dice(...).stat_block_average` and `str()`. A scratch check
  that built all 554 monsters found their 70 distinct damage entries the
  same as the old formula's. `generate_monster_cr_distributions` reads
  `Dice(...).average`.
- One test fake (`test_combat_ui_effect_options._weapon`) handed the
  weapon's die as text; it hands `WeaponDamageRolls(Dice.parse(die))`.

### 8. Docs

Done 2026-12-02. No new guard test (D8). The grep for `split("d")`,
`"d" in` and `"d" not in` outside `rules/dice.py` and `tools/scrapers/` finds
nothing. The `combat-effects` skill's "Where they live" says dice may be
written as text and computed dice are `Dice(count, die)` with `+`, and
`CLAUDE.md`'s Project rules say amounts are `Dice`.

### 9. Audit of what's left

Done 2026-12-03, in the main session, at the user's request: "Go through
and double check dice handling throughout the code base and try to clean
it up to be proper."

**How it was checked.** Greps for dice regexes (`\d+d\d+`), f-strings
that build dice (`{n}d6`, `{dice} + {mod}`), `Dice.parse`, `Dice.coerce`,
`str(...)` of an amount, `str`-typed fields named like dice, hand-rolled
`randint` and hand-written averages, outside `tools/scrapers/`, `SourceTexts/`
and `tests/`. Then an AST scan (a scratch script, not kept) of every call
to a dice-taking constructor (`CombatDamage`, `CombatHitPoints`,
`HitPointMaximum`, `D20Bonus`, `ExtraDamage*`, `DamageRoll`, `AddDamage`,
`AddHealing`, a `damage_reduction=`) and every `FeatureDice.from_function`
lambda, flagging an argument that is an f-string, `str(...)`, text glued
with `+`, or a local bound to one of those. After the fixes below it finds
nothing.

**The pattern it found: computed amounts written out as text.** Code
worked out a number or dice, wrote them as text, and the field's converter
parsed them straight back. D1 lets content *write* dice as text; it never
meant code that *computes* them. One of these was a real bug:
`CombatDamage(f"2d10 + {wisdom}", ...)` (Discipline's Channel Divinity)
raised `ValueError` for a negative Wisdom modifier, because
`"2d10 + -1"` doesn't parse. `Dice(2, Die.D10) + wisdom` is `2d10 - 1`.

Fixed (no sheet or picker snapshot changed):
- `with_bonus` is deleted, as the inventory planned. Its 4 callers
  (Second Wind, Deflect Attacks, Stone's Endurance, Divine Fury) write
  `Dice(1, Die.D10) + n`, and so do the `combat-effects` skill's examples.
- 15 call sites build a `Dice` instead of text: `Dice(count, Die.D12)` for
  `f"{count}d12"` (Warrior of the Gods, Healing Light, Berserker's
  Frenzy, Sea's Wrath, Sneak Attack's track), `Dice(2, Die.D10) + n` for
  `f"2d10 + {n}"` (Discipline, Radiance of the Dawn), and
  `Dice(bonus=n)` for `str(n)` (the Orc's Adrenaline Rush, Celestial
  Resilience, Dark One's Blessing, Necromancer's Undead Thralls, Graze,
  `AddDamage`).
- `rules.numbers.psionic_energy_dice` returns a `Die`, not `"d8"`. Psi
  Warrior and Soulknife build their tracks with `Dice(1, die)` and print
  `{die.notation}` and `{Dice(1, die) + modifier}`, so a negative
  Intelligence reads `1d8 - 1`, not `1d8 + -1`.
- `falling_dice` returns `Dice | None` instead of `"3d6"` or `""`.
- `CharacterClass.hit_die` is a `Die` (an int enum, so the Hit Point sums
  still work), and the sheet's hit dice are `Dice(count, die)` instead of
  `f"{count}d{die}"`.
- `HalfDamage`'s docstring no longer says a `Dice` compared with text
  raises (D12).

Checked and left as they are:
- **Boundaries the plan already names:** the rules-text readers in
  `effect_options.py` and `monster_effect_text.py`, the GM's Damage box
  (`saves.rolled_damage` and its `_DICE` regex; `use_cast/form.py`'s
  `DICELESS`), and the rows writing their dice into that box
  (`saves.py:375`, `trigger_prompt._own_roll`).
- **d20 tests** (`randint(1, 20)` in the combat UI and `saves.py`) and the
  recharge `randint(1, 6)` aren't amounts, and `test_roll_sites` already
  lists them.
- **`utils/damage_calculator.calculate_average_damage`** takes a die, a
  count and a bonus, but it averages each die with advantage, which `Dice`
  doesn't do, and only its own `__main__` report calls it.
- **`hp_formula`** ("5 + five times your Ranger level (3 d8 Hit Dice)")
  is prose shown on a stat block, not an amount anything rolls.
- **`compress_level_progression`** groups any values by their `str()`.

Then, on the user's yes to Open question 6 (D15, DI-139): 15
descriptions printed an amount as `f"{dice} + {modifier}"` or
`f"1d8 + {modifier}"`, with an ability modifier that can be 0 or
negative, so a sheet could read `1d8 + -1` or `2d6 + 0`. They print
`{Dice(1, Die.D8) + modifier}` (or `{dice + modifier}`) now, which reads
`1d8 - 1` and `2d6`. They are: Divine Spark's "Right now"
(`ClericFeatures.py:218`), Starry Form (`DruidStarsFeatures.py:214-215`),
Stone's Endurance's text (`GoliathFeatures.py:250`), Shifter
(`ShifterFeatures.py:152`), Battle Smith (`ArtificerBattleSmithFeatures.py:168, 221, 241`),
Reanimator (`:269`), Vestige (`WarlockVestigeFeatures.py:239`), Peace,
Echo Knight, The Undying, a Primal Companion's Beast's Strike text, and
Encourage Ally (`GeneralFeats.py:2378`). Lines whose bonus can't be
below 1 (a level, the Proficiency Bonus, `max(1, ...)`) already read
correctly and stay as written. No sheet snapshot changed: no example
build has a modifier below 1 on those lines, and a positive one prints
as before.

## Status

- [x] 1. `Dice` and `Converted`, with tests (2026-11-30): `rules/dice.py`,
  `Die.notation`, `tests/rules/test_dice.py` (491 tests, with the 425 dice
  texts in `tests/dice_strings.txt`), and pyright clean on all three files
- [x] 2. The combat-effect model (2026-11-30): model side only, with the
  runtime moved to step 4. 2,500 tests in the step's files pass, the
  `combat-effects` check is OK, the sheet snapshots are unchanged, and
  pyright shows no new errors. Failures that were already there on a clean
  HEAD: DI-127 (Armor of Agathys, 2 tests) and DI-131 (11 combatant
  snapshots)
- [x] 3. Modifiers (2026-11-30): with `damage_reduction` taken all the way
  to the rows. 2,500+ tests in the step's and the touched files pass, the
  `combat-effects` check is OK, the sheet snapshots are unchanged, one
  picker-rows entry changed on purpose (Sacred Weapon's `"+2"` is `"2"`),
  and pyright shows no errors in the changed source files. Failing on a
  clean HEAD as well: DI-127 (2 tests) and DI-131 (11 combatant snapshots).
  DI-132 (`test_combat_modifiers` couldn't import `save_plan`) was fixed
  on the way
- [x] 4. The fight's runtime: rows, rolls and the combat UI (2026-12-01):
  the full suite has 12,941 passing. The 17 failures are all known and
  were already there on HEAD: DI-127 (3), DI-130 (3, `test_layering`)
  and DI-131 (11 combatant snapshots). The `combat-ui-explore` sweep of
  `ashelm_church` found 0 problems, pyright shows no errors in the changed
  source files, and the picker-rows and sheet snapshots are unchanged.
  Step 3 had missed some things, fixed here: `auras._value` still read an
  amount as text, step 3 had pushed `modifiers.py` one line over its cap,
  and `test_auras`, `test_arena_cover` and `test_concentration_effects`
  still compared amounts with text. Four test expectations now read
  merged bonuses (D9): False Life's `"2d4 + 14"`, Disciple of Life's Cure
  Wounds' `"6d8 + 5"`, and Armor of Agathys's `"15"` (twice)
- [x] 5. Simplify `Dice` (5a) and attrs converters instead of
  `Converted` (5b), from the user's review (2026-12-01): the full suite
  has 12,941 passing. The 17 failures are the known ones, also failing on
  HEAD: DI-127 (3), DI-130 (3, `test_layering`) and DI-131 (11 combatant
  snapshots). The sheet and picker-rows snapshots are unchanged, the
  `combat-effects` check is OK, and pyright shows no errors in the changed
  source files. `modifiers.py`'s line cap went from 1112 to 1115 for the
  `attr` import
- [x] 6. Feature dice tracks (2026-12-02): the full suite has 12,941
  passing. The 17 failures are the known ones from step 5: DI-127 (3),
  DI-130 (3, `test_layering`) and DI-131 (11 combatant snapshots, whose
  diffs are still only the missing features). 5 sheet hashes changed on
  purpose (D14), and pyright shows no errors in the changed source files
- [x] 7. Weapons and the die enums (2026-12-02): the full suite has 12,941
  passing. The 17 failures are the known ones from step 6: DI-127 (3),
  DI-130 (3, `test_layering`, none naming a changed file) and DI-131 (11
  combatant snapshots). The sheet and picker-rows snapshots are unchanged,
  all 554 monsters' stat-block damage text is the same, and pyright shows
  no errors in the changed files
- [x] 8. Skill and CLAUDE.md lines (2026-12-02), with step 7's suite run.
  The plan is done
- [x] 9. Audit of what's left (2026-12-03): `with_bonus` deleted, 15
  computed-text call sites, Psionic Energy Dice, falling damage and hit
  dice hold `Dice`/`Die`. Pyright shows no errors in the 24 changed source
  files, the `combat-effects` check is OK, and the sheet and picker-rows
  snapshots are unchanged. The tests of the touched features pass (2,853
  passed, 2 xfailed, plus 544 for the `with_bonus` callers). The full
  suite wasn't run. Then the 15 "+ -1" descriptions (D15): the sheet
  snapshots are unchanged, and 1,226 tests of those features and the
  picker rows pass. The one failure is DI-134 (`test_no_cast`, six test
  files that use `typing.cast`), already failing on HEAD

## Risks

- **Silent text comparisons.** `dice == "0"` and `if upcast:` would just
  give the wrong answer. `__bool__` raises, and through step 4 so did
  `__eq__` with a string, which turned them into test failures. Since step
  5 dropped the `__eq__` guard (D12), a text comparison is a silent
  `False` again (an `assert ==` still fails, a `!=` or an `if` doesn't),
  so grep `.dice ==`, `.dice !=`, `"d" in` and
  `if .*\.(dice|upcast|amount)` before each step, and lean on pyright's
  field types.
- **Text drift on screen.** Merged bonuses (`"2d4 + 14"`) change the picker's
  row text, though not the sheets. Update the affected `test_picker_rows`
  expectations in the same commit, and say why in it.
- **Logs.** Anything that reaches `json.dumps` without going through
  `to_dict` or the log encoder fails loudly (a `Dice` isn't JSON). That's
  the wanted behaviour. As a dataclass, `dataclasses.asdict` and the
  encoder's generic dataclass branch silently wrote
  `{"terms": [[2, 8]], "bonus": 4}`, which `from_dict` can't read (found
  in step 2). From step 5, `Dice` is an attrs class, and so is the model,
  so `attrs.asdict` or a generic attrs branch would open it the same way.
  The encoder must check `Dice` before any generic branch (it does at
  `EncounterLogs.py:97, 113`), and nothing should call `attrs.asdict` on
  the model. `test_log_files` and `test_every_field_survives_json` cover
  the round trip.
- **Line caps.** `tests/codebase/test_combat_ui_structure.py` caps the long
  modules (`effect_options.py` at 1941 lines). Put new helpers in
  `rules/dice.py`, as step 2 did with `step_at`, not in the long module.
- **Text in a mixed collection.** Through step 4, `==` with text raised,
  so `"2d6" in (dice, ...)`, a text lookup in a dict keyed by `Dice`, and
  an enum lookup by text value raised too. Since step 5 (D12) they just
  find nothing. Grep for `in` tests and `WeaponDamageRolls(` in steps 6
  and 7. A `StrEnum` is text too,
  so a field that holds a `Dice` or a marker needs a marker that isn't a
  `str` (D7).
- **Two kinds of record (since step 5b).** The combat model is attrs and
  the fight's rows and plans (`EffectOption`, `RollPlan`, `CustomEffect`,
  `Firing`, ...) are dataclasses, and each takes its own `replace`:
  `attr.evolve` or `dataclasses.replace`. Pyright doesn't catch the wrong
  one (it treats both as dataclass-like); the runtime does, with a
  `TypeError`, but only where a test reaches. When code replaces a model
  object (an effect, a modifier, a trigger, a `DamageRoll`), use
  `attr.evolve`. The same goes for step 6's `FeatureDice` once it moves.
- **`repr` changes.** A dataclass holding a `Dice` now shows
  `dice=Dice('2d6')` where it showed `dice='2d6'`. Look for reprs in test
  expectations and in any text a sheet shows.

## Open questions

1. (Answered: D6.)
2. (Answered: D9.)
3. (Answered 2026-12-02: the user said to continue with the plan, so
   it does steps 6 and 7.)
4. (Answered: D12.)
5. (Answered: D13.)
6. (Answered: D15.)

## Decisions

- **D1 (2026-11-30): content may keep writing dice as text.** The field
  converts it to `Dice` as the object is built, and only consumers are
  migrated. No codemod over the ~1,200 call sites. The first draft of
  this plan had one (step 3, plus removing the bridge); it was dropped as
  the largest and riskiest step for the least gain.
- **D2: our own small type, not the `d20` package.** The code needs
  arithmetic, merging, `with_first_die` and an exact text form for the
  snapshots, more than a dice-expression language.
- **D3: the stat-block fields stay.** `dice_count`, `dice_type` and
  `damage_bonus` on `MeleeAttack` and its siblings are already
  structured. `DiceType` just becomes an alias of `Die`.
- **D4 (superseded by D11): a descriptor, not attrs converters.** It kept
  the effect classes
  plain dataclasses, so `replace()` and `fields()` keep working, and
  pyright reads it correctly (probe, 2026-11-30), given D5.
- **D5 (2026-11-30, superseded by D11): `converting_dataclass` makes
  classes with `Converted` fields.** Without it, pyright sees a required `Converted` field as
  defaulted (see "The field that converts text"). The alternatives were a
  `# pyright: ignore` on the field after each such field, which also hides
  a missing `dice`, or reordering fields, which breaks the content's
  positional `CombatDamage("2d6", DamageType.FIRE)`.
- **D6 (2026-11-30, step 3): negative dice are a negative count.** Bane's
  `-1d4` is `-d(1, D4)` (`-Dice(1, D4)` from step 5), so `D20Bonus`
  stays one field. It was Open
  question 1, and step 3 built on it.
- **D7 (2026-11-30, step 3): `HALF_DAMAGE` is a plain `Enum` member,** not
  the text `"half"` the first draft kept (`Dice | Literal["half"]`). A
  `Dice` compared with text raises, so `reduction == HALF_DAMAGE` would
  have raised for every dice reduction (Deflect Attacks). A `StrEnum`
  would too. Its `str()` is `"half"`, so logs, notes and `to_dict` read
  the same, and old logs' `"half"` reads back as it.
- **D8 (2026-12-01, step 4 review): no dice guard test.** The draft's step
  7 test (no `str` dice fields, no `split("d")`, no dice regex outside a
  few modules) mostly duplicated `tests/codebase/test_text_readers.py`, which
  already lists every regex in the app's code, and pyright, which reads
  the typed fields. One more scanning test would be more machinery to
  keep up for little gain.
- **D9 (2026-12-01, step 4): merged bonuses are fine.** Open question 2.
  A row upcast or given a modifier shows `"2d4 + 14"`, not
  `"2d4 + 4 + 10"`. No picker snapshot changed, because the snapshots
  show each row at its own level.
- **D10 (2026-12-01, the user's review of `rules/dice.py`): a simpler
  `Dice`.** One constructor, `Dice(count, die, bonus=0)`, with `Dice()`
  for zero and `Dice(bonus=n)` for a flat amount, so no `d()`,
  `Dice.flat` or `Dice.ZERO`. `Dice` is an attrs class with real fields
  instead of a hand-written one with `__slots__` and its own freezing.
  Step 5a does it.
- **D11 (2026-12-01, the same review): no `converting_dataclass` or
  `Converted`.** The user doesn't like them. Step 5b replaces them with
  attrs converters (D13).
- **D12 (2026-12-01, step 5a): `==` with text is `False`.** Open question
  4, taken as recommended. The migration guard (`dice == "2d6"` raising)
  went with the hand-written `__eq__`, so attrs writes `__eq__` and
  `__hash__`. `bool()` still raises. The guard's last catches were two
  tests step 4 left behind (step 5's record).
- **D13 (2026-12-01, step 5b): attrs converters, the whole combat model on
  attrs.** Open question 5, option (a), taken as recommended. The
  alternatives were content writing `Dice` itself (`CombatDamage(Dice.parse
  ("2d6 + 3"), ...)`, reversing D1 with a codemod over ~1,300 call sites)
  and converting in `__post_init__` (pyright would read the field as
  `Dice | str`). Supersedes D4 and D5.
- **D14 (2026-12-02, step 6, the user): a single die reads `1d8` on the
  cards.** The five tracks written `"d8"` print the count, like every
  other track. The alternatives were a display flag on `FeatureDice` to
  keep `"d8"`, or writing every one-die step as `"d8"` (which would change
  Martial Arts, Bardic Inspiration and the rest). It is the only sheet
  change in steps 1-6.
- **D15 (2026-12-03, step 9, the user): descriptions print computed
  amounts as `Dice`.** Open question 6, taken as recommended. A "Right
  now" line writes `{Dice(1, Die.D8) + modifier}`, not
  `1d8 + {modifier}`, so a low modifier reads `1d8 - 1` and `1d8`. This
  is allowed to change sheets, though no current build's did.

## Revisions

- 2026-11-30: rewrote the first draft. Dropped the codemod and the
  stat-block migration, added the `Converted` descriptor, the no-truthiness
  and no-text-equality rules with their risk, a test list per step, and
  this document's Decisions.
- 2026-11-30, step 1: the first probe's "required arguments all work"
  held at runtime only. Pyright read `dice` as defaulted and rejected
  `CombatDamage`'s field order, so `converting_dataclass` was added (D5)
  and steps 2 and 3 now use it. `Die.average(count)` was dropped, because
  it collides with the `Die.average` property, and its three callers move
  to `d(count, die).average` in step 6. Merging is per die and sign, since
  `2d4 - 1d4` isn't `1d4`. Added `signed` for `D20Bonus`'s `"+5"`, so
  step 3 keeps its text, and `dice_count`. Two more risks: text in mixed
  collections, and `repr`.
- 2026-11-30, step 2: step 2 now covers the model side only. The runtime
  (`DamageRoll`, `HitPointGain`, a row's upcast, `with_dice`) moved to
  step 4, because rows also carry text from `EffectText` and from the GM,
  and converting them alone would have scattered conversions everywhere
  a row is built. `Dice` stopped being a dataclass, so `asdict` keeps it
  whole and JSON refuses it (see Risks, Logs). `with_bonus` stays until
  step 3 makes `damage_reduction` a `Dice`. `step_at` was added to
  `rules/dice.py`. `amounts.py`, the GM's totals parser, stays as it is:
  it reads typed totals and refuses dice, so it isn't a dice reader.
- 2026-11-30, step 3: three corrections to the step as drafted. The
  inventory had missed `HitPointMaximum` (amount, upcast, its own regex
  and a `"d" not in` check), so step 3 took it. `D20Bonus` writing
  `.signed` would have changed Bless's `"1d4"` in every log and snapshot,
  so it writes `str()`. `damage_reduction` as `Dice | Literal["half"]`
  would have raised on `== HALF_DAMAGE` (D7). Step 3 also took
  `RollPlan.bonuses`, `HitPlan.extras` and `damage_reduction` down to the
  rows, because only modifiers feed them. Leaving them as text would have
  put a `str()` at every place they're made. Step 4 keeps the
  `roll_dice` removal and the tests that patch it.
- 2026-12-01, step 4, reviewed for "simple before clever": the Damage box
  stays text, read in `rolled_damage` (no parsed-damage type). The upcast
  arithmetic is one method, `EffectOption.rolls_at`, instead of a helper
  at each call site. Tests patch `Dice.roll`, not `random.randint`.
  `_format_dice_notation` went to step 6 along with `DiceType`. Step 7 lost
  its guard test (D8). Open question 4 asks whether `==` with text should
  stop raising after the migration.
- 2026-12-01, step 5 done: Open questions 4 and 5 taken as recommended
  (D12, D13). Corrected the plan's claim that pyright lists the
  `dataclasses.replace` calls left on attrs instances: it doesn't, so a
  recording pytest plugin and a reading of the rest found them. Step 4's
  status missed two failing tests, fixed in step 5. New risk: two kinds
  of record, each with its own `replace`.
- 2026-12-01, the user's review of `rules/dice.py`: added step 5 (5a a
  simpler `Dice`, D10; 5b attrs converters instead of `Converted` and
  `converting_dataclass`, D11), so the old steps 5-7 are now 6-8, and
  step 6 uses an attrs converter instead of `Converted`. Design shows the
  new constructor (`Dice(2, Die.D6, bonus=3)`, `Dice()`, `Dice(bonus=5)`)
  and attrs converters, and keeps the old `Converted` code only as
  history. Open question 4 (the text guard) moved to step 5a, since
  attrs writes `__eq__`; Open question 5 asks how to replace
  `converting_dataclass`. D4 and D5 are superseded. New risk: the small
  differences between attrs and dataclasses in the 5b move.
- 2026-12-03, step 9 (an audit the user asked for): D1 was read too
  widely. It lets content *write* dice as text, but code that *computes*
  an amount had kept writing it as text for the converter to parse back
  (`f"{count}d12"`, `str(level)`, `f"2d10 + {wisdom}"`, which raised for
  a negative modifier). Such code now builds a `Dice`, as the principle
  says. Open question 6 asks whether descriptions should print computed
  amounts as `Dice` too, which would change some sheets.
