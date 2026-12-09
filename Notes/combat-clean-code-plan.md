# Plan: clean, well-designed code under Combat/

A living plan for giving `Combat/` the treatment
[monster-abilities-cleanup-plan.md](monster-abilities-cleanup-plan.md) gave
`Model/Creatures/MonsterAbilities/`: code that works and reads cleanly, with
no tricks, hacks or conventions held up by hope.

**This is a skeleton.** It holds the principles, the signals to look for, the
process and empty templates. Each area's findings and steps get filled in
when someone takes that area on (see **Areas**).

## Goal

The user (2026-12-07), on the MonsterAbilities cleanup: "Rather have readable,
clean, well designed, maintainable, understandable code that requires
refactoring and more code rather than having hacky, weird, difficult to
understand code." And afterwards: "I really like the clean code improvements
you made here", asking for the same treatment across `Combat/`.

So the measure is: **can a newcomer read a module top to bottom, understand
it, and change it without tripping over something hidden?** Fewer lines is
not the goal. More code is fine when it is plainer.

## How to use this document

Like the other plans:

- **Status**: one row per area (see **Areas**) and one per step inside it,
  ticked in the same change as the code, with the date.
- **Revisions** (R1, R2, ...): when the code shows a better way than the
  plan, do the better thing and write down what changed and why.
- **Open questions** (Q1, Q2, ..., never reused), each with a *Suggestion*,
  which is what gets built if nobody says otherwise. Answered ones move to
  **Decisions**, saying who decided and when.
- **Discovered issues**: a bug found on the way goes into
  `Notes/discovered-issues.md` through the `discovered-issues` skill's script.
  A cleanup step doesn't fix it in passing. It gets a step of its own, so a
  diff never mixes "cleaned" with "fixed".
- **Code smells**: check `smells.py list --grep <area>` before an area starts.
  Close the entries a step fixes.
- **A principle that proves wrong or incomplete** gets revised here, with a
  Revision saying why.
- **Keep the overhead low** (the user, 2026-11-10): between edits, run the
  test files a step touches, and run the full suite once per area.

## Relation to the other plans

- [combat-ui-refactor-plan.md](combat-ui-refactor-plan.md) is about **where
  code lives**: the Qt-free `Combat/Fight/` core, files split by job, mixins
  into views, folders and names. This plan is about **how the code inside a
  module is designed**: data shapes, construction, what the type checker
  can see, how text is built. The two complement each other.
- **They never edit the same file at the same time.** An area of this plan
  whose files the UI plan is still moving (its steps 5-7, 9b, 10b, 12)
  waits for that step, or goes in between its slices. Before an area
  starts, check both Status tables and `git status`.
- [getattr-cleanup-plan.md](getattr-cleanup-plan.md) covers literal
  `getattr`/`hasattr` probes, and its guard test lists the remaining ones.
  This plan doesn't redo that work. It applies P5 below to whatever that plan
  left.
- [Notes/code-smells.md](code-smells.md) is the shared inventory. An area's
  findings start from its entries.

## Principles

Each principle comes with the smell it removes and how the MonsterAbilities
cleanup applied it. They apply anywhere. Where two pull against each other,
**readable beats short** and **standard beats clever**.

### P1. Standard tools over home-made machinery

If the language or a well-known library already does it, use that. Don't
rebuild it with reflection or conventions.
- *Smell:* `inspect.signature`, `typing.get_type_hints`, `vars(self)`,
  `__dict__`, a hand-written `__eq__`/`__repr__`/`__hash__` that a dataclass
  would generate, `raise NotImplementedError` standing in for `abc`.
- *Treatment:* dataclasses (or attrs), `dataclasses.replace`,
  `dataclasses.fields`, `abc.ABC` with `@abstractmethod`, `enum`.
- *Example:* `ability_arguments()` read every `__init__` signature to build
  `replace()`, `==` and `repr`. Making every ability a dataclass deleted it
  (Step 10).

### P2. One fact, one field

A value lives in one place. If it can be worked out from other fields, it is
worked out, never stored as a second argument that can disagree.
- *Smell:* two fields that must agree (`uses` and `per_day`); a caller who
  has to repeat a value; a value set after `super().__init__` that a copy
  or `replace()` keeps stale.
- *Treatment:* a derived field (`field(init=False)` set in `__post_init__`)
  or a property. Never an argument.
- *Example:* `LegendaryResistance` and `Rampage` build their "(3/Day)" from
  the one `per_day`. `Regeneration.at_turn_start` is written from its text
  (Steps 6, 10).

### P3. One value, one shape

A field or parameter has one type. "Sometimes a number, sometimes prose" or
"an object here, a dict there" is two fields, or one type that covers both
cases by name.
- *Smell:* `int | str`, `bool | RepeatSave`, an object-or-log-dict, an
  enum-or-text, `isinstance` checks that branch on which shape arrived.
- *Treatment:* one type; `Optional[X]` with a stated meaning for None; or a
  small type naming each case.
- *Example:* `SavingThrowEffect.dc: int | str` became `Optional[int]`,
  where None means "the source's spell save DC" (Step 5).

### P4. Name it: value objects over bare tuples and dicts

When several values travel together, they get a type with named fields.
- *Smell:* `tuple[int | None, int | None, int | None]` read as `x[0]`;
  `dict[str, Any]` with known keys; a function returning a tuple that
  callers unpack by position.
- *Treatment:* a frozen dataclass (`AttackDistances(reach_ft, range_ft,
  long_range_ft)`), or a TypedDict where the dict has to stay (logs, JSON).
- *Example:* `AttackDistances` in Attacks.py. Step 11 carries it through
  `Combat/` in place of the 3-tuple.

### P5. Let the type checker see the rules

