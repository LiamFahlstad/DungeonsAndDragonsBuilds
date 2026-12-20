# MonsterAbilities cleanup plan

A living plan for cleaning up [engine/creatures/monster_abilities.py](../engine/creatures/monster_abilities.py)
(968 lines, 27 classes, 7 module-level functions/constants). Each step is a separate,
committable slice that leaves the code working. After each step, update its **Status**,
write down what you learned under **Revisions**, and rework the later steps if a better
approach turned up.

Line numbers refer to the file as of `b193282e`.

## Goals

1. Split the file into a package of small modules grouped by what the classes are.
2. Remove the hacks: construction-order tricks, values mutated after `super().__init__`,
   glued text fragments, two fields for one fact, one value with two shapes.
3. Give the loose helper functions a home: one stat-block text module and one argument
   reflection module.
4. Fix the code smells, plus the bugs found along the way (DI-150, DI-151, DI-152).
5. Keep docstrings short and current: what a class is and when to use it, without history.

## Constraints (apply to every step)

- **The public import path stays.** `from engine.creatures.monster_abilities import X` is used
  by 82 files, including hand-edited `content/monsters/cr_*/monsters.py`. The package's
  `__init__.py` re-exports every public name, so no caller has to change because of the split.
- **Catalog output must not change** unless a step says it does: every monster's ability
  `name`, `description`, `combat_effects` and `repr` stay byte-identical (see Step 0).
- **Generated `monsters.py` files:** only edit ones whose header marks them hand-edited
  (CR_0 and CR_10 are marked). `generate_monsters.py` itself only imports `MonsterAbility`.
- `.claude/skills/monster-stat-blocks/abilities.py` filters classes by
  `obj.__module__ == MonsterAbilities.__name__`, so it breaks silently after the split.
  Step 1 fixes it.
- `tests/codebase/test_layering.py::test_imports_point_down`: the new modules may import only from
  `rules/` and `model/`, never from `combat/`.