A rule the code relies on is one pyright can check, not one held up by a
comment, a naming convention or a test alone.
- *Smell:* `# pyright: ignore`, `# type: ignore`, `cast(...)`, a parameter
  typed `object` or `Any`, a convention ("keep each argument as an attribute
  of the same name") that only a test enforces, a TypeError you only get at
  runtime.
- *Treatment:* types that make the wrong call a type error: `field(init=False)`
  for what a caller mustn't pass, abstract methods for what a subclass must
  provide, `Literal`/enums for closed sets, precise parameter types.
- *Example:* the four `# pyright: ignore[reportCallIssue]` lines went away
  once the derived options were `init=False` fields (Step 10).

### P6. No construction-order traps

An object is complete before anything reads it. A base class never calls an
overridable method while the subclass is still half built.
- *Smell:* "set this before calling `super().__init__`" in a docstring;
  hooks called from a base `__init__`; attributes mutated after
  `super().__init__` to patch up what the base computed.
- *Treatment:* compute in `__post_init__` (every field is set by then), or
  pass the values in explicitly. Better still, a property that is always
  current.
- *Example:* `AttackAbility.__init__` called `_roll_text()`/`_distances()`
  mid-construction (Step 4). Now `__post_init__` reads an abstract
  `distances` property (Step 10).

### P7. Build text from values; never glue fragments

Text is written in one place from typed values, with helpers named for what
they write. A fragment never carries punctuation or spacing for its
neighbour.
- *Smell:* a field that "has to start with a space"; `f" {x}" if x else ""`
  repeated; `"+" + str(n)` (which gives "+-1"); `str.replace` to patch text
  the code itself wrote; parsing back text the code generated.
- *Treatment:* a module of small pure text functions with a docstring
  example each (`signed`, `joined`, `name_with_note`, `dice_with_average`);
  list the parts and join them.
- *Example:* `StatBlockText.py`; `then()` became `joined()` (Steps 2, 10).

### P8. Fail loudly at the boundary

Invalid input is rejected where it enters, with a message naming what is
wrong. Nothing silently fixes it up or swallows the error.
- *Smell:* `x or default` that hides a None the caller shouldn't pass;
  `except Exception: pass`; a fallback that quietly picks a value; checks
  scattered across the code that use the value.
- *Treatment:* validate in the constructor or at the entry point; raise
  `ValueError`/`TypeError` naming the thing; narrow `except` clauses.
- *Example:* `LegendaryResistance(per_day=None)` raises instead of quietly
  becoming 1. An attack with no damage raises, naming the attack.

### P9. A class hierarchy that says what is shared

Shared fields and behaviour live once, in a base that can't be built by
accident. Code tests against the base, never against a list of subclasses.
- *Smell:* the same 7 parameters written out in 4 classes; "never build this
  base itself" in a docstring; `isinstance(x, (A, B, C))` where A, B and C
  share a base.
- *Treatment:* an abstract base (`ABC`) holding the shared fields; subclasses
  that add only what differs; `isinstance(x, Base)`.
- *Example:* `AttackAbility` declares the attack fields once. Each attack
  class is its roll type and its distances (Step 10).

### P10. Small modules, grouped by what things are

A module holds one kind of thing, and its imports point one way. Loose
helpers move next to their callers' shared concept (or into a module of their
own), not between unrelated classes. The public import path stays the same:
a package re-exports its names.
- *Smell:* one file mixing a base class, reflection, text helpers and
  several families of subclasses; private helpers imported across modules.
- *Treatment:* a package with a re-exporting `__init__.py`; a module per
  family; pure helpers in their own module.
- *Example:* `MonsterAbilities.py` (968 lines) became a package of 7 modules
  (Step 1). For whole-folder moves, the UI plan's steps 9-10 own the layout.

### P11. Docstrings say what and when, not history

A docstring says what the thing is, when to use it (and when not), and the
arguments that aren't obvious. History, plan step numbers, issue ids and
"in the current corpus" claims go in commits and plans.
- *Smell:* "plan step 9.5", "DI-081", "Phase 4.3" in a docstring; a 38-line
  class docstring; a docstring that describes code that has moved.
- *Treatment:* a sentence or two, plus an example; background moves to the
  skill doc or the plan.
- *Example:* Step 8 of the MonsterAbilities plan.

### P12. Simple over clever, explicit over implicit

No dynamic class factories, no metaprogramming, no dense one-liners to
decode. Repeating code is better than a trick that hides it. The best fix
is a design in which the repetition never arises (P9).
- *Smell:* a chained assignment that also mutates a dict; a comprehension
  doing three jobs; behaviour that depends on a Python quirk (the "got
  multiple values for keyword argument" error).
- *Treatment:* plain statements, one job each; a named helper.
- *Example:* `per_day = options["per_day"] = options.get("per_day") or 1` is
  now a redeclared field and one check.

## Signals: what to grep for

An area's inventory starts with these. Not every hit is a problem. Each
hit is a question for the area's findings table, answered there.

| Signal | Principle |
|---|---|
| `inspect.`, `get_type_hints`, `vars(`, `__dict__`, `__subclasses__` outside tests | P1 |
| hand-written `__eq__`, `__repr__`, `__hash__` | P1 |
| `raise NotImplementedError` | P1, P9 |
| `# pyright: ignore`, `# type: ignore`, `cast(` | P5 |
| parameters or fields typed `object`, `Any`, bare `dict`, bare `list` | P4, P5 |
| `int \| str`, `bool \| ...`, `X \| dict` unions | P3 |
| `tuple[... \| None, ...]` returned or stored, `[0]`/`[1]` on a result | P4 |
| `getattr(`/`hasattr(` with a literal name (the getattr plan's guard test lists them) | P5 |
| `except Exception`, bare `except:`, `except ...: pass` | P8 |
| `or default` / `.get(key) or ...` that hides a None | P8 |
| `f" {`, `+ " "`, `.replace(` on text the code built | P7 |
| `self.x = ...` after `super().__init__(` | P2, P6 |
| a base `__init__` calling `self.<method>()` a subclass overrides | P6 |
| `isinstance(x, (A, B, ...))` | P9 |
| the same parameter list in several signatures | P9 |
| a docstring with "plan", "step", "Phase", "DI-", "currently", "for now" | P11 |
| a function over ~60 lines, or nesting over 3 levels | P12 |

## Process for each area

1. **Claim it.** Set the area's row to *in progress* with the date and its
   files. Check the UI plan's Status for overlap, and `git status` for other
   agents' uncommitted work in those files.
2. **Safety net.** Before any change, pick what proves a step changed nothing
   by accident: the area's goldens (`tests/test_picker_rows.py`, the build
   snapshots), a scratchpad snapshot script that dumps the area's outputs as
   JSON lines (the MonsterAbilities plan's Step 0 is the model), and the
   tests that cover the area. Record the baseline.
3. **Inventory.** Grep the Signals, read the code-smell entries, and read the
   modules. Fill the area's findings table: problem, where (`file:line` at a
   named commit), principle, step.
4. **Design.** Write each step's design as a recommendation, with the
   alternatives rejected and why. For anything type-system-shaped, **probe it
   first** in the scratchpad (a tiny file run through Python and pyright), so
   the plan doesn't promise something pyright won't accept.
5. **Slice.** One step is one committable change that leaves everything
   working. Pure moves are separate from design changes, and both are
   separate from bug fixes.
6. **Verify each step.** Snapshot diff (only the changes the step lists),
   the step's tests, and `./typecheck.sh <folder>`. Find a method's callers
   with a pattern for the call (`\.replace\((\*\*|[a-z_]+=)`), not by
   excluding the uses that don't match.
7. **Record.** Status, Revisions, and what the step learned. Commit through
   `git-commit`.
8. **Close the area.** Full suite once, a `code-reviewer` pass on the area's
   commits, and close the code smells it fixed.

## Constraints (every area)

- **Behaviour doesn't change** unless a step says so and lists it: what the
  GM sees, what a fight does, what a log holds, the sheets.
- **Logs stay readable.** Old encounter logs must still open. A change to
  anything that is written to a log (`Combat/EncounterLogs.py`,
  `Combat/Fight/log.py`) says how old logs load.
- **Public import paths stay**, or every importer changes in the same commit.
- **Layering:** `tests/test_layering.py` (imports point down; no
  `TYPE_CHECKING` blocks) and the UI plan's structure ratchets
  (`tests/test_combat_ui_structure.py`) keep passing.
- **Generated files are never hand-edited:** a plain `Combat/Monsters/CR_*/monsters.py`
  is changed through `generate_monsters.py`. Hand-edited ones (marked in
  their header) and `monsters_homebrew.py` are code like any other.
- **Other agents work in the same tree:** never revert what you didn't
  change, and format only your own files.

## Areas

Sizes are as of `e66b9da3`; the signal counts (hits of the Signals table
per 1,000 lines) as of `0d3be5bb` (R1). An area is taken on whole or split
into sub-areas when it is inventoried. The order is Decision 3's.

| Area | Size | Signals /kloc | Overlap with the UI plan | State |
|---|---|---|---|---|
| `Combat/Arena/` | 13 files, ~3,600 lines | 44 | step 12 (names) only | Not inventoried; next after Effects |
| `Combat/Effects/` | 10 files, ~3,200 lines | 52 | step 9a (splits `modifiers.py`, `triggers.py`), step 12b (`Effects/` name, Q17) | **In progress** (2026-12-08): see **Area: Combat/Effects/** |
| `Combat/Fight/` | 39 files, ~10,000 lines | 49 | step 5.4 is still moving code in | Not inventoried |
| `Combat/` loose modules (`Summons.py`, `EncounterLogs.py`, `EncounterDifficulty.py`, `WildShape.py`, `Combatants.py`, `EncounterConfig.py`, `PlayerCombatant.py`, `PlayerLog.py`, `PartyAllies.py`, `Scenario*.py`, `Campaign.py`, `LogFiles.py`, `Definitions.py`) | 16 files, ~3,100 lines | 21 | step 10b moves them into packages | Not inventoried |
| `Combat/Campaigns/` | 7 files, ~500 lines | 2 | step 10 touches its content | Not inventoried |
| `Combat/Tools/` | 9 files, ~2,900 lines | 12 | step 11f, step 12 | Not inventoried |
| `Combat/CombatUIQt/` | 44 files, ~19,400 lines | 38 | steps 6, 7, 9b, 10d own its structure | Not inventoried; after the UI plan's step 7 |
| `Combat/Monsters/` (hand-maintained files only: `monsters_homebrew.py`, the marked `monsters.py`) | content | not counted | none | Not inventoried; content, mostly out of scope |
| `Model/Creatures/MonsterAbilities/` | done | | none | Done: [monster-abilities-cleanup-plan.md](monster-abilities-cleanup-plan.md) |

## Status

| Area | Step | What | State |
|---|---|---|---|
| Effects | 0 | Safety net: snapshot, test and pyright baseline | **Done** 2026-12-08 |
| Effects | 1 | Split `modifiers.py` (the UI plan's 9a), cross-module privates public, `on_party_side` out of `triggers.py` | **Done** 2026-12-08 (R3): `modifiers.py` 1,089 → 243 lines beside `roll_plans.py` 446, `hits.py` 161, `armor_class.py` 118, `stats_in_use.py` 156, `defenses.py` 76, `sides.py` 16 |
| Effects | 2 | Split `triggers.py` (the UI plan's 9a) | **Done** 2026-12-08 (R4): `triggers.py` 1,141 → 628 lines beside `outcomes.py` 163 and `firings.py` 364; `reduced_damage` in `hits.py` |
| Effects | 3 | One rule, one place: the "each once" collectors, Dodge's loss, the ability modifier (CS-059), damage defenses, `is_down` | **Done** 2026-12-08 (R5) |
| Effects | 4 | Outcomes say whose rows they fire and how they read (CS-050, CS-049's `outcome`) | **Done** 2026-12-09 (R6): `outcomes.py` 163 → 436 lines, `firings.py` 364 → 249, `triggers.py` 628 → 573; DI-149 gone |
| Effects | 5 | Typed payloads: `PendingAttack` to `Fight/`, `TriggerRow.option` (CS-049) | Not started; with the UI plan's 5.4 attack slice |
| Effects | 6 | One type for "holds, doesn't, or ask the GM" | **Done** 2026-12-09 (R7): `judged.py` |
| Effects | 7 | Named values for the plans' tuples | **Done** 2026-12-09 (R8): `RollBonus`, `ExtraDamage`, `Uses` |
| Effects | 8 | Sight as a field, not matched text (CS-051) | **Done** 2026-12-09 (R9): `SightGate` |
| Effects | 9 | The effect record's duration and repeat save typed (CS-048) | **Done** 2026-12-09 (R10): the stored side; the request side is Q8 |
| Effects | 10 | Text built from values | Not started |
| Effects | 11 | Docstrings say what and when | Not started |
| Effects | 12 | Close the area: full suite, review, smells | Not started |

## Area: Combat/Effects/

**Files:** `Combat/Effects/` (10 modules, 3,186 lines: `modifiers.py` 1,089,
`triggers.py` 1,141, `active_effects.py` 484, the rest under 200), and the
importers of what moves (about 100 files across `Combat/`, `tests/` and the
skills' scripts). **Baseline commit:** `0d3be5bb`. **Claimed** 2026-12-08:
no uncommitted work in these files, and the effects plan has no step open
in them (it is on content: Phase 4.3, 9.10, 9.11).

**Safety net (Step 0, done 2026-12-08):**
- *Snapshot.* `effects_snapshot.py <repo> <out.jsonl>` (session scratchpad,
  `C:/Users/46768/AppData/Local/Temp/claude/s/822091652790/scratchpad/`;
  rebuild it from this recipe if the scratchpad is gone). It builds every
  campaign's party (`combatant_from_character`) and every monster and ally
  its encounters build (`combatant_from_stat_block`): 10 and 98. For each,
  under 53 states (nothing; each rules condition; each cover; each badge
  with modifiers that a spell's `combat_effects()` gives, its caster the
  Pirate), it writes the modifier labels, `attack_plan` both ways (5 ft.,
  30 ft., no attacker), `save_plan` for six abilities, `hit_plan` (weapon,
  unknown), `hit_notes`, `used_up_by_attack`, `armor_class_text` and notes,
  Speed, size, Hit Point maximum, defenses and `loses_dodge`. Each party
  member's real triggered rows fire for nine outcomes, a hit on them, coming
  damage and a drop. Synthetic `TriggerRow`s (every `TriggerEvent` times
  eight gate mixes that `CombatTrigger` accepts) fire for 14 outcomes at no
  distance, 5 and 30 ft., so every branch of `_firing`, `question` and
  `prompt` is read. It writes each firing's owner, target, row, mode, why,
  question and prompt. It looks names up at their old and new homes, so
  it runs across Steps 1 and 2 unchanged. 5,630 lines, 22 s, and two runs
  are byte-identical. Baseline: `effects_before.jsonl` beside it.
- *Tests* (851 passed, 51 s): `test_active_effects`,
  `test_always_on_modifiers`, `test_arena_lasting`,
  `test_arena_trigger_distances`, `test_attack_roll_triggers`,
  `test_badge_hit_triggers`, `test_before_damage_triggers`,
  `test_combat_modifiers`, `test_concentration_effects`,
  `test_effect_modifiers`, `test_failed_save_triggers`,
  `test_fight_effects_given`, `test_hit_by_triggers`,
  `test_hit_point_triggers`, `test_hit_triggers`,
  `test_initiative_triggers`, `test_spell_step_triggers`,
  `test_strike_triggers`, `test_turn_triggers`, `test_extra_damage`,
  `test_table_rolls`, `test_auras`, `test_arena_cover`, `test_arena_ranges`,
  `test_picker_rows`, `test_layering`, `test_combat_ui_structure`.
- *pyright:* `./typecheck.sh Combat/Effects`: 0 errors.

### Findings

Lines as of `0d3be5bb`.

| # | Problem | Where | Principle | Step |
|---|---------|-------|-----------|------|
| E1 | `modifiers.py` and `triggers.py` each do several jobs (roll plans, hits, AC, stats in use, defenses; outcomes, prompt records, firing rules) | `modifiers.py` 1,089 lines, `triggers.py` 1,141 | P10 | 1, 2 |
| E2 | Private names imported across modules: `_effects_with_modifiers`, `_label`, `_plan` | `triggers.py:53`, `hit_badges.py:15`, `roll_plans.py:14` | P10 | 1 |
| E3 | A function-level import dodges a cycle: `modifiers` imports `on_party_side` from `triggers`, which imports `modifiers` | `modifiers.py:536` | P10 | 1 |
| E4 | The "each once" collector is written three times; the generic one (`_counted_once`) serves only Speed and size | `modifiers.py:755`, `:853`, `:891` | P12 | 3 |
| E5 | Losing Dodge ("Incapacitated or Speed 0") is worked out in two places | `modifiers.py:164`, `:180` | P12 | 3 |
| E6 | `_ability_bonus` repeats `Fight/saves.ability_modifier_of` (CS-059) | `modifiers.py:749` | P12 | 3 |
| E7 | `_damage_modifier(kind: type)` checks an `isinstance` tuple and then `type(m) is kind`; `DEFENSE_WORDS` is searched with `next()` | `modifiers.py:1028`, `:1072` | P5, P9 | 3 |
| E8 | `is_down` says "down" and means dead; it reads the required `hp` and `max_hp` with defaults | `triggers.py:611` | P8, P11 | 3 |
| E9 | Whose rows an outcome fires, and on whom, is in three `isinstance`/event chains that must agree (CS-050): `_owner_of`, `_firing`'s first 45 lines, `_OWN`, plus `question` (96 lines) and `prompt` (49) | `triggers.py:676`, `:679`, `:966`, `:402`, `:500` | P9, P12 | 4 |
| E10 | `HitFiring.outcome: object`, and the `Outcome` union leaves out `DropOutcome` and `ComingDamage` (CS-049) | `triggers.py:386`, `:665` | P5 | 4 |
| E11 | `TriggerRow.option`, `PendingAttack.rider` and `.step` typed `object`, read through `isinstance` (CS-049) | `triggers.py:337`, `:312`, `:316` | P5, P10 | 5 |
| E12 | `TriggerRow` has 20 fields, groups of them only for some rows (restores; answers to a hit) | `triggers.py:320` | P9 | decided in 5 |
| E13 | Three-way answers with no type: `_gate_holds -> bool \| str`, `_asked` returns None, "" or text (no annotation), `_critical_hits_against` a 3-tuple | `always_on.py:132`, `triggers.py:919`, `modifiers.py:616` | P3, P4 | 6 |
| E14 | Values that travel together as positional tuples: `RollPlan.bonuses`, `HitPlan.extras` (its damage type as text), `TriggerRow.uses` (left, most), `reduced_damage`'s parts | `modifiers.py:222`, `:710`, `triggers.py:335`, `:1129` | P4, P3 | 7 |
| E15 | The map settles sight by matching a modifier's `when` text against `_SIGHT_WHENS`, then `getattr(sight, side[0])` (CS-051) | `modifiers.py:458-481` | P5 | 8 |
| E16 | `ActiveEffect.duration` and `.repeat_save` are bare `dict` in four shapes, told apart by probing keys (CS-048) | `active_effects.py:92`, `:274`, `:344` | P3, P4, P5 | 9 |
| E17 | `active_effects(char)` returns the live list or a throwaway `[]`, and `set_duration` mutates what it returns; `.get` with defaults on keys the record always has | `active_effects.py:117`, `:328`, `modifiers.py:152`, `:542` | P12, P5 | 9 |
| E18 | Text glued from fragments: `f" if {when}" if when else ""` five times; `" ".join(amount.split())` patching a double space the line itself made; `"".join(f" + {a.short_name}" ...)` twice; `_a` and `_and` copied in `Fight/gates.py:53` and `arena_mixin.py:1982` | `modifiers.py:244`, `:698`, `:784`, `:846`, `triggers.py:91`, `:425`, `:436`, `:504`, `:607`, `roll_modes.py:31` | P7 | 10 |
| E19 | Docstrings carry plan history (21 hits: "step 3.5", "Phase 6", "DI-068", "R125", "Q42", "plan principle 8", "arena plan step 28"); `roll_plans.py`'s header describes a split half done | every module | P11 | 11 |

Not in scope (and why):
- **CS-052** (a save's ability as short-name text): the text is made and
  read in `Fight/` and the UI. `_applies` and `save_plan` take `Ability`
  when the Fight area changes their callers.
- **CS-053** (size as text for players and Wild Shape forms): fixed where
  the dict is built (`PlayerCombatant.py`, `WildShape.py`, the loose-modules
  area). `_stored_size`'s `try`/`except` goes then.
- **CS-056**'s copies are in `Arena/` (the Arena area). Only `is_down`'s
  name is here (E8).
- **Typing `char` as `Combatant`** (85 `char: dict` parameters): the
  `Combatant` TypedDict is the UI plan's, and its R8 moved annotating
  signatures to its step 5. Its callers build plain `dict`s
  (`combatant_from_stat_block -> dict`), so the annotation has to start
  there.
- **`Source = Condition | str`**: a closed union of the enum and a name,
  read in two helpers (`source_label`, `whose_label` after Step 1). A wrapper
  type would reach all six readers of `modifiers_on` for nothing they need.
- **`upgrade_old_keys`**: old logs still go through it (`Fight/log.py:100`,
  `ending_conditions`). It stays. Step 9 only gives it the typed records.

### Step 1: Split `modifiers.py`

**Goal:** E1 (its half), E2, E3. A pure move: no line of logic changes.
- **Modules** (the UI plan's 9a sketch, with the code's seams):
  `modifiers.py` keeps what a combatant has: `held_conditions`,
  `has_condition`, `cover`, `COVER_RULES`, `AURAS_KEY`, `Source`, the badge
  pairs, `loses_dodge`, `effect_modifiers`, `modifiers_on`,
  `rolled_modifiers`, plus the helpers that both `roll_plans` and `hits`
  need: the labels (`_label`, `_whose`) and the attacker-distance helpers
  (`asks_distance`, `settled_by_distance`, `_at_distance`).
  `roll_plans.py` gets the attack plan beside its save plan: `RollPlan`,
  `bonus_reminder`, `_plan`, `attack_plan` and its sight and by-caster
  helpers, and `used_up_by_attack`. `hits.py` gets `hit_notes`,
  `makes_critical_hit`, `hit_extras`, `extra_text`, `HitPlan` and
  `hit_plan`. `armor_class.py`, `stats_in_use.py` (Hit Point maximum, Speed,
  size) and `defenses.py` (Resistance, Immunity, Vulnerability, condition
  immunity) get what their names say. `on_party_side` moves from
  `triggers.py` to a new `sides.py`, which both import at the top (E3).
- **A private name used by a sibling becomes public**, under a name for what
  it gives: `_effects_with_modifiers` → `counted_badge_modifiers`, `_label`
  → `source_label`, `_whose` → `whose_label`, `_plan` → `roll_plan`,
  `_at_distance` → `at_distance_label`.
- **Importers change in the same commit** (about 50 files), rewritten by a
  scratchpad script that parses the imports, never a regex over the repo,
  and skips `.claude/` and `.git/`. The `combat-effects` skill's script and
  docs, and the living sections of the effects plan, follow. Their
  revisions are history and stay as written.
- *Rejected:* `modifiers.py` re-exporting the moved names. It would keep
  the importers as they are, but readers couldn't tell where a name lives,
  and the move would never finish. *Rejected:* a `modifiers/` package (the
  UI plan's Q7: flat siblings).
- `tests/test_combat_ui_structure.py`: `modifiers.py` comes off
  `LONG_FILES`. The UI plan's 9a row and its Status say this step did that
  part.

**Verify:** each moved function's AST is identical to the old one, apart
from renamed names (as the UI plan's R14 did); the snapshot is
byte-identical; the tests; `./typecheck.sh Combat` is clean.
**Status:** done (2026-12-08, R3). 114 of 115 moved definitions have an
identical AST after the renames. The one that differs is
`_by_allies_against`, whose only change is that its function-level import
is now at the top of `roll_plans.py`. The snapshot is byte-identical. The
area's tests plus every test file the move touched pass (1,189). pyright
on `Combat/` gives the one error it had before (DI-149), and on the touched
tests the same 51 errors as at HEAD, none about imports. 44 importers were
rewritten by `rewrite_imports.py`, which parses each file's imports (session
scratchpad, with `split_modifiers.py` and `ast_compare.py`).

### Step 2: Split `triggers.py`

**Goal:** E1 (its half). A pure move.
- `outcomes.py`: the ten outcome records (`AttackOutcome` ...
  `ComingDamage`), `Outcome` and `still_hits`. `firings.py`: what the
  window asks and shows: `Firing`, `HitFiring`, `TriggerRow`,
  `TriggerMode`, `TriggerChoice`, `OpportunityAttack` and, until Step 5,
  `PendingAttack`. `triggers.py` keeps the firing rules: `turn_firings`
  (renamed from `firings`, which the module would shadow; 2 importers),
  `outcome_firings`, `hit_by_firings`, `attack_roll_firings`,
  `badge_hit_firings`, `kind_fits`, `is_down`, `reaction_lack` and the
  private gates. `reduced_damage` goes to `hits.py`.
- R2: the UI plan's sketch named these `trigger_rows.py` and
  `hit_firings.py`. `Effects/trigger_rows.py` would clash with
  `Fight/trigger_rows.py` (the structure test's `NAME_CLASHES` ratchet), and
  one module for the asking records reads better than splitting them by
  which event made them.
- Importers (about 50 files) as in Step 1. `triggers.py` comes off
  `LONG_FILES`.

**Verify:** as Step 1.
**Status:** done (2026-12-08, R4). All 47 moved definitions have an
identical AST (`TriggerChoice`'s source is byte-identical; the comparison
first flagged it only because its script renamed "firings" in prose too).
The snapshot is byte-identical. The area's tests plus every touched test
file pass (1,258). pyright on `Combat/` gives DI-149 only, as before. 42
importers were rewritten; `damage_firings.py`'s relative import by hand.

### Step 3: One rule, one place

**Goal:** E4-E8.
- `counted_once(char, kinds)` (Step 1's `_counted_once`, taking a tuple of
  classes) serves AC (cover left out), Hit Point maximum (the `rolled`
  ones), Speed and size. `_own_armor_modifiers` and `_hit_point_changes`
  become one-line filters over it, or go.
- `_loses_dodge(char, pairs)` holds the rule once; `loses_dodge` and
  `counted_badge_modifiers` call it. `_armor_class_steps` reads the cover's
  bonus once.
- `ability_modifier_of` moves down from `Fight/saves.py` to
  `Combat/Effects/ability_scores.py`. `armor_class.py` and `saves.py` both
  use it; the five UI importers import it from there (CS-059). Its rule
  (no `isinstance` guard; a missing score is 0) is the one kept, since
  every stored score is an `int`. Check that first in `combatant.py`.
- Defenses: `_damage_modifier(char, kind: type[Resistance] |
  type[DamageImmunity] | type[Vulnerability], ...)` with a plain
  `isinstance(m, kind)`. Check that none of the three subclasses another,
  which is what `type(...) is` guards against. `DEFENSE_WORDS` becomes a
  dict looked up by `type(m)`.
- `is_down` → `has_died`. It reads `char["hp"]` and `char["max_hp"]`, which
  `Combatant` requires. If a test builds a dict without them, the test
  gets the key, not the function a default.

**Verify:** snapshot identical; tests; pyright.
**Status:** done (2026-12-08, R5). The snapshot is byte-identical. The
area's and the related UI tests pass (1,897 in 46 files). pyright on
`Combat/` gives DI-149 only. No test built a dict without `hp`, so
`has_died`'s plain reads broke nothing.

### Step 4: Outcomes say whose rows they fire and how they read

**Goal:** E9, E10 (CS-050; CS-049's first part).
- **Recommended:** an abstract frozen base `TriggerOutcome(ABC)` in
  `outcomes.py` that every outcome record extends. Each record says, in one
  place: `rows_owner` (whose rows come with it), `sides(trigger) -> Sides |
  None` (the owner and target of a row with that trigger, None when this
  outcome doesn't fire it, its own gates included: damage taken > 0, the
  `after` row, a hit or a miss), and the question's head and the prompt's
  note ("Kivi hits Ogre (Large)", "on a hit"). A hit seen from the creature
  hit becomes its own record, `HitByOutcome(attack)`. That replaces the
  `before_damage` flag, which is the one place the chains disagree today.
  `_owner_of`, `_OWN` and the top of `_firing` go. `question` and `prompt`
  assemble what the outcome and the row say. Adding an outcome becomes one
  class.
- `HitFiring.outcome: TriggerOutcome`, required: every `HitFiring` is built
  in `Combat/Effects/` (none elsewhere at `0d3be5bb`), each with its
  outcome. The fallback texts for a missing outcome ("Damage would drop
  ..."), which only a missing outcome reached, go. If a test builds one
  without an outcome, it passes the outcome it means.
- *Rejected:* a `match` on the class in one function (still a chain, now
  one, but a new outcome is still edits in two places); a table keyed by
  class (a dict standing in for methods).
- **Probe first** (scratchpad, Python and pyright): a frozen dataclass that
  extends an ABC with abstract properties, its subclasses frozen dataclasses
  with fields, and `Sides | None` narrowing.

**Verify:** snapshot identical (the synthetic rows read every event); the
trigger tests; pyright.
**Status:** done (2026-12-09, R6), with no `HitByOutcome`: `_firing` takes
the owner whose rows it reads and fires only when `sides(trigger).owner`
is that owner. The snapshot is byte-identical. 1,492 trigger, effect and
structure tests pass. pyright on `Combat/` is clean (DI-149 was the
`answers` type this step changes).

### Step 5: Typed payloads

**Goal:** E11, E12 (CS-049's rest). **Waits for, or goes in, the UI plan's
5.4 attack slice**, which is moving the attack roll's resolution, where
`PendingAttack` lives.
- `PendingAttack` moves to `Combat/Fight/` beside `Step`, typed `rider:
  CustomEffect | None`, `step: Step | None`. Only the window uses it.
- `TriggerRow` becomes generic in its option, `TriggerRow[Option]`.
  `Combat/Effects` never reads `option`, and `Fight/` builds and reads
  `TriggerRow[EffectOption]`, so the `isinstance(row.option, EffectOption)`
  readers go. *Rejected:* moving `EffectOption` down into `Effects/` (the
  picker's records don't belong under the rules); a Fight-side wrapper
  record (every rows reader would unwrap it, and `rows_of` returns rows).
  **Probe first:** a generic frozen dataclass with a defaulted, non-compared
  field.
- E12: with the option typed, decide whether the restore fields (`heals`,
  `regains`, `regainable`) and the hit-answer fields (`armor_bonus`,
  `damage_reduction`, `on_self`) read better as two small records. Write
  the decision here either way.

**Verify:** snapshot identical; the trigger and UI trigger tests; pyright
on `Combat/`.
**Status:** not started.

### Step 6: One type for "holds, doesn't, or ask the GM"

**Goal:** E13.
- `Combat/Effects/judged.py`: `Judged(holds: bool, ask: str = "")`, frozen,
  with `RULED_OUT` and `HOLDS`, and `Judged(True, "the effect is magical")`
  for what the GM decides. `_gate_holds` and `_asked` return it; their
  readers test `.holds` and `.ask`. `_critical_hits_against` returns named
  records (label, modifier, `holds: bool | None`, where None means the
  GM's).
- *Rejected:* `Optional[str]` (None, "" or text: the same convention, only
  typed); an enum plus a text (two fields anyway).

**Verify:** snapshot identical; tests; pyright.
**Status:** done (2026-12-09, R7) as designed. The record is
`CriticalHitReading` in `hits.py`. The snapshot is byte-identical. 1,525
trigger, effect, save, modifier and structure tests pass. pyright on
`Combat/` is clean.

### Step 7: Named values for the plans' tuples

**Goal:** E14.
- `RollPlan.bonuses: tuple[RollBonus, ...]` (`label`, `amount`);
  `HitPlan.extras: tuple[ExtraDamage, ...]` (`label`, `amount`,
  `damage_type: DamageType`, with its readers in `Fight/` and `use_cast/`
  changed); `TriggerRow.uses: Uses | None` (`left`, `most`).
  `reduced_damage`'s parts take whatever `Fight/attacks.py` carries damage
  parts as. Check that first, and leave it if `Fight/` has no type of its own.
- Check that none of these is written to a log. They are read in memory
  only at `0d3be5bb`.

**Verify:** snapshot identical; tests; pyright on `Combat/`.
**Status:** done (2026-12-09, R8). The snapshot is byte-identical against
a new baseline: it now prints plans as their fields and the three records
as lists, so the old tuples and the new records read alike. 1,865 related
tests pass. pyright on `Combat/` is clean, and on `tests/` it gives the
same 203 errors as HEAD.

### Step 8: Sight as a field, not matched text

**Goal:** E15 (CS-051). Reaches into `Model/Content/` (`CombatModifiers.py`,
`RulesConditions.py`) and the spells that use the phrases (Faerie Fire).
Check the effects plan's open steps before starting.
- `SightGate(whose, sees: bool)`, `whose` an enum (`ATTACKER`, `TARGET`), as an optional
  `sight` field on `D20Mode` and `AttacksAgainst`. Invisible, Blinded and
  Faerie Fire set it, and their `when` keeps only what the GM judges.
  `_as_seen` builds a gate instead of `_TARGET_SEES`. `_settled_by_sight`
  reads `modifier.sight` and picks `sight.attacker` or `sight.target` with
  an `if`. `_SIGHT_WHENS` and the `getattr` go.
- **Old logs:** badge modifiers are saved through `modifier_to_dict`. At
  load, `modifier_from_dict` maps the five old phrases to the gate, once.
  That is the only place the phrases stay.

**Verify:** snapshot identical; a test that a record saved with the old
phrase loads as the gate; the `combat-effects` skill's check script; pyright.
**Status:** done (2026-12-09, R9), with a simpler gate than designed. The
Effects snapshot is byte-identical. The picker-row snapshots change in 7
files, each only Faerie Fire's `"when": "the attacker can see it"` written
as `"sight"` with the same phrase. The check script says OK. pyright on
`Combat/` and `Model/` is clean.

### Step 9: The effect record's duration and repeat save typed

**Goal:** E16, E17 (CS-048's stored side).
- TypedDicts `TimerDuration` (`time_left`, `duration`, `ticks_on`),
  `TurnDuration` (`until`, `of`, `turns_left`, `text`) and
  `RepeatSaveRecord`; `ActiveEffect.duration: TimerDuration | TurnDuration
  | None`. The JSON doesn't change, so logs load as before. Readers narrow
  with `"time_left" in duration`. **Probe first** that pyright narrows a
  TypedDict union that way.
- `active_effects()` stays a reader. Writers (`set_duration`,
  `effect_for`) work on `char[KEY]` itself. Required keys are read with
  `[]`, after `upgrade_old_keys` has given every record all of them.
- The request side (`{"seconds": n}` / `{"until", "of"}` from `CustomEffect`
  and the dialog) is Q8.

**Verify:** snapshot identical; `test_active_effects`; reopening each
campaign's logs (a scratchpad check that every `CombatLogs/*.json` loads
and its effects tick); pyright.
**Status:** done (2026-12-09, R10). The snapshot is byte-identical. 1,293
effect, duration, save, condition and turn tests pass. The scratchpad
check reads every combatant in the campaigns' logs (13, with 9 timers, 2
turn durations and 3 repeat saves), upgrades it, ticks each duration and
reads each save. pyright on `Combat/` is clean.

### Step 10: Text built from values

**Goal:** E18. Small text functions, each with a docstring example (where
they live is Q6), for "a"/"an", an "and" list, an "if" clause and the
abilities added to a base ("13 + DEX"). The parts are listed and joined.
Nothing patches text it wrote. `_a` in `Fight/gates.py` and `_and` in
`arena_mixin.py` switch in their own areas.

**Verify:** snapshot identical (every question, prompt and note is in it).
**Status:** not started.

### Step 11: Docstrings say what and when

**Goal:** E19. Last, so each module's header is written once, after the
moves. History goes to the plans: step numbers, DI, R and Q ids.

**Verify:** tests; the `agent-index` and skill scripts still find what they
point at.
**Status:** not started.

### Step 12: Close the area

Full suite; a `code-reviewer` pass on the area's commits; close CS-048,
CS-049, CS-050, CS-051 and CS-059 with `smells.py`; this area's row is
**Done**.

## Area template

Copy this section for an area when it is taken on.

```markdown
## Area: <folder or modules>

**Files:** ...  **Baseline commit:** ...  **Safety net:** <goldens, snapshot script, tests>

### Findings

| # | Problem | Where | Principle | Step |
|---|---------|-------|-----------|------|
| A1 | ... | file.py:123 | P3 | 1 |

Not in scope (and why): ...

### Step 1: <title>

**Goal:** A1, A2.
- Recommended design, with the alternative rejected and why.
- Callers that change.

**Verify:** what must stay identical, which tests, typecheck folder.
**Status:** not started.
```

## Decisions

1. **The principles above are the yardstick** (the user, 2026-12-07: clean,
   readable, well designed beats short and hacky, even at the cost of more
   code and refactoring).
2. **No feature or agent branches, no worktrees** (the user, 2026-11-10):
   every step lands in the main checkout and is pushed to origin main.
3. **`Combat/Effects/` first, then `Combat/Arena/`** (Q2, settled by its
   own rule: main session, 2026-12-08, R1). Effects has the most signals per
   1,000 lines (52), 8 open code smells, and overlaps the UI plan only in
   its step 9a, which Effects' Steps 1 and 2 now do. Arena comes next
   (44, two smells, names only). `Fight/` waits for the UI plan's 5.4. The
   user can reorder.

## Open questions

- **Q1. dataclasses or attrs for new types in `Combat/`?** `Combat/` uses
  stdlib dataclasses almost everywhere (37 files against 1 using attrs),
  while `Model/Content/` (CombatEffect and its parts) uses attrs.
  *Suggestion:* dataclasses in `Combat/`, attrs where a type extends one in
  `Model/Content/`. Don't convert existing types only for consistency.
- **Q2.** Settled: Decision 3.
- **Q3. The combatant dict.** A fight's combatants are dicts typed by the
  UI plan's `Combatant` TypedDict (its step 2). P4 asks for objects. Is a
  combatant class in scope for this plan, or the UI plan's?
  *Suggestion:* the UI plan's, since it touches every module. This plan
  works with the TypedDict as it is.
- **Q4. How strict is "behaviour doesn't change"?** A `repr` or a debug
  string may change (as MonsterAbilities' `repr` did). *Suggestion:* yes for
  `repr`, logging text and tool output that nothing reads back. No for
  anything the GM sees, a log holds or a golden records, unless the step
  lists it.
- **Q5. Who does an area's steps?** *Suggestion:* the main session for the
  pure moves (Effects' Steps 1-2: scripted, checked by AST and the
  snapshot), and `combat-simulator` (opus) for the design steps, one at a
  time, each briefed with its step's text, the snapshot recipe and the
  off-limits files.
- **Q6. Where do the plain-English text helpers live?** `_a` ("a"/"an") and
  `_and` (an "and" list) are copied in `Effects/`, `Fight/gates.py` and
  `arena_mixin.py`. MonsterAbilities' `StatBlockText.joined` is the same
  kind of helper. *Suggestion:* a small `Core/Wording.py` (`a_or_an`,
  `and_list`, `joined`): they are English, not combat, and three packages
  need them. `StatBlockText` imports `joined` from it. The alternative,
  `Combat/Effects/wording.py` (Effects is the lowest Combat package), puts
  English under the rules.
- **Q7. Does the Effects area reach into `Model/Content/`?** Step 8 (sight as
  a field) changes `CombatModifiers.py`, `RulesConditions.py` and a spell.
  *Suggestion:* yes, as one step, since the reader is in `Effects/` and
  the meaning of the content doesn't change. Check the effects plan's open
  steps first.
- **Q8. A requested duration (`CustomEffect.duration`, `EffectOption.until`)
  as a record?** CS-048's request side is a dict (`{"seconds": n}`,
  `{"until", "of": "source" | "target" | "current"}`) or a `(str, str)`
  tuple, made in `Fight/` and the dialog. *Suggestion:* a frozen
  `DurationRequest` in `active_effects.py` (where `duration_entry` reads
  it), with `of` a `StrEnum`, if `CustomEffect.duration` is never written
  to a log. If it is, it waits for the Fight area, which owns how a
  `CustomEffect` is logged.

## Revisions

- 2026-12-07: skeleton written from the MonsterAbilities cleanup (Steps 0-10).
  Principles P1-P12, the Signals table, the process and the area list.
  No area is inventoried yet.
- 2026-12-08, R1: Q2 settled by counting. A scratchpad script counts the
  Signals table's patterns per area (per 1,000 lines: Effects 52, Fight 49,
  Arena 44, CombatUIQt 38, loose 21, Tools 12, Campaigns 2). It also
  counts open code smells (Effects 8, Arena 2). Effects comes first
  (Decision 3). The Areas table now has the counts.
- 2026-12-09, R10: Step 9 done, with two changes from its design.
  `TimerDuration`'s `duration` and `ticks_on` are `NotRequired`, not
  filled in by `upgrade_old_keys`: a timer kept from before
  active_effects may lack them, and the card and `tick` already read them
  with `.get`. So that stays one honest type rather than a second upgrade
  step. Old timers are cast to `Duration` where they're read, with a
  comment. `RepeatSaveRecord`'s `on_damage` and `on_fail` are
  `NotRequired` as the module docstring says; `reminder` asserts
  `on_damage` is there before reading it. `set_duration` reorders
  `char[KEY]` itself, not what `active_effects()` returned.
  `ending_conditions` reads `["also"]`, and Effects reads `caster`,
  `source` and `modifiers` with `[]` (`hits.py`, `modifiers.py`,
  `roll_plans.py`, `triggers.py`). The spells' timers
  (`char["active_spells"]`, `Fight/spells.py`) are another record, left
  to the Fight area. The `.get`s in `Fight/` and the UI stay too.
- 2026-12-09, R9: Step 8 done, with one change from its design. The gate
  is one `SightGate(StrEnum)` whose values are the four phrases, with
  `attackers` and `sees` properties, instead of `SightGate(whose, sees)`
  with an enum inside. An enum field is written and read by
  `modifier_to_dict` / `modifier_from_dict` as every other one is (no new
  case in either), a saved record still reads as the phrase, and the text
  the GM sees when the map can't settle it is the value itself. `sight` is
  the last field of `D20Mode` and `AttacksAgainst`, so no positional call
  moves. `_settled_by_sight` settles what the map knows. `_plan` turns a
  `sight` still left into a `when` (`_sight_asked`, as `_distance_asked`
  does for a distance), so a `sight` can't be counted by mistake on any
  roll. Dodge's `_TARGET_SEES` is `SightGate.TARGET_SEES`: it is only built
  when the map knows the target doesn't see, so its text is never shown.
  No combat log holds a sight phrase as a modifier's `when` (three hold
  Faerie Fire's rules text), but `modifier_from_dict` still maps one, and a
  test reads one back.
- 2026-12-09, R8: Step 7 done, with two changes from its design. `Fight/`
  has no damage part type of its own (`list[tuple[int, str]]` throughout),
  so `reduced_damage` stays as it is. `Uses` reaches one step further than
  `TriggerRow`: `effect_options.feature_uses` and `_trigger_row_uses`,
  which make the pair, return a `Uses` too, so the pair has one shape from
  where it's counted to where it's read. `ExtraDamage.damage_type` is a
  `DamageType`, and `roll_extra_damage` turns it into the damage part's
  text. None of the three records is logged. The tests that compared
  bonuses, extras and uses with tuples now build the records.
- 2026-12-09, R7: Step 6 done as designed. `Judged` and its two constants
  are in `Combat/Effects/judged.py`. `_gate_holds` and `_asked` return it,
  and `settled_saves`, `_firing` and `badge_hit_firings` read `.holds` and
  `.ask`. `settled_saves` joins the modifier's own `when` and the GM's
  question as parts instead of choosing between two f-strings.
  `_critical_hits_against` returns `CriticalHitReading` records. Its
  `holds` stays `bool | None`, as the design said: a `Judged` there would
  need `holds and not ask` in `makes_critical_hit`, which reads worse than
  None. Step 5 was skipped for now: it still waits for the UI plan's 5.4
  attack slice.
- 2026-12-09, R6: Step 4 done, with one change from its design. There is no
  `HitByOutcome`. `_firing(outcome, row, owner, ...)` takes the creature
  whose rows it reads, and a row fires only when `outcome.sides(trigger)`
  makes that creature its owner. An `AttackOutcome` gives the creature hit
  as the owner of HIT_BY rows and the attacker as the owner of HIT, MISS
  and HIT_OR_MISS rows, so `outcome_firings` (the attacker's rows) never
  fires HIT_BY and `hit_by_firings` (the target's rows) never fires HIT:
  what `before_damage` decided, without the flag. A wrapper would have
  made a HIT_BY firing's `outcome` something other than the
  `AttackOutcome`, and `picked_effect` reads that. The restore check for
  ROLLS_INITIATIVE stays in `_firing`, keyed on the trigger's event. `_OWN`
  became the class attribute `on_itself`. The three `answers:` parameters
  outside Effects (`Fight/picked.py`, `conditions_mixin.py`, `state.py`)
  take `TriggerOutcome | None`, since a firing's outcome can be any of the
  ten records (DI-149). The `Outcome` union stays, for what
  `outcome_firings` is given.
- 2026-12-08, R5: Step 3 done, with one change from its design.
  `counted_once(char)` takes no kinds: it returns every modifier counted
  once, and each reader keeps its kinds with `isinstance` in a
  comprehension. A probe showed pyright rejects a union (`ArmorClass |
  ArmorClassBase | ArmorClassMinimum`) passed as `type[K]`, and narrows
  `[(l, m) for l, m in counted_once(char) if isinstance(m, Speed)]` to
  `list[tuple[str, Speed]]`. So there is one collector and no TypeVar, and
  filtering after counting once keeps the same pairs in the same order. AC
  and damage defenses name their unions (`ArmorModifier`,
  `DamageDefense`). `ability_modifier_of` is in
  `Combat/Effects/ability_scores.py`, and `Fight/saves.py` and four UI
  modules import it from there.
- 2026-12-08, R4: Step 2 done as designed. `firings()` became
  `turn_firings()` in its two callers (`turn_panel_mixin.py`,
  `test_turn_triggers.py`). The word in prose and the `firings` parameters
  stay. `turn_panel_mixin.py` stays at its 1,149-line cap. The rewriter only
  handles absolute imports, so `damage_firings.py`'s relative import of
  `.triggers` was split by hand.
- 2026-12-08, R3: Step 1 done, with four changes from its design.
  `_plan` stays private: `save_plan`, its only user outside the module, is
  now in the same module as it. `tests/test_combat_modifiers.py` imported
  `combine_modes` through `modifiers.py`, which had it only because it
  imported it from `roll_modes`, so the test now imports it from
  `roll_modes`. `turn_panel_mixin.py`'s cap in the structure test goes 1,148 →
  1,149: three imports where one was, a move and not new code, with a
  comment as in the dice plan's precedent. Two stale references fixed on the
  way: `sight.py` named `modifiers.attack_plan`, and
  `Model/Content/CombatModifiers.py` put `SaveAgainst` in `modifiers.py`
  (it is in `always_on.py`). The living sections of the other plans already
  named no moved function by its old module, and their revisions stay as
  history.
- 2026-12-08, R2: Effects claimed. Step 0 done (snapshot, 851 tests,
  pyright clean), findings E1-E19, Steps 1-12 designed. The UI plan's 9a
  split of `modifiers.py` and `triggers.py` becomes Effects' Steps 1-2, so
  only one plan has those files open. Its sketch's `trigger_rows.py` would
  clash with `Fight/trigger_rows.py`, so the records go to `firings.py`
  instead. `roll_plans.py` already holds `save_plan`, which is the 9a split
  of `modifiers.py`, started and never finished.

## Discovered issues

(ids of `discovered-issues` entries found while working through this plan)