- Readable over short (the user's rule). No dynamic class factories and no metaprogramming;
  standard dataclasses, not a signature reader of our own (Step 10).
- Commit each finished step through `git-commit`.

## Current problems (inventory)

| # | Problem | Where | Step |
|---|---------|-------|------|
| P1 | One 968-line file mixing the base class, reflection, text helpers, attacks, saves, traits, actions | whole file | 1 |
| P2 | Loose helpers spread between the classes: `_stat_block_dice`, `_range_text`, `_damage_type`, `stated_reach_and_range`, `builds_its_effects`, `ability_arguments`, `_ABILITY_DEFAULTS` | 159-207, 290-300, 524-529 | 2, 3 |
| P3 | `_ABILITY_DEFAULTS` is built from `inspect.signature` at import, after the class that uses it in `__repr__` | 187-191 | 3 |
| P4 | `__repr__` special-cases `combat_effects` inline | 150-155 | 3 |
| P5 | `__eq__` without `__hash__` makes abilities unhashable by accident | 142-145 | 3 |
| P6 | `AttackAbility.__init__` calls the subclass hooks `_roll_text()`/`_distances()` mid-construction, so each subclass has to set its distances *before* `super().__init__` (an ordering trap, documented in the docstring) | 228-229, 259-264 | 4 |
| P7 | `_roll_text`/`_distances` are abstract through `raise NotImplementedError`, not `abc` | 280-287 | 4 |
| P8 | The damage text ("7 (1d8 + 3) Slashing damage plus ...") and its "needs a damage_type" check are written twice: inline in AttackAbility, and through `_damage_type` in SavingThrowEffect | 251-257, 485-488, 524-529 | 2 |
| P9 | `f"+{attack_bonus}"` writes "+-1" for a negative bonus (**DI-150**) | 332, 371, 419 | 4 |
| P10 | `attack_bonus_note` is a text fragment that has to start with a space (" (with Advantage ...)") | 396, 419; CR_10:816 | 4 |
| P11 | `self.damage = tuple(damage)` converts defensively although the type already says tuple | 244, 470 | 4, 5 |
| P12 | `SavingThrowEffect.dc: int \| str` holds one value in two shapes (a number, or prose for "your spell save DC") | 454, 514 | 5 |
| P13 | `SavingThrowEffect.__init__` builds its whole sentence inline (about 25 lines of branching) | 479-501 | 5 |
| P14 | Values mutated after `super().__init__` (`Regeneration.at_turn_start`, `NamedAttackAction.uses_ability`), stored as if they were arguments, so `replace()` keeps stale values (**DI-151**) | 602-605, 965-968 | 6 |
| P15 | Two fields for one fact: `LegendaryResistance.uses` vs `per_day`, `Rampage.uses_per_day` vs `per_day`; `per_day` stays None unless the caller repeats it (**DI-152**) | 553-573, 665-682 | 6 |
| P16 | Sentence patterns repeated across many classes: `f" {x}" if x else ""` (6 times), `f"Name ({suffix})" if suffix else "Name"` (3), `"The " if use_article else ""` (2) | traits/actions | 2, 7 |
| P17 | Proper-name monsters ("Garron makes ...") only work for Multiattack and NamedAttackAction (`use_article`); every other trait hardcodes "The {creature_name}" | traits | 7 (decide) |
| P18 | Docstrings carry history and plan references ("plan step 9.5", "Phase 4.3", "DI-081", "every stat block in the current corpus"); MonsterAbility's docstring is 38 lines | throughout | 8 |
| P19 | `stated_reach_and_range` is a free function about one ability's effects, called from `combat/arena/arena.py` and `combat/fight/monster_actions.py` | 194-207 | 3 |

Not in scope (shared file, logged elsewhere or a deliberate design): `CombatEffect.repeat_save:
bool | RepeatSave` (also two shapes, but it belongs to `combat_effects/combat_effect.py`);
DI-107 (rest-recharge `per_day`); DI-146 (start-of-turn reader in `MonsterAbilityText.py`).

## Target layout

```
engine/creatures/monster_abilities/
    __init__.py        re-exports the public names (__all__); no logic
    Base.py            MonsterCast, AbilityUse, AbilityOptions, MonsterAbility, and the
                       argument reflection: ability_arguments(), use_defaults()
    StatBlockText.py   pure functions that write stat-block phrases
    Attacks.py         AttackAbility (abstract), MeleeAttack, RangedAttack, MeleeOrRangedAttack
    SavingThrows.py    SavingThrowEffect
    Traits.py          passive fixed-text traits: MagicResistance, LegendaryResistance,
                       Regeneration, PackTactics, Amphibious, SunlightSensitivity, SpiderClimb,
                       Illumination, SiegeMonster, WebWalker, WaterBreathing, PrimalBond,
                       Flyby, TinySwarm
    Actions.py         actions / bonus / legendary actions: Multiattack, NamedAttackAction,
                       CastSpellLegendaryAction, Rampage, Pounce, NimbleEscape
```

PascalCase file names follow `model/` (`CombatEffect.py`, `SpellFields.py`). Expected sizes:
Base ~170, StatBlockText ~80, Attacks ~200, SavingThrows ~110, Traits ~300,
Actions ~170 lines.

Import direction inside the package: `Base` and `StatBlockText` (which imports neither)
<- `Attacks`, `SavingThrows`, `Traits`, `Actions`. The reflection lives in `Base` because
it is about `MonsterAbility` and `tests/codebase/test_layering.py::test_no_type_checking_blocks`
forbids the `TYPE_CHECKING` import a separate module would need.

---

## Step 0: Safety net (before any change)

**Goal:** a way to prove that a step changed no catalog output.

- Write `ability_snapshot.py` in the session scratchpad (not the repo). It imports every
  `content/monsters/cr_*` module and every `CharacterContent` file that builds abilities, and
  for each ability writes one JSON line: owner class, list field, `type`, `name`,
  `description`, `repr(combat_effects)`, `repr(ability)`, `arguments()` keys. Run it on the
  untouched tree and save `before.jsonl`.
- After each step: run it again and `diff` the outputs. Only differences the step lists
  are allowed.
- Record the baseline of the relevant tests:
  `./run_tests.sh -q tests/combat/fight/picker/test_monster_combat_effects.py tests/content/monsters/test_effect_text.py tests/content/monsters/test_ability_text.py tests/codebase/test_layering.py tests/tooling/test_skill_scripts.py`
- Save `python .claude/skills/monster-stat-blocks/abilities.py` output as `abilities_before.txt`.

**Verify:** the script covers every class in the file. Each of the 24 concrete classes shows
up at least once; for one that doesn't, build a sample by hand.
**Status:** done (2026-12-07). `C:/Users/46768/AppData/Local/Temp/claude/s/816613519608/scratchpad/ability_snapshot.py <repo> <out.jsonl>` instantiates
every catalog monster, reads module-level abilities in `CharacterContent`, and adds hand-built
samples (incl. a negative bonus, the prose DC, both WebWalker variants), so all 24 concrete
classes show up. It also records `replace() == ability`. Baseline: `before.jsonl`, 2449
abilities from 555 owners; `abilities_before.txt`; the 5 test files: 128 passed.
The scratchpad can be cleared: if it's gone, rebuild the script from this description and
take the baseline from the last committed step.

## Step 1: Turn the file into a package (move only)

**Goal:** P1. Pure move: no logic, name or text changes.

- Create the package from the target layout. Move each class/function verbatim into its
  module. Private helpers move with their first user for now (Step 2 consolidates them).
- `__init__.py`: explicit imports plus `__all__` listing every name the old module
  exposed and something imports (check with `grep -rhn "from engine.creatures.monster_abilities import" -A30`).
  Include `ability_arguments`, `builds_its_effects`, `stated_reach_and_range` (tests and
  Combat use them).
- Delete `MonsterAbilities.py` in the same commit; a module and a package of the same
  name can't coexist.
- `.claude/skills/monster-stat-blocks/abilities.py`: change the module filter to
  `obj.__module__.startswith(MonsterAbilities.__name__)`, and make the order stable (Base,
  Attacks, SavingThrows, Traits, Actions).
- Docs that point at the file path: `.claude/skills/monster-stat-blocks/monster-abilities.md`
  (also "place it at the end of ..." should name the right module),
  `.claude/skills/monster-stat-blocks/SKILL.md`, `.claude/agents/combat/combat-simulator.md`,
  `.claude/agents/combat/monster-ability-converter.md`. Then the agent-index hook rebuilds the index.
- Leave the header comments in `CR_*/monsters.py` alone (they're only prose).

**Verify:** snapshot identical; tests as in the baseline; `abilities.py` output identical
apart from the order; `./typecheck.sh engine/creatures`.
**Status:** done (2026-12-07). Snapshot byte-identical; 128 passed; `abilities.py` same
blocks in module order; pyright 0 errors; all 57 non-test importers import. The three
private text helpers (`_stat_block_dice`, `_range_text`, `_damage_type`) went verbatim into
`StatBlockText.py` already, so `SavingThrows` doesn't import a private name from `Attacks`.
`ability_arguments` stayed in `Base.py` (no `Arguments.py`, see Revisions). The `Where` of
DI-150..152 still names the old file; each got a history note with the new path.

## Step 2: One home for stat-block phrases (`StatBlockText.py`)

**Goal:** P2 (text part), P8, P16 (helper part). Pure functions, each with a docstring and
one example:

| Function | Replaces |
|----------|----------|
| `dice_with_average(dice) -> str` ("7 (1d10 + 2)") | `_stat_block_dice` |
| `damage_text(ability_name, damage) -> str` ("7 (1d8 + 3) Slashing damage plus 3 (1d6) Fire damage"), raising ValueError for an empty tuple or a missing damage_type | the inline loop in AttackAbility and `_damage_type` |
| `range_text(range_ft, long_range_ft) -> str` | `_range_text` |
| `signed(bonus) -> str` ("+5", "-1") | `f"+{bonus}"` (used in Step 4) |
| `then(sentence) -> str` (" text" or "") | the `f" {x}" if x else ""` pattern |
| `name_with_note(name, note) -> str` ("Regeneration (Slaad Only)") | the suffix pattern |
| `subject(creature_name, use_article=True) -> str` ("The troll" / "Garron") | the article pattern |

- Note that these are the opposite direction of `engine/creatures/monster_ability_text.py`
  (which reads fields out of text). Say so in both module docstrings so nobody merges them by
  mistake.
- Unit tests for each function in a new `tests/engine/creatures/monster_abilities/test_stat_block_text.py` (plain examples).

**Verify:** snapshot identical; new tests pass.
**Status:** done (2026-12-07). Snapshot byte-identical; `tests/engine/creatures/monster_abilities/test_stat_block_text.py`
15 passed; the 5 baseline files pass; pyright 0 errors. `Attacks.py` and `SavingThrows.py`
use `damage_text`, `range_text` and `then`; the old private helpers are gone. `signed`,
`name_with_note` and `subject` have no user yet: Steps 4 and 7 apply them.
`AttackAbility` keeps its own "an attack's hit deals some damage" check before
`damage_text`, because a save may have no damage but an attack may not.

## Step 3: Base class and argument reflection

**Goal:** P2 (reflection part), P3, P4, P5, P19.

- In `Base.py`, after `MonsterAbility`: `ability_arguments(kind)` (unchanged logic, still
  cached) and `use_defaults()` (cached function replacing the import-time `_ABILITY_DEFAULTS`
  dict). Their docstring states the one convention the reflection relies on: *a class keeps
  each `__init__` argument as an attribute of the same name*, enforced by
  `test_every_ability_keeps_the_arguments_it_is_made_with`.
- `MonsterAbility`:
  - `builds_its_effects()` becomes a classmethod (keep a module-level alias only if a
    caller outside tests needs it; today only tests do).
  - `stated_reach_and_range()` becomes a method (`attack_distances()`?); update
    `combat/arena/arena.py:689` and `combat/fight/monster_actions.py:182`, and the comment
    in `combat/arena/ranges.py:90`.
  - `__repr__`: write it as a small loop with a helper `_is_default(name, value)` that covers
    `combat_effects=()` the same way as the other defaults.
  - Set `__hash__ = None` explicitly, with a one-line reason (mutable; equality by value).
    First check that nothing hashes an ability (`grep -rn "set(.*abilit\|frozenset"`);
    if something does, decide on a hash instead.
- Shorten the MonsterAbility docstring (P18 for this class): what the fields mean, one line
  each. The combat-effects background (who writes them, which tests check them) moves to
  `.claude/skills/monster-stat-blocks/monster-abilities.md`.

**Verify:** snapshot identical; `repr` identical; tests.
**Status:** done (2026-12-07). Snapshot byte-identical (`repr` too); pyright clean on
`engine/creatures`, `combat/arena` and `combat/fight`; the baseline files plus the arena, picker,
custom-effect, fast-play, standard-action, player-server and table-roll tests pass (952;
the one failure is the pre-existing Bard Clover one), so nothing hashes an ability.
`builds_its_effects()` is a classmethod and `stated_reach_and_range()` a method; neither is
exported any more. `_ABILITY_DEFAULTS` became `use_defaults()`, which includes
`combat_effects=()`, so `repr` has no special case. The method keeps the name
`stated_reach_and_range` instead of `attack_distances`, because the callers' field is
`stated_range` and Step 4's `AttackDistances` would make a second "distances" name confusing.
`Base.py`'s module docstring now says what the module holds and the reflection's convention.

## Step 4: Attacks without the construction-order trap

**Goal:** P6, P7, P9 (DI-150), P10, P11.

Recommended design (revise if it reads worse in practice):

- A small frozen dataclass `AttackDistances(reach_ft, range_ft, long_range_ft)` in
  `Attacks.py`, with `text()` writing "reach 5 ft.", "range 80/320 ft." or
  "reach 5 ft. or range 30 ft.".
- `AttackAbility(abc.ABC)` no longer calls overridable hooks. Its `__init__` takes the
  roll label ("Melee", "Ranged", "Melee or Ranged") and an `AttackDistances` from the
  subclass, as keyword arguments:
  `super().__init__(roll="Melee", distances=AttackDistances(reach_ft=reach_ft), name=..., ...)`.
  Subclass attributes can then be set in any order. `ability_arguments` reads the concrete
  class's signature, so these internal base parameters don't become public arguments.
  Check that with the Step 0 `arguments()` keys.
- `attack_effect()` reads `self._distances` (the stored `AttackDistances`) instead of a
  virtual method.
- Bonus text through `signed()`, which fixes "+-1".
- `attack_bonus_note`: store it without the leading space and add the space when writing.
  Update the one call site (CR_10:816, hand-edited) and say so in the commit. It changes
  that one `repr` but no description; the snapshot diff should show only that.
- Drop `tuple(damage)`.
- **Decided against** (record here if it comes up again): collapsing the 7 shared
  parameters of the three subclasses into an `Unpack[AttackFields]` TypedDict. A TypedDict
  can't hold defaults, so `attack_bonus=0` etc. would move into `.get()` calls in the base
  and the signatures stop documenting themselves. The repeated explicit parameters are
  the readable choice.

**Verify:** snapshot identical except the CR_10 revenant's `repr`; a new test for a
negative bonus; mark DI-150 fixed.
**Status:** done (2026-12-07). Snapshot: only the revenant's `repr` changed in the catalog
(its description is the same), and the hand-built "-1" sample now reads "-1". `arguments()`
keys are unchanged, so `roll`, `distances` and `bonus_note` stay internal. New tests:
`test_an_attack_writes_a_negative_bonus_with_its_own_sign` and
`test_the_three_attacks_state_their_reach_and_range` (incl. `replace(reach_ft=...)`). DI-150
marked fixed. Not done as planned: `AttackAbility` is **not** an `abc.ABC`. With no hooks
left it has no abstract method, so `ABC` would do nothing. Its required `roll` and
`distances` keep anyone from building one by accident. The base keeps the `AttackDistances`
as `self._distances` for `attack_effect()`. From here on, compare against
`C:/Users/46768/AppData/Local/Temp/claude/s/816613519608/scratchpad/baseline.jsonl` (the snapshot after this step) instead of `before.jsonl`.

## Step 5: SavingThrowEffect

**Goal:** P11, P12, P13.

- Split the sentence into private methods `_save_sentence()`, `_failure_sentence()` and
  `_success_sentence()` (each a few lines), plus `_validate()` for the
  `half_on_success` rule. `__init__` then reads as "store, validate, write, pass on".
- `dc`: one shape. Recommended: `dc: Optional[int] = 10`, where `None` means "the source's
  spell save DC" and the text helper writes "equals your spell save DC". Call sites: 3 in
  `content/monsters/cr_0/monsters.py` (hand-edited) and 1 in
  `tests/combat/fight/picker/test_monster_combat_effects.py:176`. Check that the generated text still matches the
  old text exactly ("DC equals your spell save DC, ...").
  *Open question:* does any stat block use different DC prose? Grep before deciding. If one
  does, use `dc_text: str` as a separate, explicit field instead of `None`.
- Drop `tuple(damage)`.

**Verify:** snapshot identical apart from `repr` for the 3 CR_0 abilities; tests.
**Status:** done (2026-12-07). Snapshot: only the 3 CR_0 `repr`s changed (`dc=None`); their
descriptions still read "DC equals your spell save DC" and their rows' `dc` is still None.
`dc: Optional[int]`; `__init__` stores, validates, then joins `_save_sentence()`,
`_failure_sentence()`, `_success_sentence()` and `extra_ruling`. The validation stayed
a 3-line `if` in `__init__` instead of a `_validate()` method: one condition doesn't
need a method. Two readers that tested `isinstance(dc, int)` now test `dc is not None`
(`combat/ui/dialogs_mixin.py`, `tools/monsters/generate_monster_cr_distributions.py`).
The baseline tests, plus `tests/combat/ui/test_amounts.py` and `tests/combat/ui/test_more_info.py`, pass
(235).

## Step 6: Derived options (one fact, one field)

**Goal:** P14 (DI-151), P15 (DI-152).

The problem: some classes work out an option every ability has (`at_turn_start`,
`uses_ability`, `per_day`) from their own arguments, but store it like an argument, so
`replace()` and `repr` carry a stale copy, or the caller has to repeat it.

Recommended design:

- `MonsterAbility.derived_options: ClassVar[frozenset[str]] = frozenset()`, which lists the
  AbilityUse keys a class works out itself. `arguments()` skips them, and `__init__` (one
  shared check in the base) raises `TypeError` if a caller passes one. That makes them as
  strict as `combat_effects` is for attacks today. Then `builds_its_effects()` is
  `"combat_effects" in cls.derived_options`, and attacks list it there too (keep the
  `AbilityUse` TypedDict for the type checker).
- `Regeneration`: `derived_options = {"at_turn_start"}`, passed to `super().__init__` from
  the description. Remove the explicit `at_turn_start=` at `CR_10/monsters.py:391`.
- `NamedAttackAction`: `derived_options = {"uses_ability"}`, set from `attack_name`.
  Check the CR_8 and CR_15 homebrew call sites that pass `uses_ability=` (same value
  as `attack_name`? If not, that's a reason to keep it overridable. Decide then).
- `LegendaryResistance`: `per_day` derived from `uses`. Remove `per_day=` from the 11
  call sites.
- `Rampage`: either derive `per_day` from `uses_per_day`, or drop `uses_per_day` and
  build the "(1/Day)" name from `per_day`. Pick whichever keeps the call site readable.
  One call site (CR_0:4453).
- *Alternative if the class attribute feels like too much machinery:* make these classes
  refuse the option (no override) by giving them a narrower TypedDict. Rejected for now:
  it needs one TypedDict per combination.

**Verify:** snapshot: descriptions and effects identical; `repr` loses the redundant
keywords; new tests: `Regeneration(hp=5).replace(hp=10).at_turn_start` says 10,
`NamedAttackAction(...).replace(attack_name="Claw").uses_ability == "Claw"`,
`LegendaryResistance(uses=3).per_day == 3`. Mark DI-151, DI-152 fixed.
**Status:** done (2026-12-07). Snapshot: names, descriptions and effects identical; only
`repr`/`arguments()` of LegendaryResistance (12), NamedAttackAction (5), Rampage (3) and
Regeneration (2) changed. DI-151 and DI-152 marked fixed;
`test_what_an_ability_works_out_is_worked_out_again_by_replace`, and the every-class test
now checks that each derived option is refused. What changed from the recommendation:
- **`derived_options` needs no shared check in the base.** The subclass passes the derived
  value as a keyword beside `**options`, so a caller's copy is Python's own "got multiple
  values" TypeError. `ability_arguments` leaves derived options out, and
  `builds_its_effects()` is `"combat_effects" in cls.derived_options` (AttackAbility and
  SavingThrowEffect list it).
- **pyright flags that keyword beside a TypedDict `**options`** (reportCallIssue), so
  Regeneration and NamedAttackAction carry one `# pyright: ignore[reportCallIssue]` each, with
  a comment. A narrower TypedDict per class would repeat 7 fields each (rejected above). The
  type checker therefore doesn't catch a caller passing `at_turn_start=`; the runtime does.
- **`LegendaryResistance` and `Rampage` have no count of their own any more.** pyright also
  refuses a named `per_day` parameter beside the TypedDict, so instead they build the name
  from the `per_day` option every ability takes (`options.setdefault("per_day", 1)` /
  `options.get("per_day")`). There's nothing to derive: `uses=` and `uses_per_day=` are gone
  from the 11 + 1 call sites, which keep `per_day=`. Regeneration's explicit `at_turn_start=`
  (CR_10) and the two NamedAttackAction `uses_ability=` (CR_8, CR_15) are removed.

## Step 7: Fixed-text traits and actions

**Goal:** P16 (applying the helpers), P17 (decision).

- Rewrite each trait/action body with the `StatBlockText` helpers, so most become
  "store arguments; `super().__init__(name, text, **options)`" in under 15 lines.
- `WebWalker`: build the description from two clauses instead of `+=` branches.
- P17: decide whether every "The {creature_name} ..." trait should take `use_article`.
  Recommendation: **not now**. It widens every signature, and no catalog monster needs it
  yet. Record the decision; if one turns up, add it per class with `subject()`.
- **Decided against:** a data table plus one generic `StandardTrait` class. The class names
  are the public API in 82 files, and a dynamic class factory is the kind of hack this plan
  removes.

**Verify:** snapshot identical.
**Status:** done (2026-12-07), together with Step 8 for `Traits.py` and `Actions.py`
(one rewrite of each file instead of two). Snapshot byte-identical; pyright clean. Every
trait/action starts its text with `subject()`, writes riders with `then()` and suffixes with
`name_with_note()`; WebWalker is one sentence with an optional clause. **P17 decided: not
now.** Only Multiattack and NamedAttackAction take `use_article`; the module docstring of
`Actions.py` says so. Add it per class with `subject()` when a proper-name monster needs one.
The mid-sentence "the {creature_name}" stays an f-string, since `subject()` is only for a
sentence's start.

## Step 8: Docstrings and comments

**Goal:** P18.

- For each class: one or two sentences on what it writes and when it fits (and when not,
  e.g. Multiattack's "only if the sentence starts 'The X makes'"), then its arguments that
  aren't obvious. No plan/phase/DI references and no "current corpus" claims. Rationale that
  still matters goes in the skill doc.
- Module docstrings: a few lines per module.
- `abilities.py` prints docstrings, so read its output afterwards as the agents will.

**Verify:** `abilities.py` output reads well; snapshot identical.
**Status:** done (2026-12-07). Traits and actions were rewritten in Step 7. Each docstring
quotes the sentence it writes with X for the creature, then the arguments that aren't
obvious. The other modules got theirs in Steps 2-5. No plan, phase, DI or "current corpus"
references remain in the package (grep). `abilities.py` output read through for the
changed classes.

## Step 9: Close out

- Run `code-reviewer` on the whole series (`--base b193282e`).
- `smells.py list --grep MonsterAbilit` and the `getattr-cleanup-plan.md` entries: close any
  this work fixed.
- Optional follow-up (decide then): move `MonsterAbilityText.py` (text to fields) into the
  package as `Reading.py` next to `StatBlockText.py` (fields to text). Leave it out if it
  only shuffles imports.
- Full test suite once at the end.

**Status:** done (2026-12-07).
- Full suite: 13100 passed, 7 skipped, 19 xfailed; 1 failed, the pre-existing Bard Clover
  `test_picker_rows` case (fails on `b193282e` too; logged).
- `code-reviewer` on `--base b193282e`: **ready**, no bugs. Its own before/after dump of
  every catalog ability matched apart from the 3 planned CR_0 `dc` values. Acted on:
  `LegendaryResistance(per_day=None)` now falls back to 1 instead of naming "(None/Day)";
  `builds_its_effects()` deleted (no caller after Step 6); Rampage and Pounce derive
  `uses_ability` and `moves_first` from their text (all 4 call sites repeated them; now
  dropped); "never build an AttackAbility itself" in its docstring; the CR_0/10/17 header
  notes point at the package; the every-class test's docstring and the skill's "Adding a
  new subclass" section explain `derived_options`. Left as recorded in Step 6: pyright
  doesn't catch a caller passing a derived option (the runtime does).
- Code smells: `smells.py list --grep MonsterAbilit` lists CS-004 and CS-008, neither touched
  by this work; the `getattr-cleanup-plan.md` mentions are history. Nothing to close.
- `MonsterAbilityText.py` into the package as `Reading.py`: **not done**. It would only move
  imports; the two docstrings already point at each other.

---

## Second pass: what is still hacky

After Steps 0-9 the modules read better, but the base class still rests on tricks. The
user's rule: clean, well-designed code beats short code, even when it takes refactoring and
more lines. Line numbers in this table refer to `421b61b6`.

| # | Problem | Where | Step |
|---|---------|-------|------|
| P20 | `arguments()`, `replace()`, `==` and `repr` rest on signature reflection. `ability_arguments()` reads each `__init__` with `inspect.signature` and `typing.get_type_hints`, unpacks the keys of the `**options` TypedDict, and relies on a convention that only a test enforces ("keep each argument as an attribute of the same name"). `use_defaults()` reads the base signature a second time for `repr`. Dataclasses do all of this already. | Base.py:118-181 | 10 |
| P21 | `derived_options` is enforced only by the "got multiple values for keyword argument" error you get from a keyword passed beside `**options`. pyright can't see that, hence 4 `# pyright: ignore[reportCallIssue]`. | Regeneration, Rampage, Pounce, NamedAttackAction | 10 |
| P22 | Two TypedDicts (`AbilityUse`, `AbilityOptions`) that differ by one key and exist only to type `**use` / `**options`. | Base.py:30-49 | 10 |
| P23 | `AttackAbility.__init__` takes `roll`, `distances` and `bonus_note` without keeping them, hence "never build an AttackAbility itself: its repr and replace() wouldn't work". It also keeps a private `_distances` copy, and the 7 shared parameters are written out 4 times. | Attacks.py | 10 |
| P24 | `LegendaryResistance` sets its default count by mutating the options dict in a chained assignment (`per_day = options["per_day"] = options.get("per_day") or 1`), which silently turns `per_day=None` into 1. `Rampage` builds its name from `options.get("per_day")`. | Traits.py:50, Actions.py:327 | 10 |
| P25 | `__hash__ = None  # type: ignore`, and a hand-written `__eq__` over `vars()` that also compares the private copies. | Base.py:77-78, 129-132 | 10 |
| P26 | `then()` glues a sentence on with a leading space (" It can ..."): the same fragment-gluing that P10 removed for the bonus note. | StatBlockText.then and its users | 10 |
| P27 | `stated_reach_and_range()` returns a bare 3-tuple of Optionals, which callers index (`stated[0]`, `self.stated_range[1]`). The same shape is `EffectOption.reach_and_range` and the argument of `combat/arena/ranges.stated_range`. | Base.py:105, arena.py:688-690, monster_actions.py:72-91, ranges.py:86-104, effect_options.py:1758 | 11 |
| P28 | `dialogs_mixin.py:229` tests `isinstance(ab, (MeleeAttack, RangedAttack, MeleeOrRangedAttack))` instead of `AttackAbility`. | combat/ui | 11 |

## Step 10: Abilities are dataclasses

**Goal:** P20-P26. Replace the reflection with standard dataclasses. They already provide what
the reflection reimplements (the argument list, `replace`, `==`, the hash rule), and pyright
understands them.

Design (prototyped in the scratchpad first; the runtime and pyright both behave as intended):

- `MonsterAbility` is a `@dataclass(repr=False)`. Its fields are `name` and `description`
  (positional, as the 2000+ generated `MonsterAbility(name=..., description=...)` calls and the
  positional test calls use them), then `KW_ONLY` and the 8 options with their defaults.
  Gone: the hand-written `__init__`, `__eq__` and `__hash__`, `arguments()`, `use_defaults()`,
  `ability_arguments()`, `derived_options`, `AbilityUse` and `AbilityOptions`.
- Its one hand-written method is `__repr__`: the `__init__` fields (`dataclasses.fields`,
  `init=True`) whose value differs from the default. Every subclass passes `repr=False` so that
  it keeps this repr; the every-class test checks that.
- `replace()` goes too; callers use `dataclasses.replace`
  (`tools/monsters/monster_enum_format.py:402`, tests).
- A structured class declares its arguments as fields. What it writes (its name, text, effects,
  `at_turn_start`, `uses_ability`, ...) are `field(init=False, default=...)` fields under a
  "Written from the fields above" comment, set in `__post_init__`. A caller who passes a written
  field gets a TypeError at runtime and an error from pyright; `dataclasses.replace` refuses
  one too, and writes all of them again. (pyright wants a default on an `init=False` field
  that overrides a field with a default. The default is never visible.)
- `AttackAbility(MonsterAbility, ABC)` holds the 8 shared fields once (`attack_bonus_note` moves
  up from MeleeOrRangedAttack, since any attack may have one), plus `roll: ClassVar[str]` and an
  abstract `distances` property. `__post_init__` writes the text and the attack row. Every
  field is set by then, so the old ordering trap can't come back. Each subclass is just its
  `roll`, its distance fields and `distances`.
- `LegendaryResistance` redeclares `per_day: Optional[int] = 1` and raises ValueError for
  None instead of silently using 1. `Rampage` reads `self.per_day`.
- `then()` becomes `joined(*parts)`: the non-empty parts joined with spaces
  (`joined("The troll regains 10 Hit Points ...", self.exception_note)`), as
  SavingThrowEffect already does inline.
- Abilities stay mutable: a test assigns `combat_effects`, and freezing them would need
  `object.__setattr__` in every `__post_init__`. The docstring says to change one with
  `dataclasses.replace`, which writes its text again, and not to assign fields.
- `.claude/skills/monster-stat-blocks/abilities.py` reads `dataclasses.fields` instead of
  `ability_arguments`. The "Adding a new subclass" section of `monster-abilities.md`
  describes the dataclass pattern.

Revises Step 4's "decided against": dataclass inheritance removes the repetition that the
TypedDict would have removed, without its problem with defaults. Also replaces Step 6's
`derived_options` and its pyright ignores.

**Verify:** snapshot names, descriptions and effects identical. `repr` may change only by
leaving out arguments at their default and by field order (the options every ability takes
come before the class's own fields). Argument names identical, apart from
`attack_bonus_note` on MeleeAttack and RangedAttack. `dataclasses.replace(a) == a` for every
ability. pyright clean on `engine/creatures` and `Combat`; baseline tests pass.
**Status:** done (2026-12-07). Snapshot (`C:/Users/46768/AppData/Local/Temp/claude/s/955438558406/scratchpad/ability_snapshot.py`, which
now reads the arguments with `dataclasses.fields` when an ability is a dataclass;
baseline `before10.jsonl`): names, descriptions and effects are identical for all 2449
abilities, `dataclasses.replace(a) == a` holds for all of them, and only `repr` changed (defaults
left out, options first) plus `attack_bonus_note` on MeleeAttack and RangedAttack. pyright:
0 errors on `engine/creatures` and the changed tests. On `Combat` the one error is DI-149
(`turn_panel_mixin.py`, already in the tree). Tests: the baseline files, the arena and
stat-text tests, and every `test_combat_ui_*` / `test_encounter*` file pass (1546).
The package lost `ability_arguments`, `use_defaults`, `derived_options`, both TypedDicts, all
four pyright ignores and the "never build an AttackAbility" warning. Callers changed:
`tools/monsters/monster_enum_format.py` and `tests/_combat_ui.py` use `dataclasses.replace`;
`.claude/skills/monster-stat-blocks/abilities.py` reads `dataclasses.fields` (and now shows the
options' defaults); `monster-abilities.md` describes the dataclass pattern. A behaviour change:
`LegendaryResistance(per_day=None)` raises ValueError instead of silently using 1.
Abilities are now dataclasses, so `LogJSONEncoder` and `SpellClassConverter.source_of`
could encode one. Today neither receives an ability: logs keep monsters as FROM_KEY, and
`source_of` only gets spells and effects.

## Step 11: Attack distances as one value

**Goal:** P27, P28.

- `AttackDistances` moves to `Base.py`, since it's what `stated_reach_and_range()` returns
  (renamed `stated_distances()`: `AttackDistances | None`).
- `MonsterAction.stated_range`, the argument of `ranges.stated_range()` and
  `EffectOption.reach_and_range` become `AttackDistances | None`. Callers read `.reach_ft`
  and `.range_ft` instead of `[0]` and `[1]`.
- `dialogs_mixin.py:229` tests `isinstance(ab, AttackAbility)`.

**Verify:** the arena range, monster effect text and picker tests; pyright on `Combat`.
**Status:** done (2026-12-07). Snapshot byte-identical to Step 10's (`after10.jsonl`).
pyright: 0 errors on `engine/creatures` and the changed tests; on `Combat` only DI-149
(`turn_panel_mixin.py`). Tests: the baseline files, the arena and stat-text tests, and every
test file that imports `effect_options`, `monster_actions`, `dialogs_mixin` or `EffectOption`
(2641 + 175) pass. Done beyond the bullets:
- `AttackDistances.stated_by(effect)` reads one attack effect's distances. Both
  `MonsterAbility.stated_distances()` and `effect_options` used to repeat that check; now both
  call it.
- `EffectOption.reach_and_range` is renamed `distances` (in `combat/fight/saves.py`, which
  the plan's file list missed).
- `monster_effect_text.read_reach_and_range()` returned the same bare tuple (always, with
  Nones). It is now `read_distances() -> AttackDistances`, so
  `test_every_attack_says_how_far_it_goes` compares two AttackDistances.
- `AttackDistances` is exported from the package.
Left: `combat/arena/ranges.AttackRange` (`reach_ft`, `normal_ft`, `long_ft`, `what`) repeats
AttackDistances' three numbers under other names and `text` writes the same phrase. Folding
it into AttackDistances touches every weapon and spell range in `ranges.py`; that is
combat-arena work, not this plan's.


---

## Decisions

- Package with re-exports instead of renaming the import path (no churn in 82 files).
- Keep the signature reflection (`ability_arguments`), the deliberate design of `f76e2f53`,
  but in one module with its convention written down.
- Keep explicit, repeated `__init__` parameters over TypedDict tricks (Step 4).
  Superseded by Step 10: abilities are dataclasses, so the shared fields are declared once
  in AttackAbility and inherited, with no tricks.
- Abilities are standard dataclasses, not our own signature reflection (Step 10). A
  field the class writes is `field(init=False)`; nothing enforces a convention by test alone.
- No data-driven trait factory (Step 7).

## Open questions

None open. Answered:
- Step 5: any DC prose other than "equals your spell save DC"? **No**: it's the only prose DC
  (3 entries in CR_0, 1 test). `dc: Optional[int]`, None for the spell save DC, works.
- Step 6: do the homebrew `uses_ability=` call sites ever differ from `attack_name`? **No**:
  CR_8 Harald's and CR_15's NamedAttackAction both repeat `attack_name`, so derive it. (CR_8's
  second `uses_ability="Clanbreaker Axe"` is on a plain MonsterAbility and stays.)
- Step 3: does anything hash a MonsterAbility? **No** (`__hash__ = None` and the combat tests
  pass).

## Revisions

- 2026-12-07: plan written. Logged DI-150 (negative bonus "+-1"), DI-151 (replace keeps
  derived values), DI-152 (per_day not derived from the name count), all reproduced.
- 2026-12-07, Step 1: no `Arguments.py`. `tests/codebase/test_layering.py::test_no_type_checking_blocks`
  forbids `TYPE_CHECKING` blocks, which a separate reflection module would need to name
  `MonsterAbility`; the reflection is about that class anyway, so it lives in `Base.py`.
  The private text helpers moved to `StatBlockText.py` in Step 1 already. Step 2 renames and
  adds to them. The Bard Clover `test_picker_rows` failure is pre-existing (fails on a clean
  `b193282e` export too) and already logged; it is not part of this work.
- 2026-12-07, Step 1: `.claude/skills/monster-stat-blocks/monster-abilities.md` still says
  the combat log uses `to_dict`/`from_dict` (deleted in lean logs phase 3) and "reuse
  `_stat_block_dice`". Step 2 (helper names) and Step 3 (doc move) fix those lines.
- 2026-12-07, second pass: the user found the result still hacky. Added P20-P28 and Steps
  10-11. A probe of the dataclass design showed that pyright refuses a passed `init=False`
  field and an abstract AttackAbility, and asks for a `default=` on an `init=False` field
  that overrides a field with a default.
- 2026-12-07, Step 10: the first grep for `.replace(` callers filtered out
  `tests/_combat_ui.py:64`, which the combat UI tests then caught. To find a method's
  callers, grep for `\.replace\((\*\*|[a-z_]+=)` rather than excluding string uses.
- 2026-12-07, Step 11: grepping for the tuple's shape, not only for the names the plan
  listed, found two more holders of it (`EffectOption.reach_and_range` in `saves.py` and
  `read_reach_and_range`). All Steps are done; the plan is finished.
