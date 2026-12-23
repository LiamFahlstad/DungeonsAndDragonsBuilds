# Plan: clean, well-designed code under combat/

A living plan for giving `combat/` the treatment
[monster-abilities-cleanup-plan.md](monster-abilities-cleanup-plan.md) gave
`engine/creatures/monster_abilities/`: code that works and reads cleanly, with
no tricks, hacks or conventions held up by hope.

It holds the process, the areas and their findings and steps, filled in
when someone takes an area on (see **Areas**). The principles and signals
it works by are the repo's coding guidelines, in the `coding-guidelines`
skill (see **Principles and signals**).

## Goal

The user (2026-12-07), on the MonsterAbilities cleanup: "Rather have readable,
clean, well designed, maintainable, understandable code that requires
refactoring and more code rather than having hacky, weird, difficult to
understand code." And afterwards: "I really like the clean code improvements
you made here", asking for the same treatment across `combat/`.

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
- **A principle that proves wrong or incomplete** gets revised in the
  `coding-guidelines` skill, with a Revision here saying why.
- **Keep the overhead low** (the user, 2026-11-10): between edits, run the
  test files a step touches, and run the full suite once per area.

## Relation to the other plans

- [combat-ui-refactor-plan.md](../active/combat-ui-refactor-plan.md) is about **where
  code lives**: the Qt-free `combat/fight/` core, files split by job, mixins
  into views, folders and names. This plan is about **how the code inside a
  module is designed**: data shapes, construction, what the type checker
  can see, how text is built. The two complement each other.
- **They never edit the same file at the same time.** An area of this plan
  whose files the UI plan is still moving (its steps 5-7, 9b, 10b, 12)
  waits for that step, or goes in between its slices. Before an area
  starts, check both Status tables and `git status`.
- [getattr-cleanup-plan.md](../active/getattr-cleanup-plan.md) covers literal
  `getattr`/`hasattr` probes, and its guard test lists the remaining ones.
  This plan doesn't redo that work. It applies P5 to whatever that plan
  left.
- [Notes/code-smells.md](../code-smells.md) is the shared inventory. An area's
  findings start from its entries.

## Principles and signals

The principles (P1-P16) and the Signals table are the repo's coding
guidelines and live in one place: the `coding-guidelines` skill
([.claude/skills/coding-guidelines/SKILL.md](../../.claude/skills/coding-guidelines/SKILL.md)),
which every agent that writes or reviews code preloads (Decision 4). This
plan's findings name them by number. A principle that proves wrong or
incomplete is revised there, with a Revision here saying why. An area's
inventory starts by grepping the skill's Signals table: each hit is a
question for the area's findings table, answered there.

## Process for each area

1. **Claim it.** Set the area's row to *in progress* with the date and its
   files. Check the UI plan's Status for overlap, and `git status` for other
   agents' uncommitted work in those files.
2. **Safety net.** Before any change, pick what proves a step changed nothing
   by accident: the area's goldens (`tests/combat/fight/picker/test_picker_rows.py`, the build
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

The skill's **Changing existing code safely** section applies to every step
(behaviour kept unless a step lists it, moves apart from design apart from
fixes, import paths, verification). In `combat/` that means:

- **Logs stay readable.** Old encounter logs must still open. A change to
  anything that is written to a log (`combat/EncounterLogs.py`,
  `combat/fight/log.py`) says how old logs load.
- **Layering:** `tests/codebase/test_layering.py` (imports point down; no
  `TYPE_CHECKING` blocks) and the UI plan's structure ratchets
  (`tests/codebase/test_combat_ui_structure.py`) keep passing.
- **Generated files are never hand-edited:** a plain `content/monsters/cr_*/monsters.py`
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
| `combat/arena/` | 13 files, ~3,600 lines | 44 | step 12 (names) only | **Done** (2026-12-09, R25): 17 files, 3,993 lines |
| `combat/lasting_effects/` | 10 files, ~3,200 lines | 52 | step 9a (splits `modifiers.py`, `triggers.py`), step 12b (`Effects/` name, Q17) | **Done but Step 5** (2026-12-09, R13): 19 files, 3,527 lines, 46.8 signals /kloc; Step 5 waits for the UI plan's 5.4. Q8's request-side duration done 2026-12-15: `ForSeconds` / `UntilTurn` in `active_effects.py` |
| `combat/fight/` | 39 files, ~10,000 lines | 49 | step 5.4 is still moving code in | Not inventoried, but for its picker (next row) |
| `combat/fight/`'s picker (`effect_options.py`, `weapon_rows.py`, `trigger_rows.py`, `row_notes.py`) | 4 files, 2,278 lines | in `Fight/`'s | none: 5.4 reads it, between slices | **Done** 2026-12-14 (R50-R54): now `combat/fight/picker/`, 13 modules |
| `combat/` loose modules (`Summons.py`, `EncounterLogs.py`, `EncounterDifficulty.py`, `WildShape.py`, `Combatants.py`, `EncounterConfig.py`, `PlayerCombatant.py`, `PlayerLog.py`, `PartyAllies.py`, `Scenario*.py`, `Campaign.py`, `LogFiles.py`, `Definitions.py`) | 16 files, ~3,100 lines | 21 | step 10b moves them into packages: this area's Step 1 does it (R26) | **Done** (2026-12-13, R37): `Logs/`, `Encounters/`, `Data/` (14 files) and three `Fight/` modules, 3,037 lines |
| `campaigns/` | 7 files, ~500 lines | 2 | step 10 touches its content | **Done** (2026-12-13, R48): 4 files, 499 lines (the three `campaign.py` gone) |
| `combat/tools/` | 9 files, ~2,900 lines | 12 | step 11f, step 12 | **Done** (2026-12-13, R45): 10 files, 3,146 lines (`monster_stats.py` new) |
| `combat/ui/` | 44 files, ~19,400 lines | 38 | steps 6, 7, 9b, 10d own its structure | Not inventoried; after the UI plan's step 7 |
| `content/monsters/` (hand-maintained files only: `monsters_homebrew.py`, the marked `monsters.py`) | content | not counted | none | Not inventoried; content, mostly out of scope |
| `engine/creatures/monster_abilities/` | done | | none | Done: [monster-abilities-cleanup-plan.md](monster-abilities-cleanup-plan.md) |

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
| Effects | 10 | Text built from values | **Done** 2026-12-09 (R11): `utils/wording.py` (Q6) |
| Effects | 11 | Docstrings say what and when | **Done** 2026-12-09 (R12) |
| Effects | 12 | Close the area: full suite, review, smells | **Done** 2026-12-09 (R13), all but Step 5 and Q8 |
| Arena | 0 | Safety net: snapshot, test and pyright baseline | **Done** 2026-12-09 |
| Arena | 1 | Split `arena.py` by job; `monster_action_range` to `Fight/` | **Done** 2026-12-09 (R15): `arena.py` 828 → 212 lines beside `movement.py` 171, `placement.py` 144, `reach.py` 142, `walking.py` 190; `grapples.py` 103 → 153 |
| Arena | 2 | One rule, one place: out of the fight (CS-056), speed fields, the nearest free cell, distance from another anchor, a footprint's middle, reach numbers | **Done** 2026-12-09 (R16) |
| Arena | 3 | The walk search in named parts | **Done** 2026-12-09 (R17): `_walk_search` 115 → 35 lines over `_Walker`, `StepInto`, `WalkSearch` |
| Arena | 4 | Closed sets as enums | **Done** 2026-12-09 (R18): `Ground`, `Light`, `SpeedMode`; `AreaCover`, `AreaTiming`, `AreaSight` used as themselves |
| Arena | 5 | Named records for the tuples; cover without `__bool__` | **Done** 2026-12-09 (R19): `Obscured`, `KeptArea`, `AreaName`, `Entered`; `CoverReading.gives_cover` |
| Arena | 6 | The kept-area record typed; old records upgraded where a fight loads | **Done** 2026-12-09 (R20): `AreaRecord`; `Fight/log.upgrade_kept_areas` |
| Arena | 7 | Types, not names: weapons, Polearm Master, Vision | **Done** 2026-12-09 (R21) |
| Arena | 8 | Map files fail loudly (Q9) | **Done** 2026-12-09 (R22, Decision 5) |
| Arena | 9 | Text built from values | **Done** 2026-12-09 (R23): `plural`, `name_with_note` in `utils/wording.py` |
| Arena | 10 | Docstrings say what and when | **Done** 2026-12-09 (R24) |
| Arena | 11 | Close the area: full suite, review, smells | **Done** 2026-12-09 (R25) |
| Loose | 0 | Safety net: snapshot, test and pyright baseline | **Done** 2026-12-09 |
| Loose | 1 | Into packages (the UI plan's 10b): the side readers to `Effects/sides.py`, `Logs/`, `Encounters/`, `Fight/`, `Data/` | **Done** 2026-12-10 (1a-1e) |
| Loose | 2 | One rule, one place: a log's rounds (CS-054), what carries over, matching a wanted name, a combatant's name, an id's title, the registries | **Done** 2026-12-10 (R27) |
| Loose | 3 | Closed sets as enums: a player-log entry's type, a difficulty | **Done** 2026-12-10 (R28) |
| Loose | 4 | Named records for the tuples and the dicts with known keys | **Done** 2026-12-10 (4a, 4b; R29, R30) |
| Loose | 5 | The encounters config typed | **Done** 2026-12-10 (R31) |
| Loose | 6 | The difficulty result: one number once, the ally offset with it (CS-042's rule) | **Done** 2026-12-10 (R32) |
| Loose | 7 | A combatant's AC and size in one shape (CS-044, CS-053) | **Done** 2026-12-10 (R33; Q10 settled) |
| Loose | 8 | Wild Shape's form statistics from the stat block, not names (CS-004's part) | **Done** 2026-12-13 (R34) |
| Loose | 9 | Text built from values | **Done** 2026-12-13 (R35) |
| Loose | 10 | Other modules' keys by name | **Done** 2026-12-13 (R36) |
| Loose | 11 | Docstrings say what and when | **Done** 2026-12-13 |
| Loose | 12 | Close the area: full suite, review, smells | **Done** 2026-12-13 (R37) |
| Tools | 0 | Safety net: snapshot, test and pyright baseline | **Done** 2026-12-13 |
| Tools | 1 | The monster statistics model in one module | **Done** 2026-12-13: `monster_stats.py` 521 lines; `monster_score.py` 265 → 104, `monster_cr_compare.py` 210 → 122, the distributions report 312 → 77 |
| Tools | 2 | One table for the attributes | **Done** 2026-12-13 (R39) |
| Tools | 3 | Named records for the results | **Done** 2026-12-13 (R41) |
| Tools | 4 | One rule, one place: the name lookup, a report's data in its HTML, the stat-block classes, a save modifier, declared fields (CS-058) | **Done** 2026-12-13 (R43) |
| Tools | 5 | prepare_encounters reads outcomes, not text | **Done** 2026-12-13 (R40) |
| Tools | 6 | The player statistics report in parts | **Done** 2026-12-13 (R42) |
| Tools | 7 | generate_monsters in parts | **Done** 2026-12-13 |
| Tools | 8 | monster_enum_format from the enums | **Done** 2026-12-13 (R44) |
| Tools | 9 | Docstrings say what and when | **Done** 2026-12-13 |
| Tools | 10 | Close the area: full suite, review, smells | **Done** 2026-12-13 (R45) |
| Campaigns | 0 | Safety net: snapshot, test and pyright baseline | **Done** 2026-12-13 |
| Campaigns | 1 | Names and docstrings | **Done** 2026-12-13 |
| Campaigns | 2 | The party without Obmar by his builder | **Done** 2026-12-13 |
| Campaigns | 3 | Each campaign made in one place | **Done** 2026-12-13 (R47): three `campaign.py` gone |
| Campaigns | 4 | Close the area: full suite, review | **Done** 2026-12-13 (R48) |
| Picker | 0 | Safety net: goldens, test and pyright baseline | **Done** 2026-12-13 |
| Picker | 1 | Into a `Fight/picker/` package (the UI plan's 9a) | **Done** 2026-12-13 (R51): `effect_options.py` 1,936 → 179 lines beside ten modules, the longest `effect_text.py` 502 |
| Picker | 2 | One rule, one place: a feature by name, a row's own uses, actions by name, `EffectRoll` members | **Done** 2026-12-13 |
| Picker | 3 | Action costs by member (CS-046's picker part) | **Done** 2026-12-13 |
| Picker | 4 | Named records for the results | **Done** 2026-12-13 |
| Picker | 5 | Types for the parameters | **Done** 2026-12-14 (R52) |
| Picker | 6 | Text built from values | **Done** 2026-12-14 (R53) |
| Picker | 7 | The described row in named parts | **Done** 2026-12-14: `described_option` 166 → 113 lines, off the ratchet |
| Picker | 8 | Docstrings say what and when | **Done** 2026-12-14 |
| Picker | 9 | Close the area: full suite, review, smells | **Done** 2026-12-14 (R54) |

## Area: combat/lasting_effects/

**Files:** `combat/lasting_effects/` (10 modules, 3,186 lines: `modifiers.py` 1,089,
`triggers.py` 1,141, `active_effects.py` 484, the rest under 200), and the
importers of what moves (about 100 files across `combat/`, `tests/` and the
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
- *pyright:* `./typecheck.sh combat/lasting_effects`: 0 errors.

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
- `tests/codebase/test_combat_ui_structure.py`: `modifiers.py` comes off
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
on `combat/` gives the one error it had before (DI-149), and on the touched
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
file pass (1,258). pyright on `combat/` gives DI-149 only, as before. 42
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
  `combat/lasting_effects/ability_scores.py`. `armor_class.py` and `saves.py` both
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
`combat/` gives DI-149 only. No test built a dict without `hp`, so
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
  in `combat/lasting_effects/` (none elsewhere at `0d3be5bb`), each with its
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
structure tests pass. pyright on `combat/` is clean (DI-149 was the
`answers` type this step changes).

### Step 5: Typed payloads

**Goal:** E11, E12 (CS-049's rest). **Waits for, or goes in, the UI plan's
5.4 attack slice**, which is moving the attack roll's resolution, where
`PendingAttack` lives.
- `PendingAttack` moves to `combat/fight/` beside `Step`, typed `rider:
  CustomEffect | None`, `step: Step | None`. Only the window uses it.
- `TriggerRow` becomes generic in its option, `TriggerRow[Option]`.
  `combat/lasting_effects` never reads `option`, and `Fight/` builds and reads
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
on `combat/`.
**Status:** not started.

### Step 6: One type for "holds, doesn't, or ask the GM"

**Goal:** E13.
- `combat/lasting_effects/judged.py`: `Judged(holds: bool, ask: str = "")`, frozen,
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
`combat/` is clean.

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

**Verify:** snapshot identical; tests; pyright on `combat/`.
**Status:** done (2026-12-09, R8). The snapshot is byte-identical against
a new baseline: it now prints plans as their fields and the three records
as lists, so the old tuples and the new records read alike. 1,865 related
tests pass. pyright on `combat/` is clean, and on `tests/` it gives the
same 203 errors as HEAD.

### Step 8: Sight as a field, not matched text

**Goal:** E15 (CS-051). Reaches into `model/content/` (`CombatModifiers.py`,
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
`combat/` and `model/` is clean.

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
campaign's logs (a scratchpad check that every `combat_logs/*.json` loads
and its effects tick); pyright.
**Status:** done (2026-12-09, R10). The snapshot is byte-identical. 1,293
effect, duration, save, condition and turn tests pass. The scratchpad
check reads every combatant in the campaigns' logs (13, with 9 timers, 2
turn durations and 3 repeat saves), upgrades it, ticks each duration and
reads each save. pyright on `combat/` is clean.

### Step 10: Text built from values

**Goal:** E18. Small text functions, each with a docstring example (where
they live is Q6), for "a"/"an", an "and" list, an "if" clause and the
abilities added to a base ("13 + DEX"). The parts are listed and joined.
Nothing patches text it wrote. `_a` in `Fight/gates.py` and `_and` in
`arena_mixin.py` switch in their own areas.

**Verify:** snapshot identical (every question, prompt and note is in it).
**Status:** done (2026-12-09, R11). The snapshot is byte-identical. 1,654
stat-block, monster, picker, effect, trigger and structure tests pass.
pyright on `combat/`, `model/` and `rules/` is clean.

### Step 11: Docstrings say what and when

**Goal:** E19. Last, so each module's header is written once, after the
moves. History goes to the plans: step numbers, DI, R and Q ids.

**Verify:** tests; the `agent-index` and skill scripts still find what they
point at.
**Status:** done (2026-12-09, R12). No step, phase, decision, DI, CS, R or
Q id, plan principle or plan path is left in `combat/lasting_effects/`. 258 rule,
agent-index, skill and effects tests pass, and the combat-effects check
says OK.

### Step 12: Close the area

Full suite; a `code-reviewer` pass on the area's commits; close CS-048,
CS-049, CS-050, CS-051 and CS-059 with `smells.py`; this area's row is
**Done**.

**Status:** done (2026-12-09, R13), but for Step 5 and Q8. The full suite
passes (13,107). The `code-reviewer` pass over Steps 4-11 found no
behaviour change and eight small defects in them, fixed here. CS-050,
CS-051 and CS-059 are closed; CS-048 stays open for its request side (Q8)
and CS-049 for `PendingAttack` and `TriggerRow.option` (Step 5).

## Area: combat/arena/

**Files:** `combat/arena/` (13 modules, 3,642 lines: `arena.py` 828,
`lasting.py` 482, `areas.py` 425, the rest under 300), and the importers of
what moves (12 UI modules, 7 in `Fight/`, 37 test files). **Baseline
commit:** `d3549fdf`. **Claimed** 2026-12-09: no uncommitted work, the
arena plan (steps 1-28) and the map-painter plan (steps 1-5) are done, and
the UI plan touches `Arena/` only in its step 12b (Q17: `lasting.py`'s
name), not started.

**Safety net (Step 0, done 2026-12-09):**
- *Snapshot.* `arena_snapshot.py <repo> <out.jsonl>`, run from the repo
  root (session scratchpad,
  `C:/Users/46768/AppData/Local/Temp/claude/s/475109688773/scratchpad/`;
  rebuild it from this recipe if the scratchpad is gone). It finds each
  name in whichever `combat.arena` module defines it, so it runs unchanged
  across moves. Combatants: every campaign's party and every monster and
  ally its encounters build, as the Effects snapshot builds them (10 and
  98). Each is read under 12 states (none, Prone, Incapacitated, a Dash,
  flying at 20 ft., flying Prone, swimming, burrowing, Blinded, Invisible,
  at 0 HP, Disengaged): its speeds, mode, movement left, standing up,
  reach, grapple range, Polearm Master's reach, movement rules, senses,
  falling. Three maps: the default empty one, the painted Wrath of Durmor
  map, and a synthetic one with every ground, height, light and object.
  On each, 6 party members and 10 others are placed (`place_at_starts`,
  `place_new`, `place_summons`, `place_beside`, `nearest_free`); each
  mover, in 4 states, gives its `reachable` cells and the walk, cost,
  straight distance, `fits_at` and `can_end_at` to 4 cells, and the
  Opportunity Attacks and Reactive Strikes of a walk there. Every pair, in
  3 states of the second, gives distance, passing, sharing, Difficult,
  drag cost, cover (and `with_cover`), sight both ways, `attack_sight`,
  `check_attack_range` for 6 attacks, `spell_range_warning` and 5 pushes;
  then `push_order`, and grapples (`grappler_of`, `grappled_by`,
  `drags_at_a_cost`, `dragged_to`, `stretched`). Every area shape at six
  sizes, from a point and from the source (and rings), aimed four ways
  (walls with three ends): cells, point of origin, who's in it, a wall's
  end, sides and side cells. Every spell with a `CombatArea` (230): its
  area's cells, its record (key left out: it's random), the record's
  readers, the old record a campaign log still holds, `lasting_areas`,
  `who_is_in`/`entered`, `with_kept_walls`, sight and cover with them, and
  each `AreaPrompt`. And the pure parts: geometry, terrain and map files
  (an odd one too), weapon ranges for every weapon class, monster action
  ranges, spell attack ranges, falling dice, time left. 14,106 lines,
  1 m 46 s, and two runs are byte-identical. Baseline:
  `arena_before.jsonl` beside it.
- *Tests* (555 passed, 47 s): `tests/test_arena*.py`, `test_auras`,
  `tests/test_combat_ui_arena*.py`, `test_combat_ui_map_painter`,
  `test_combat_ui_opportunity_attacks`, `test_layering`,
  `test_combat_ui_structure`.
- *pyright:* `./typecheck.sh combat/arena`: 0 errors.

### Findings

Lines as of `d3549fdf`.

| # | Problem | Where | Principle | Step |
|---|---------|-------|-----------|------|
| A1 | `arena.py` does six jobs: the map and where everyone is, how a creature may move, the walk search, grapples, placing tokens, reach and the reactions a walk sets off | `arena.py` 828 lines | P10 | 1 |
| A2 | Once split, privates a sibling needs: `_is_ally`, `_out_of_the_fight`, `_size_index`, `_ANY_DISTANCE` | `arena.py:226`, `:231`, `:235`, `:796` | P10 | 1 |
| A3 | `ranges.monster_action_range` imports `combat.fight.monster_actions`, while `Fight/` imports `Arena/`: imports point both ways. It is a one-line wrapper over `stated_range` | `ranges.py:38`, `:101` | P10 | 1 |
| A4 | "Out of the fight" and "down at 0 HP" are written three times, each guarding the required `int` `hp` with `isinstance(hp, (int, float))` (CS-056) | `arena.py:235`, `ranges.py:193`, `cover.py:99` | P12, P8 | 2 |
| A5 | A speed field is read with `isinstance(x, int) and not isinstance(x, bool)` in four places, and "its Speed: `speed_ground_ft`, else `speed`" twice; the `Combatant` TypedDict says `int \| None` | `arena.py:209`, `:325`, `speeds.py:97`, `:112`, `senses.py:127` | P12, P3 | 2 |
| A6 | The same breadth-first search for the nearest cell that fits, twice | `arena.py:561`, `grapples.py:53` | P12 | 2 |
| A7 | A whole combatant copied to measure a distance from another anchor: `dict(mover, **{POSITION_KEY: ...})` | `arena.py:702`, `grapples.py:35` | P12 | 2 |
| A8 | The middle of a set of cells, written twice | `areas.py:129` `_centre`, `pushes.py:58` `_middle` | P12 | 2 |
| A9 | The reach numbers twice: `reach_ft`'s 5 and 10 and `_polearm_reach_ft`'s 10 and 5 beside `ranges.MELEE_REACH_FT` and `REACH_WEAPON_FT` | `arena.py:682`, `:690`, `:767`, `ranges.py:46` | P12 | 2 |
| A10 | `_walk_search` is 115 lines: two nested closures sharing a cache, a `tuple[bool, bool, int, bool] \| None` read as `here[0]` and `here[2]`, and a `(ends, parents)` pair returned | `arena.py:355-469` | P12, P4 | 3 |
| A11 | Closed sets kept as text constants (terrain's ground, light and cover; speeds' modes), and enums turned back into text: `ENTERS = AreaTiming.ENTERS.value`, `DARKNESS = AreaSight.DARKNESS.value`, `STATES` of `Visibility.X.value`; `MoveRule.action: str` holding an `ActionCost`; `AreaPrompt.when: str` | `terrain.py:39-71`, `speeds.py:36-53`, `lasting.py:377-387`, `:409`, `:460`, `senses.py:53-56`, `cover.py:43-56` | P5, P3 | 4 |
| A12 | `Movement.after` compared with `"Dash"` and `DISENGAGE` as text | `arena.py:243-250`, `combat_effects/modifiers.py:448` | P5 | 4 |
| A13 | Values that travel together as tuples: `obscured_cells -> dict[Cell, tuple[str, str]]`, `find_area -> tuple[dict, dict] \| None`, `who_is_in`/`entered`'s `(name, (caster, area))` | `senses.py:87`, `lasting.py:229`, `:348-371` | P4 | 5 |
| A14 | `CoverReading.__bool__` means "gives some cover", read as `if not best` and `best or NO_COVER_READING`; `line_cover`'s `leave_out: set[Cell] = frozenset()  # type: ignore[assignment]` | `cover.py:68`, `:181-183`, `:131` | P12, P5 | 5 |
| A15 | The kept-area record is a bare `dict` of 17 keys, built in `area_record` and read with `.get` defaults here and in 6 modules outside; old records (no "rules", no "key") are handled wherever they're read: `record_rules` probes `"rules" in record` and imports `SpellFactory` inside the function, `area_key` falls back to names | `lasting.py:107`, `:172-188`, `:222`, `:251-291` | P4, P8, P10 | 6 |
| A16 | Types matched by name: a weapon's range by its classes' names through `__mro__`, Polearm Master's weapons the same and the feat by its name, a Vision's ranges by `getattr(vision, name)` | `ranges.py:110`, `rules/weapons.py:173`, `arena.py:744-768`, `senses.py:138` | P5 | 7 |
| A17 | Map files are read leniently: an unknown ground, light or cover becomes plain, a bad height 0, a bad starting cell or terrain entry is skipped; `Cell.of` takes a `Cell` or a list, and only a test passes a `Cell` | `terrain.py:103-111`, `:174-193`, `:277-284`, `maps.py:52-60`, `geometry.py:28` | P8, P3 | 8 |
| A18 | Text glued from fragments: `f"a{'n' if ...}"`, plurals as `'' if count == 1 else 's'` twice, `self.name + (f" ({...})" if notes else "")`, `text += " around you"`, `far = f"/{...}" if ... else ""`, `AreaPrompt.prompt` overwriting its `when` | `lasting.py:419`, `:246`, `:248`, `:479`, `terrain.py:124`, `areas.py:115`, `ranges.py:72` | P7 | 9 |
| A19 | Docstrings carry plan history (64 lines: "step 22", "Decision 34", "the plan's Q1", plan paths, "before 2026-11-19", "Later"); `__init__.py` lists 5 of 12 modules | every module | P11 | 10 |

Not in scope (and why):
- **CS-004** (`arena._STAT_BLOCK_SECTIONS`, one of eight copies of the stat
  block's section names): its fix is one table beside
  `ExtendedCombatantData` in `model/`, for all eight at once.
- **`lasting.py`'s name**: the UI plan's 12b (Q17) renames it
  `lasting_areas.py`, with `Effects/`. This plan's steps keep the name.
- **`spell_attack_range`'s regex** over a spell's text ("ranged spell
  attack"): a spell's `CombatEffect` doesn't say melee or ranged yet. That
  is the combat-effects model's to add (the effects plan); the regex goes
  when it does.
- **Typing `char` as `Combatant`**: as in Effects, it starts where the
  dicts are built, the UI plan's step 5.
- **`rule_named`'s fallback** to the default rule: it says why (an old log
  whose rule was removed still opens), and there is one rule.
- **`GridShape.center`'s `(x, y)` tuple**: a point to draw at, read by Qt
  as a pair everywhere.

### Step 1: Split `arena.py`

**Goal:** A1, A2, A3. A pure move: no line of logic changes.
- **Modules**, by what each answers, with imports pointing one way
  (`arena` ← `movement` ← `placement` ← `grapples`, `reach` ← `walking`):
  - `arena.py` keeps the map and where everyone is on it: the keys,
    `SIZE_CELLS`, `ArenaSettings`, `position`, `size_cells`, `footprint_at`,
    `footprint`, `occupied`, `distance_ft`, `straight_ft`,
    `distance_to_cell_ft`, and the creature facts the others share
    (`size_rank`, `are_allies`, `out_of_the_fight`).
  - `movement.py`: how a creature may move: `MovementRules`,
    `movement_rules`, `can_pass_through`, `can_share_space`,
    `is_difficult_for`, `has_climb_speed`, `walking_speed_ft`, `dashes`,
    `movement_ft`, `remaining_ft`, `stand_up_ft`.
  - `placement.py`: where a token may stand and where new ones go:
    `fits_at`, `can_end_at`, `nearest_free`, `place_beside`, `place_new`,
    `place_summons`.
  - `reach.py`: a creature's reach and who strikes as a walk leaves or
    enters it: `reach_ft`, `opportunity_attackers`, Polearm Master's
    `reactive_strikers`.
  - `grapples.py` gets the grapple readers beside `dragged_to` and
    `stretched`: `GRAPPLER_KEY`, `grappler_of`, `grappled_by`,
    `drag_costs_extra`, `drags_at_a_cost`, `grapple_range_ft`.
  - `walking.py`: the walk search: `reachable`, `walk_path`, `move_cost`.
- **A private a sibling needs becomes public** under a name for what it
  gives: `_is_ally` → `are_allies`, `_out_of_the_fight` →
  `out_of_the_fight`, `_size_index` → `size_rank`, `_ANY_DISTANCE` →
  `ANY_DISTANCE`.
- **`monster_action_range` moves to `Fight/monster_actions.py`**, beside
  `MonsterAction`, as the function it is. `Fight/` already uses
  `AttackRange` (`effect_options.py`), and after the move nothing in
  `Arena/` imports `Fight/`. Its three importers change.
- Importers rewritten by a scratchpad script that parses imports (as
  Effects' `rewrite_imports.py`), skipping `.claude/` and `.git/`.
- *Rejected:* `arena.py` re-exporting the moved names (readers couldn't tell
  where a name lives); one `rules.py` for movement and placement (two
  questions, and `grapples` needs only placement's).

**Verify:** each moved definition's AST is identical but for the renames;
the snapshot byte-identical; the tests; `./typecheck.sh Combat` clean.
**Status:** done (2026-12-09, R15). All 79 moved definitions have an
identical AST after the renames. The snapshot is byte-identical. 1,009
arena, fight, picker, layering and structure tests, with every touched
test file, pass. pyright on `combat/` is clean. 29 importers were
rewritten by `rewrite_imports.py` (session scratchpad, with
`split_arena.py`, `sort_imports.py` and `ast_compare.py`).

### Step 2: One rule, one place

**Goal:** A4-A9.
- `arena.at_0_hp(char)` reads `char["hp"] <= 0`; `out_of_the_fight(char)` is
  Incapacitated or `at_0_hp`. Movement and reactions read
  `out_of_the_fight`, the close-combat check in `ranges.py` too, and cover
  reads `at_0_hp` (a creature at 0 Hit Points lies down; an Incapacitated
  one still stands in the way). Closes CS-056. Check no test builds a
  combatant without `hp`.
- `speeds.stored_speeds` is the one reader of the speed fields, with
  `char.get(key)` and an `int` check where the TypedDict allows `None`
  (a monster's `speed_ground_ft`). `walking_speed_ft` reads its walking
  speed (`WALK`), else its highest of Fly and Climb as now, and
  `has_climb_speed` reads `CLIMB`. The `bool` guards go: check first that
  no combatant stores a `bool` in a speed or sense field (the snapshot's
  combatants and the TypedDict). `sense_ranges` reads its fields the same
  way.
- `nearest_cell(starts, fits, settings)` in `placement.py`: the search
  outward from `starts` for the first cell `fits` accepts. `nearest_free`
  and `dragged_to` call it with their own test.
- `distance_from(char, anchor, other, settings)` in `arena.py`: how far
  `other` is from char standing at `anchor` (its footprint there, its
  elevation there). `distance_ft` is it at char's position;
  `_in_reach_along` and `_within_range` call it instead of copying the
  combatant.
- `GridShape.middle(cells)` in `geometry.py`, the middle of a set of cells
  in the shape's own units; `areas._centre` and `pushes._middle` go.
- `MELEE_REACH_FT` and `REACH_WEAPON_FT` move to `reach.py`, and
  `reach_ft`, `_polearm_reach_ft` and `ranges.weapon_range` read them.
  (`rules/numbers.py` has no reach constant; the Rules Glossary's Reach is
  about attacks on the map, which is here.)

**Verify:** snapshot identical; tests; pyright.
**Status:** done (2026-12-09, R16). The snapshot is byte-identical. 743
arena, fight, wild shape and structure tests and 1,820 combat UI, trigger
and picker tests pass; pyright on `combat/` is clean. No test built a
combatant without `hp`. CS-056 is closed.

### Step 3: The walk search in named parts

**Goal:** A10.
- `StepInto` (frozen: `can_end`, `difficult`, `height_ft`, `swims`): what
  entering an anchor means for the walker, or None where it can't go.
- `_Walker` (a small class built once per search): the walker, its movement
  rules, the others by cell, its mode (flying, burrowing, swimming), its
  extra costs (crawling, dragging, climbing), and `into(anchor) ->
  StepInto | None` with its cache, then `step_cost(cell, here, step,
  there)`. `_walk_search` is the uniform-cost loop over it, and returns a
  `WalkSearch` (`ends`, `parents`) record, read by `reachable` and
  `walk_path`.
- *Rejected:* keeping the closures and only naming the tuple (the 115-line
  function stays); a generic Dijkstra helper (one user).

**Verify:** snapshot identical (each mover's reachable cells and walks, in
four states, on three maps); `test_arena_movement`, `test_arena_paths`,
`test_arena_speeds`, `test_arena_terrain`; pyright.
**Status:** done (2026-12-09, R17). The snapshot is byte-identical. 521
arena, combat UI arena, Opportunity Attack, layering and structure tests
pass. pyright on `combat/arena` is clean.

### Step 4: Closed sets as enums

**Goal:** A11, A12.
- `terrain.py`: `Ground`, `Light` and `CoverDegree` `StrEnum`s with today's
  values, so the map files and logs don't change. Their labels
  (`GROUNDS`, `LIGHTS`, `COVERS`, `OBSCURED`, cover's `BENEFITS` and
  `STATES`) become properties or one dict per enum, beside it.
  `CoverDegree` is ordered by protection (cover's `_ORDER` goes).
  `Spot.ground: Ground`, `light: Light`, `MapObject.cover: CoverDegree`.
- `speeds.py`: `SpeedMode` `StrEnum` (`WALK` ... `BURROW`), its rule name,
  verb and bar label as properties. `char["moving_by"]` keeps the value.
- `lasting.py` and `senses.py` use `AreaTiming` and `AreaSight` themselves:
  `area_timing` returns `frozenset[AreaTiming]`, `AreaPrompt.when:
  AreaTiming`, `obscured_cells` gives `AreaSight`. `MoveRule.action:
  ActionCost | None`. `cover.STATES` gives the `Visibility` member, and
  `with_cover` writes its value where the combatant keeps text.
- `Movement.after: ActionType`? It names a standard action taken this turn
  (Dash, Disengage). **Check first** whether `model/` has an enum of the
  standard actions; if not, `StandardAction` `StrEnum` in
  `combat_effects/standard_action_effects.py` with the two feats' `after=` and the
  test changed. A `StrEnum` compares equal to its text, so a log or a
  stored `"Dash"` reads the same.
- **Probe first:** pyright on a `StrEnum` field given a plain `str` literal
  in a test, and a `dict` keyed by the enum read with a text key.

**Verify:** snapshot identical (it writes enums as their values); the
map files and campaign logs load (a scratchpad check); tests; pyright.
**Status:** done (2026-12-09, R18). The snapshot is identical apart from
no cover, which is now `None` in memory where it was `"none"` (the map
files still write no key). The CurseOfTheLich map round-trips to the same
JSON. 517 Arena, arena-UI, painter and layering tests pass; pyright is
clean on `Combat`, `CombatArea.py` and `GeneralFeats.py`.

### Step 5: Named records for the tuples; cover without `__bool__`

**Goal:** A13, A14.
- `Obscured(sight: AreaSight, by: str)` for `obscured_cells`' values;
  `KeptArea(caster: dict, entry: dict)` for `find_area`; `who_is_in`
  returns `dict[str, set[AreaName]]`, `AreaName(caster, area)`, and
  `entered` a list of `Entered(name, area: AreaName)`. Check the UI readers
  of each (`arena_mixin.py`) and change them in the same commit.
- `CoverReading.gives_cover` replaces `__bool__`; `cover_between` reads it.
  `line_cover`'s `leave_out: AbstractSet[Cell] = frozenset()`.

**Verify:** snapshot identical; tests; pyright.
**Status:** done (2026-12-09, R19). The snapshot is identical (its script
reads the records back into the lists it wrote before). 576 Arena,
arena-UI, painter, layering, structure and `test_fight` tests pass;
pyright is clean on `Combat`.

### Step 6: The kept-area record typed

**Goal:** A15.
- `AreaRecord` TypedDict in `lasting.py` (the JSON stays, as Effects' Step
  9 did): required `shape`, `size_ft`, `width_ft`, `from_source`, `aim`,
  `cells`, `follows`, `color`, `key`, `pick`, `about`, `rules`, `slot_level`
  if every record has it (check); `NotRequired` the wall's `end`, `ring`,
  `side`, `side_cells`, `terrain`. Readers use `[]` on what's required.
- **Old records upgrade once**, where a fight's active spells are read
  back (`Fight/log.py`, beside `upgrade_old_keys`): a missing `key` gets
  today's fallback name, a missing `rules` the spell's `CombatArea` by its
  `pick` or its entry's name (or None), a missing `pick` and `about` "".
  `record_rules` then reads `record["rules"]`, and the `SpellFactory`
  import leaves `Arena/`. One campaign log holds such a record (no
  `rules`, `key` or `pick`).
- **Check first** how Undo restores the active spells (a copied dict, no
  load): the upgrade must run on every path that reads a saved record.

**Verify:** snapshot identical (its old record goes through the upgrade);
every campaign log loads and its kept areas read (a scratchpad check);
`test_arena_lasting`, `test_combat_ui_arena_lasting`,
`test_combat_ui_arena_area_prompts`, `test_fight_log`; pyright.
**Status:** done (2026-12-09, R20). The snapshot is identical (its old
record goes through the upgrade first). The one kept area in the 28
campaign log files (a restarted Wrath of Durmor backup) reads after the
upgrade. 956 Arena, arena-UI, fight-log, Use / Cast and summons tests
pass; pyright is clean on `Combat`.

### Step 7: Types, not names

**Goal:** A16.
- Weapon ranges keyed by class: `WEAPON_RANGES` in `ranges.py`, a tuple of
  (weapon class, `(normal, long)`) read with `isinstance`, so a magic
  weapon made from one keeps its range as it does through `__mro__` now.
  `core/weapons.WEAPON_RANGES_FT` goes (its one reader). `Combat` may
  import `CharacterContent`, where the classes are.
- Polearm Master: `isinstance(feature, PolearmMaster)` and
  `isinstance(weapon, (Quarterstaff, Spear))`.
- `Vision.ranges() -> dict[Sense, int]` in `combat_effects/modifiers.py`
  (its three fields by name, written once), read by `sense_ranges`.
- *Rejected:* a range field on every weapon class (16 classes in content,
  and their `base_stats` convention, for one reader).

**Verify:** snapshot identical (every weapon class's range, Polearm
Master's reach for each combatant); tests; pyright on `combat/` and
`model/`.
**Status:** done (2026-12-09, R21). The snapshot is identical. 1,450
Arena, arena-UI, modifiers, feats and Custom Effect tests pass; pyright is
clean on `Combat`, `Model` and `Core`.

### Step 8: Map files fail loudly

**Goal:** A17. Waits for Q9.
- As Q9 suggests: a key a map file or log lacks keeps its default (older
  files), and a value it has that isn't valid raises `ValueError` naming
  the cell and the key. `Cell.of` takes a list only.
- **Check first** that every `maps/*.json` and every campaign log's
  `"arena"` reads under the strict rules.

**Verify:** the snapshot changes only in its "odd map" line (an error
now); a test per rejected value; tests; pyright.
**Status:** done (2026-12-09, R22). The snapshot changes only in its
"odd map" line, now an error naming the bad starting cell. The one map
file and the four campaign logs that keep a map read under the strict
rules. 895 Arena, arena-UI, painter, fight-log and Custom Effect tests
pass; pyright is clean on `Combat`.

### Step 9: Text built from values

**Goal:** A18. `utils/wording.py` gets `plural(count, word)` ("1 round", "8
rounds") with a docstring example; `a_or_an` for `MoveRule.text`; the
other glued fragments list their parts and join them (`joined`, or a
`name_with_note` like the stat blocks').

**Verify:** snapshot identical (every text is in it).
**Status:** done (2026-12-09, R23). The snapshot is identical. 582
Arena, arena-UI, painter, layering, structure and stat-block tests pass;
pyright is clean on `Combat`, `Model` and `Core`.

### Step 10: Docstrings say what and when

**Goal:** A19. Last, after the moves. Step, decision and question numbers,
plan paths and dates go; where one stood for a reason, the text says the
reason. `__init__.py` lists every module.

**Verify:** tests; the `map-painter` skill's index script still finds what
it points at.
**Status:** done (2026-12-09, R24). Each module's syntax tree, docstrings
left out, is the same as before; 540 Arena, arena-UI, painter, layering
and structure tests pass; the `map-painter` skill's index and maps
commands run.

### Step 11: Close the area

Full suite; a `code-reviewer` pass on the area's commits; close CS-056 with
`smells.py`; this area's row is **Done**.

**Status:** done (2026-12-09, R25). Full suite: 13,131 passed, 7
skipped, 19 xfailed. The review's one bug (a bad map left the window half
loaded) is fixed with two tests; CS-056 was closed in Step 2; CS-061 logged.

## Area: combat/'s loose modules

**Files:** the 14 Python modules loose in `combat/` (3,135 lines with
`Definitions.py`, which stays: `Summons.py` 428, `EncounterLogs.py` 385,
`EncounterDifficulty.py` 322, `WildShape.py` 276, `Combatants.py` 249,
`EncounterConfig.py` 241, `PlayerCombatant.py` 225, `PlayerLog.py` 215,
`PartyAllies.py` 191, `Scenario.py` 102, the rest under 100), `rules.json`
and `monsters_raw.json`, and the importers of what moves (about 200 files
across `combat/`, `tests/`, `Run*.py` and the skills' scripts). **Baseline
commit:** `1289f3ed`. **Claimed** 2026-12-09: no uncommitted work in the
tree. The UI plan's 10b (moving these modules) isn't started; this area's
Step 1 does it, as Effects' Steps 1-2 did its 9a (R26). Its 5.4 is still
open but moves attack, push and trigger code, none of these modules.
`Summons.py` and `WildShape.py` were last touched by its 5.3 slices (R26,
R27, R45), which are done.

**Safety net (Step 0, done 2026-12-09):**
- *Snapshot.* `loose_snapshot.py <repo> <out.jsonl>`, run from the repo
  root (session scratchpad,
  `C:/Users/46768/AppData/Local/Temp/claude/s/432293739105/scratchpad/`;
  rebuild it from this recipe if the scratchpad is gone). It looks each name
  up at its home before and after Step 1 (`HOMES`), so it runs unchanged
  across the moves. Each campaign: its config's `validate` (with and
  without the members' names), title, folder, player log and party. Each
  scenario: title, who takes part, summaries, what it builds, its encounter
  allies, its `prepared_log` (as JSON) and its difficulty for the party's
  levels. Every party member's `combatant_from_character` dict (objects
  named, not dumped), Pact slots and weapon lines; every monster's, ally's
  and party ally's `combatant_from_stat_block` dict (100), and the ten
  basic stat blocks'. Every Druid form put on (the dict, its state, which
  spells can be cast) and taken off (the dict as before). Every summon
  feature's specs: payments (and with nothing to pay), the creatures made
  for each choice with and without a slot, their reads (follows, vanishes,
  owner, choice, out, `source_for`), events, carried state (hurt, rested,
  dead), room for 0-3 out and placement in the order; an older log's
  summon without its keys. Every campaign log file (25): status,
  `is_prepared`, `empty_log` and `prepare_log` (not written), events,
  dismissals, who's standing, summons' `last_seen`. The player logs'
  sessions (labels, since the last long rest, worth keeping, rounds,
  references), party allies' `ally_state` and each scenario's `carry_over`.
  The difficulty tables and their errors, the rules reference, and the
  config and text helpers. 357 lines, 3 s, and two runs are
  byte-identical. Baseline: `loose_before.jsonl` beside it.
- *Tests* (3,071 passed, 168 s with `-n auto`): the 84 test files that
  import one of these modules (listed in `test_files.txt` beside the
  snapshot), `test_layering`, `test_combat_ui_structure`.
- *pyright:* `./typecheck.sh Combat`: 0 errors.

### Findings

Lines as of `1289f3ed`.

| # | Problem | Where | Principle | Step |
|---|---------|-------|-----------|------|
| L1 | Fourteen modules and two data files loose in `combat/`, two named like `Fight/` modules (`Summons`, `WildShape`) | `combat/*.py`, `LOOSE_IN_COMBAT`, `NAME_CLASHES` in `tests/codebase/test_combat_ui_structure.py:344`, `:384` | P10 | 1 |
| L2 | `Effects/` and `Arena/` import `owner_name`, `is_party_ally` and `is_encounter_ally` from `Summons.py` and `PartyAllies.py`, which import `Effects/active_effects.py`: imports point both ways | `Effects/sides.py:4-5`, `Arena/placement.py:24`, `Summons.py:37`, `PartyAllies.py:33` | P10 | 1 |
| L3 | The UI plan's merge of `Summons.py` into `Fight/summons.py` makes three import cycles: `fight.py`, `rebuild.py` and `player_knowledge.py` import it, and `Fight/summons.py` imports them | `Fight/fight.py`, `Fight/rebuild.py:29`, `Fight/player_knowledge.py`, `Fight/summons.py:20-46` | P10 | 1 |
| L4 | Walking a log's rounds and reading their events is written in several places, each deciding what to do with an old log's plain-text lines (CS-054): `round_events`, `has_round_events`, `session_rounds`, `dismissed` (unsorted), `event_text`, `_standing` | `PlayerLog.py:80-130`, `Summons.py:202`, `EncounterLogs.py:145`, `:318` | P12 | 2 |
| L5 | What carries over to the next fight, without the conditions ending on a timer or a save, is written twice; `_left_fight_as` adds a `max_hp` to the state for `_heal` and `ally_state` deletes it at the end | `Summons.py:364`, `PartyAllies.py:91`, `:162` | P12, P4 | 2 |
| L6 | "This entry names that party member" (`want.lower() in n.lower()`) is written three times | `EncounterConfig.py:134`, `:191`, `Scenario.py:79` | P12 | 2 |
| L7 | A combatant's name ("<name> (<type>)") is found by building its whole dict | `EncounterLogs.py:193`, `:203`, `PlayerCombatant.py:42` | P12 | 2 |
| L8 | An id made a title two ways: `Campaign.display_title` and `CombatScenario.display_title` give "Wrath Of Durmor", `PlayerLog.scenario_title` "Wrath of Durmor" | `Campaign.py:39`, `Scenario.py:63`, `PlayerLog.py:63` | P12 | 2 |
| L9 | The campaign registries are filled by a module-level loop over `_campaign` and `_scenario` globals | `Scenarios.py:24-34` | P12 | 2 |
| L10 | Closed sets as text constants: a player-log entry's type, an encounter's difficulty | `PlayerLog.py:47-50`, `EncounterDifficulty.py:166-169` | P5 | 3 |
| L11 | Values that travel together as tuples: (feature, spec) from `feature_summons` and `source_for`; (log, rested) into and out of `last_seen`; (members, allies) from `split_taking_part`; (name, level, ability) in `spells_with_level`, unpacked by 5 readers | `Summons.py:238`, `:247`, `:383`, `EncounterConfig.py:143`, `PlayerCombatant.py:130` | P4 | 4 |
| L12 | Records with known keys as bare dicts: the `wild_shape` state (`form`, `kept`, `added`), a summon event's value (`dict[str, object]`, read back with `isinstance(value, dict)` and `.get("names") or []`) | `WildShape.py:115`, `Summons.py:169-214`, `EncounterLogs.py:327` | P4, P5 | 4 |
| L13 | `CampaignSpec.party: PartySpec \| list[type]`, made one in `__post_init__` and read through `party_spec`'s `assert`; every config passes a `PartySpec` | `EncounterConfig.py:102-112` | P3, P5 | 5 |
| L14 | Types the checker can't see: `PartySpec.members: list[type]`, `build_party -> list`, `Campaign.players: Callable[[], list]`, `scenario` untyped in `prepared_log`, `encounter_ally_names` and `prepare_log`, `CombatantSpec.build`'s `# type: ignore[call-arg]` | `EncounterConfig.py:43`, `:69`, `:115`, `Campaign.py:22`, `EncounterLogs.py:160`, `:200`, `:215` | P5 | 5 |
| L15 | `validate` catches any `KeyError` to report an `UnknownPlayer` | `EncounterConfig.py:239` | P8 | 5 |
| L16 | `prepared_log` and `prepare_log` take a `sheets` they don't use ("accepted for the callers that pass it") | `EncounterLogs.py:160`, `:220` | P12 | 5 |
| L17 | `Campaign` keeps copies of what its config holds (`party_allies`, `party_id`, `title`) | `Campaign.py:27-36`, `:68-73` | P2 | 5 |
| L18 | The difficulty result holds one number three times (`base_xp`, `xp_awarded`, `adjusted_xp: float`, kept "for a future rules change"), writes `as_dict` by hand, and a `__main__` block of asserts checks it; the allies' offset exists only in `run_combat_simulator.py`'s prints (CS-042) | `EncounterDifficulty.py:186-247`, `:270`, `run_combat_simulator.py:117-170` | P2, P1, P12 | 6 |
| L19 | A player's `"ac"` is the card's sentence, which every attack parses back with a regex (CS-044); a player's and a Wild Shape form's `"size"` is text where a monster's is the enum (CS-053) | `PlayerCombatant.py:142`, `:171`, `WildShape.py:189`, `Fight/attack_rolls.py:101`, `Fight/attacks.py:112` | P3 | 7 |
| L20 | Wild Shape copies a form's stat block by a list of field names read with `getattr`: a second copy of what `combatant_from_stat_block` writes (CS-004's Wild Shape part) | `WildShape.py:51-73`, `:181` | P5, P12 | 8 |
| L21 | Text glued or patched: `use{'' if ... else 's'}`, `session_label`'s `.replace("_", " ")` and `+=`, `CombatantSpec.summary` reassigning its label three times, a between-encounters log's file name made with `.replace` on the text `now()` wrote | `Summons.py:100`, `PlayerLog.py:74`, `:189`, `EncounterConfig.py:51` | P7 | 9 |
| L22 | Other modules' keys written as text: `PLAYER_FIGHT_KEYS` lists "position", "moved_ft", "dashes", "grappled_by", "moving_by" and "altitude_ft", with comments naming the constants they copy | `EncounterLogs.py:65-88` | P5 | 10 |
| L23 | Docstrings carry plan history and stale paths: `Notes/done/lean-encounter-logs-plan.md`, "plan step 9.8", "a follow-up (Notes/done/engine-simplification-plan.md, section 7)", "as requested by the API contract", "the task spec", "(later "spell:<spell name>")" | every module | P11 | 11 |

Not in scope (and why):
- **`Definitions.py`** stays where it is (the UI plan's 10b keeps it: 53
  importers, the counterpart of `core/definitions.py`).
- **`Combatants.py`'s stat blocks** (`temp_hp=0, conditions=[]` in each):
  content that 40 test files build fights from. Step 1 moves the file only.
- **CS-004's other copies** of the stat block's section names: one table
  beside `ExtendedCombatantData` in `model/`. Step 8 removes only Wild
  Shape's own list.
- **Wild Shape's `senses` regex** (it writes the Druid's Passive Perception
  into the form's senses text) and **`_has_costly_material`'s** (a cost in
  a spell's Material text): both read content as written. They go when the
  stat block's senses and a spell's component cost are fields in `model/`.
- **`_stat_block` holding a `Character` or a stat block** (`max_pact_slots`'
  and `can_cast_in_form`'s `isinstance` guards), and **typing `char` as
  `Combatant`**: as in Effects, they start where the dicts are built, the
  UI plan's step 5.
- **`CombatScenario`'s copies of `EncounterSpec`'s fields**: 10 test files
  build a `CombatScenario` without a spec, which is how they set up a
  fight. `Campaign`'s copies (L17) are different: every `Campaign` is made
  `from_config`.
- **`LogJSONEncoder`'s own recursion**: neither `dataclasses.asdict` nor
  `attr.asdict` handles the other kind of record or a `Dice` as its text.
  An encoder's `default` is the standard place for that.
- **Old log shapes** (a player-log entry with embedded rounds or a short
  rest's `"events"`, an old summon without its keys): old logs still
  open through them, and they stay. Step 2 gives each one place.
- **The rules reference's second copy** (`rules.json` beside the Rules
  Glossary): the UI plan's own question. Step 1 only moves it.
- **`run_combat_simulator.py`'s main block** (CS-042's split into
  functions): the script's own cleanup. Step 6 moves only the rule.

### Step 1: Into packages

**Goal:** L1, L2, L3. The UI plan's 10b, as its layout table has it,
with two changes. Pure moves: no line of logic changes. One commit each:
- **1a. The side readers** move to `Effects/sides.py`, beside
  `on_party_side`, which reads them: `SUMMON_OF_KEY` and `owner_name`
  (from `Summons.py`), `PARTY_ALLY_KEY`, `is_party_ally`,
  `ENCOUNTER_ALLY_KEY` and `is_encounter_ally` (from `PartyAllies.py`).
  After it, nothing in `Effects/` or `Arena/` imports a loose module.
- **1b. `combat/logs/`:** `encounter_log.py`, `player_log.py`, `files.py`.
- **1c. `combat/encounters/`:** `campaign.py`, `scenario.py`,
  `campaigns.py` (was `Scenarios.py`), `config.py`, `difficulty.py`,
  `party_allies.py`, `basic_stat_blocks.py` (was `Combatants.py`).
- **1d. `Fight/`:** `PlayerCombatant.py` → `new_combatant.py`;
  `WildShape.py` merged into `wild_shape.py` (no cycle: nothing `wild_shape`
  imports imports `cascade` or `replay`; check by importing);
  `Summons.py` → **`summoning.py`**, not merged (L3; the UI plan's Q10
  keeps two modules when a merge makes a cycle). Q10's fallback name,
  `summon_options.py`, names one small class of the module. `summoning.py`
  makes a summon and holds the rules it follows (marks, payments, room,
  carrying over, placing after its owner), with no `Fight`. `summons.py`
  is summons in a fight.
- **1e. `combat/data/`:** `rules_reference.py` and `rules_reference.json`,
  `monsters_raw.json` (its writer `scrape_monsters.py` and reader
  `generate_monsters.py` follow).
- Each new package gets an `__init__.py` whose docstring lists its modules.
  Importers are rewritten by a scratchpad script that parses imports (the
  Arena area's `rewrite_imports.py`, extended for `import X as Y` and
  `import Combat.X as X`), over the repo but `.git/` and
  `.claude/worktrees/`, with `.claude/skills/*/*.py` included. Paths in
  living docs follow (HOWTO.md, CLAUDE.md, `campaigns/ENCOUNTERS.md`,
  `CHEATSHEET.md`, the agents and skills, `.claude/settings.json`,
  `pyrightconfig.json`, `typecheck.sh`); plans' revisions are history and
  stay as written.
- `LOOSE_IN_COMBAT` and `NAME_CLASHES` shrink with each commit and end
  empty. The UI plan's 10b row says this area did it.
- *Rejected:* re-exports from the old paths (readers couldn't tell where a
  name lives, and the move would never finish).

**Verify:** each moved definition's AST is identical; the snapshot
byte-identical; the tests; `./typecheck.sh Combat` clean; and, as 10b's
"done when" says, `run_combat_simulator.py` opens an encounter and a player
log from the command line, `prepare_encounters.py` checks a campaign and
`monster_score.py` scores a monster.
**Status:** 1a done (2026-12-10). The six names are in `Effects/sides.py`,
and `Summons.py` and `PartyAllies.py` import them from there; their 11
importers (4 in `combat/`, 6 tests and `map_painter.py`'s two
`PartyAllies.` keys) name `sides`. Nothing in `Effects/` or `Arena/`
imports a loose module now. The snapshot is byte-identical, the area's
3,071 tests pass, and pyright on `combat/` is clean.
1b done (2026-12-10): `combat/logs/` holds `encounter_log.py`,
`player_log.py` and `files.py`. `move_modules.py` (session scratchpad)
rewrote 54 importers, the two skill scripts among them; the paths named in
20 docstrings, the `combat-simulator` agent and `test_text_readers`' key
followed. The snapshot is byte-identical, 3,084 tests pass, the whole
suite collects, pyright on `combat/` is clean, and `python -m
tools.prepare_encounters --all --check` reads every campaign.
(`git mv` stages a file before its imports are rewritten, and the commit
plan refused the mismatch: from 1c on, the moved files are staged again
after the rewrite.)
1c done (2026-12-10): `combat/encounters/` holds `campaign.py`,
`scenario.py`, `campaigns.py`, `config.py`, `difficulty.py`,
`party_allies.py` and `basic_stat_blocks.py`. 82 importers rewritten
(the three campaigns' `campaign.py` and `encounters.py`, three skill
scripts among them); the paths in 18 docstrings and docs (HOWTO.md,
`ENCOUNTERS.md`, `CHEATSHEET.md`, the agent) followed. The snapshot is
byte-identical, 4,934 tests pass (the area's and every touched test file),
the suite collects, pyright on `combat/` is clean, every campaign checks,
and `python -m combat.encounters.difficulty` runs.
1d done (2026-12-10): `Fight/new_combatant.py` and `Fight/summoning.py`
are the two renamed modules, and `WildShape.py` is merged into
`Fight/wild_shape.py` (form first, then the fight's part, one docstring
saying both, by `merge_wild_shape.py`). All 61 definitions of the four
old files have an identical AST. 51 importers rewritten; the paths in 19
docstrings followed (four in `model/` and `content/`).
`NAME_CLASHES` is empty. The modules that import the merged one
(`cascade`, `replay`, `rebuild`, `summons`, `damage`, `fight`, `log`)
import cleanly. Snapshot byte-identical, 4,639 tests pass, the suite
collects, pyright clean, and the three skill scripts start.
1e done (2026-12-10): `combat/data/` holds `rules_reference.py`, its
`rules_reference.json` and `monsters_raw.json`; `scrape_monsters.py` and
`generate_monsters.py` read and write it there (513 monsters). `combat/`
holds only packages, `Definitions.py` and `CHEATSHEET.md`, and the
structure test's three allowlists are empty, as 10b's "done when" asks.
Its other checks: an encounter opens (the `run-apps` screenshot of Wrath
of Durmor), `run_combat_simulator.py --difficulty` prints its report,
`prepare_encounters` checks every campaign, and `monster_score.py` scores
a monster. The snapshot is byte-identical, pyright clean, the suite
collects, and the structure, layering, text-reader and monster-text tests
pass. **Step 1 is done.**

### Step 2: One rule, one place

**Goal:** L4-L9.
- **A log's rounds** (CS-054): `player_log.rounds(data) -> list[tuple[int,
  list[dict]]]` in order, each old plain-text line turned into `{"text":
  line}` once there; `round_events`, `has_round_events`, `session_rounds`,
  `summoning.dismissed` (sorted, which changes nothing it returns: a set)
  and `encounter_log._standing` read it, and `event_text` goes once
  nothing reads a bare line. The copies in `Fight/` and the UI switch in
  their own areas, and CS-054 stays open for them. (Step 4 makes the pair
  a record.)
- **What carries over:** one `left_fight_as(char, keys)` beside
  `ending_conditions` in `Effects/active_effects.py` (the keys of `char`,
  without its conditions ending on a timer or a save), used by
  `carried_state` and `party_allies`. `_heal` takes the `max_hp` as an
  argument, so the state never holds a key it doesn't carry.
- **Matching a wanted name:** `config.names_matching(want, names)`, used by
  `resolve_players`, `_ally_matches` and `party_allies_taking_part`.
- **A combatant's name:** `new_combatant.combatant_name(stat_block)`;
  `combatant_from_stat_block`, `_definition_of` and `encounter_ally_names`
  call it.
- **An id's title:** `player_log.scenario_title` moves to
  `Encounters/campaign.py` as `title_from_id`, and both `display_title`
  fallbacks use it. Every config gives its campaign and encounters a title,
  so the fallback is reached only by tests that build a `CombatScenario`
  without one; the step lists what they now read.
- **The registries:** `campaigns.py` builds `SCENARIOS` and
  `SCENARIO_CAMPAIGNS` in a function it calls once.

**Verify:** snapshot identical; tests; pyright.
**Status:** done 2026-12-10, with four changes from the design (R27).
`player_log.rounds(data)` gives `Round` records (number, events, each a
dict) in order, and `round_events`, `has_round_events` and
`summoning.dismissed` read it (`_standing` already read `round_events`).
`carried_past_the_fight(char, keys)` in `Effects/active_effects.py` serves
`carried_state` and `ally_state`, and `_heal` takes `max_hp`.
`config.names_matching`, `new_combatant.combatant_name` and `create_name`,
`core/wording.title_from_id` and `campaigns._campaigns_by_scenario` are the
other rules' one place. Snapshot byte-identical, the area's 3,066 tests
pass (the same ids the baseline commit collects), pyright clean on
`Combat` and `Core`.

### Step 3: Closed sets as enums

**Goal:** L10. `SessionType(StrEnum)` (`LONG_REST`, `SHORT_REST`,
`ENCOUNTER`, `BETWEEN_ENCOUNTERS`, and the old `ADVENTURE`) in
`player_log.py`, and `Difficulty(StrEnum)` (`TRIVIAL` ... `HIGH`) in
`difficulty.py`. A `StrEnum` compares equal to its text, so the player logs
read and write the same JSON. The constants' importers use the members.

**Verify:** snapshot identical; the player logs round-trip to the same
JSON; tests; pyright.
**Status:** done 2026-12-10, with one change from the design (R28).
`player_log.SessionType` and `difficulty.Difficulty` replace the eight
constants; their 12 readers in `Logs/`, `Encounters/`, `Fight/summons.py`,
the UI's logging and rests mixins, the statistics report and two tests use
the members. Snapshot byte-identical; the 10 entries of the repo's two
player logs write the same JSON with a member as their type, and none has
a type outside the enum; `--difficulty` prints the same report; 3,066 area
tests pass; pyright clean.

### Step 4: Named records

**Goal:** L11, L12.
- `SummonSource(feature, spec)` from `feature_summons` and `source_for`;
  `PlayedLog(data, rested)` into `last_seen` and `LastSeen(char, rested)`
  out of it; `TakingPart(members, allies)` from `split_taking_part`;
  `Round(number, events)` from Step 2's `rounds`.
- `spells_with_level`: `KnownSpell(name, level, ability)`. Its 5 readers
  in `Fight/` and the UI change in the same commit.
- TypedDicts where the dict stays: `WildShapeState` (`form`, `kept`,
  `added`; in memory only: no log holds it, checked) and `SummonEvent`
  (`source`, `choice`, `slot`, `names`, and `NotRequired` `before_combat`,
  `replaced`, `reason`, `initiative`), which the logs keep as they are.
  `dismissed` and `_standing` read an event's value as one.
- **Probe first:** a TypedDict with `NotRequired` keys narrowed from a
  log's `dict` value.

**Verify:** snapshot identical; tests; pyright.
**Status:** in two commits (R29). 4a done 2026-12-10: `SummonSource`,
`PlayedLog`, `LastSeen` (`Fight/summoning.py`), `TakingPart`
(`Encounters/config.py`) and `KnownSpell` (`Fight/combatant.py`, beside
the `PlayerKeys` that types it) are frozen dataclasses, and their readers
in `Fight/summons.py`, `Fight/rebuild.py`, the UI's summons and dialogs
mixins and three tests read them by field. Snapshot byte-identical (its
script reads the records as the tuples they were); `combatants.json`
regenerated, with only `spells_with_level` changed and to the same values
(a record is written field by field); 3,235 tests pass; pyright clean.
4b done 2026-12-10: `SummonEvent` and `WildShapeState` are TypedDicts;
`summon_event` returns the one, `assume_form`, `current_form` and
`leave_form` hold the other. The probe found pyright won't narrow a log's
`dict` to a TypedDict by `isinstance`, so `is_summon_event` (a
`TypeGuard`: a dict whose "names" is a list) replaces the
`isinstance(value, dict)` and `.get("names") or []` pair in `dismissed`,
`_standing` and `rebuild`'s copy. Every summon and dismiss event in the
repo's logs passes it, and none holds a Wild Shape state. Snapshot
byte-identical, 3,235 tests pass, pyright clean. **Step 4 is done.**

### Step 5: The encounters config typed

**Goal:** L13-L17.
- `CampaignSpec.party: PartySpec`; `__post_init__` and `party_spec` go,
  and readers use `.party`. All three configs already pass one.
- `PartySpec.members: list[type[CharacterBuilder]]`, `build_party ->
  list[Character]`, `Campaign.players: Callable[[], list[Character]]`.
  `scenario: CombatScenario` where `encounter_log.py` takes one.
  `CombatantSpec.monster` gets a type whose call takes no arguments, so
  the `# type: ignore` goes. **Probe first:** a `Protocol` with `__name__`
  and `__call__(self) -> BasicCombatantData`, given a stat-block class.
- `validate` catches `UnknownPlayer`.
- `sheets` leaves `prepared_log` and `prepare_log`, and its two test
  callers stop passing it.
- `Campaign` keeps its `config` (required) and reads its party's allies,
  its id and its title from it, as properties.

**Verify:** snapshot identical; the configs load and `validate` says what
it said; tests; pyright on `combat/` and the campaigns.
**Status:** done 2026-12-10, with three changes from the design (R31).
`CampaignSpec.party` is a `PartySpec`. `CombatantSpec.monster` is a
`StatBlockClass` Protocol (the probe: the stat-block classes fit it, and
the base classes, which need their fields, don't), so the `# type:
ignore` is gone. `PartySpec.members` is `list[Callable[[],
CharacterBuilder]]`. `build_party` and `Campaign.players` give
`list[Character]`, and `encounter_log` takes a `CombatScenario`.
`validate` catches `UnknownPlayer`. `prepared_log` and `prepare_log` take
no `sheets`, nor do their callers (the UI and two tests). `Campaign` keeps
its required `config` and reads `title`, `party_allies` and `party_id`
from it. The snapshot is byte-identical. `validate`, the titles, party ids
and allies are the same as HEAD's for all three campaigns, and
`prepare_encounters --all --check` passes. The area's tests pass and
pyright is clean on `Combat` and `Core`.

### Step 6: The difficulty result

**Goal:** L18.
- `EncounterDifficultyResult` keeps one `xp` (an `int`), `monster_count`,
  `thresholds` and `difficulty: Difficulty`; `as_dict` is
  `dataclasses.asdict`. Its one reader (`run_combat_simulator.py`'s
  `--difficulty`) prints what it printed: the "Adjusted XP" line and "XP
  awarded" read the one number. The as-dict text is tool output nothing
  reads back.
- The allies' offset (CS-042's rule): `evaluate_encounter_combatants(levels,
  monsters, allies=())` gives the monsters' XP, the allies' and the net
  difficulty, and `run_combat_simulator.py` prints from it. CS-042 stays
  open for splitting the script's main block.
- The `__main__` self-check becomes tests in a new
  `tests/combat/encounters/test_encounter_difficulty.py` (every assert in it, and the
  example), expected values from the 2024 tables.

**Verify:** `--difficulty` prints the same report for each campaign's
scenarios (a scratchpad diff); the snapshot changes only in the result's
fields; tests; pyright.
**Status:** done 2026-12-10, with three changes from the design (R32).
`EncounterDifficultyResult` holds `xp`, `ally_xp`, `monster_count` and
`thresholds`. `net_xp`, `difficulty` (rated on the net) and
`monsters_difficulty` are properties, and `as_dict` is gone.
`evaluate_encounter` takes `ally_crs` and `evaluate_encounter_combatants`
takes `allies`. `run_combat_simulator.py` prints the report from the result
and no longer imports `cr_to_xp`, `combatant_cr` or `classify_difficulty`.
The `__main__` block is gone; its checks, the example, the ally offset and
the errors are 18 tests in `tests/combat/encounters/test_encounter_difficulty.py`. The
snapshot reads both shapes through `rated` (session scratchpad), which
checks that the old three numbers agree, and it is byte-identical. The 18
scenarios' reports are the same but for the ".0". Pyright is clean on
`Combat`. CS-042 stays open for splitting the script's main block.

### Step 7: A combatant's AC and size in one shape

**Goal:** L19 (CS-044, CS-053). Waits for Q10.
- `"ac"` is a number for everyone: `combatant_from_character` stores
  `calculate_armor_class()`, and the card's sentence ("18 (with Shield) and
  16 (without Shield)") is built where it's shown, from `"ac"` and
  `AC_WITHOUT_SHIELD_KEY`. `stored_armor` and `check_attack` read the
  number, and `first_number` leaves the AC readers. `Combatant`'s `"ac"`
  is `int | None`.
- `"size"` is a `CreatureSize`: players and Wild Shape forms store the
  member. `Combatant`'s `"size"` loses `| str`, and the `try`/`except
  ValueError` conversions in `Fight/gates.py` and `Effects/stats_in_use.py`
  go.
- **Check first** that no log stores a player's `"ac"` or `"size"`, or a
  Wild Shape state (players are rebuilt from their sheets; `Fight/log.py`).

**Verify:** snapshot changes only in the players' and forms' `ac` and
`size` (now a number and the enum's value); the card shows the same
sentence (a test); the attack-roll tests; pyright.
**Status:** done 2026-12-10, with two changes from the design (R33).
A player's `"ac"` is `calculate_armor_class()`, and `armor_text` builds
the card's "18 (with Shield) and 16 (without Shield)" from it and
`AC_WITHOUT_SHIELD_KEY`. `stored_armor` and `check_attack` read the
number, and `first_number` is gone (its test and `test_text_readers`'
entry with it). Players and Wild Shape forms store a `CreatureSize`, so
`_stored_size` reads the key as it is, and the player view's fallback
for a size that isn't a rules one went. `Combatant`'s `"ac"` is `int |
None` and its `"size"` a `CreatureSize`. No log holds either: combatants
are rebuilt from their definitions, and `FightState` has neither key. The
snapshot changes only in the players' `"ac"` (each the first number of
its old text). The `combatants.json` golden changes in the same way (153
builders, checked by script) and More Info's in its player cases' AC
line. The cards say the same for every party member, with and without
the Shield and in every form, but for the listed change. A new test
builds Edmund's and Ymira's cards from their sheets. The tests that set a
sentence as the AC or a size as text use the numbers and the members.
The area's 3,395 tests pass and pyright is clean on `Combat`.

### Step 8: Wild Shape's form statistics

**Goal:** L20. `new_combatant.py` writes a stat block's game statistics in
one function, `stat_block_statistics(block) -> dict` (the AC note, speeds,
senses and their ranges, vulnerabilities, condition immunities, traits,
actions, bonus actions, reactions and CR, read as attributes), which
`combatant_from_stat_block` and Wild Shape's `_form_statistics` both call.
`_STAT_BLOCK_KEYS` and its `getattr` go.

**Verify:** snapshot identical (every form's card and every monster's);
`test_fight_wild_shape`, `test_combat_ui_wild_shape`; pyright.
**Status:** done 2026-12-13 (R34). `combatant_from_stat_block` and
`_form_statistics` both call `stat_block_statistics`, and
`_STAT_BLOCK_KEYS` and its `getattr` are gone. The snapshot is
byte-identical: every form put on and taken off, and every monster's,
ally's and party ally's dict. 380 Wild Shape, combatant-key, combatant
golden, layering and structure tests pass, and pyright on `Combat` is
clean.

### Step 9: Text built from values

**Goal:** L21. `SummonPayment.text` uses `plural`; `session_label` names
each `SessionType` (a property, with the old `"session"` fallback);
`CombatantSpec.summary` lists its parts and joins them;
`between_encounters_log_path` takes the start time as a `datetime` and
formats its file name from it.

**Verify:** snapshot identical.
**Status:** done 2026-12-13, with one change from the design (R35).
`SummonPayment.text` uses `plural`. `session_label` reads one table,
`_SESSION_LABELS`, keyed by the entry's type, and falls back to "Session".
`CombatantSpec.summary` lists its parts and joins them.
`between_encounters_log_path` takes a `datetime` and formats its file
name with `strftime`. The one caller (`logging_mixin.py`) writes the same
moment through the new `player_log.timestamp`, which `now()` uses too. The
snapshot is byte-identical. Its script now passes a `datetime` when the
function takes one, and it labels a short rest and an old adventure entry
as well, on a baseline taken again at HEAD. 817 tests in the 23 files that
read these sites pass, and pyright on `Combat` is clean.

### Step 10: Other modules' keys by name

**Goal:** L22. `PLAYER_FIGHT_KEYS` imports the constants it copies
(`POSITION_KEY`, `MOVED_KEY`, `DASHES_KEY`, `GRAPPLER_KEY`, `MODE_KEY`,
`ALTITUDE_KEY`), and the comments that named them go. `Logs/` may import
`Arena/`, which imports nothing above it.

**Verify:** snapshot identical; the fight-log tests; pyright.
**Status:** done 2026-12-13 (R36). The tuple is the same, in the same
order (checked by import). It also names `ACTIVE_SPELLS_KEY`
(`Arena/lasting.py`). Importing `Arena/` pulls in no `Combat` module
outside `Arena/`, `Effects/` and `Definitions`. The snapshot is
byte-identical. 1,428 tests in the 27 files that read the encounter log,
with layering and structure, pass, and pyright on `Combat` is clean.

### Step 11: Docstrings say what and when

**Goal:** L23. Last, after the moves. History, plan paths and steps go;
where one stood for a reason, the text says the reason. The new packages'
`__init__.py` list every module.

**Verify:** tests; the skills' scripts that name these modules still run.
**Status:** done 2026-12-13. Most of L23 had already gone with the moves
and Steps 2-10. Six notes were left: two pointers to
`Notes/done/lean-encounter-logs-plan.md` (`encounter_log.prepared_log`,
`summoning.py`'s header, both now just name `FROM_KEY`), the
engine-simplification follow-up and "plan step 9.8" in `new_combatant.py`,
"(CS-062)" in `campaign.py`, and `SOURCE_KEY`'s "(later "spell:...")". That
note said `SOURCE_KEY` would also hold spells one day, which nothing
writes, so it now says only what the key holds. No step, plan, DI, CS, R
or Q id is left in the area. Every file path its text names exists, apart
from templates such as `combat_logs/<id>.json`. The three packages'
`__init__.py` already listed every module. `prepare_encounters --all
--check` passes, and 489 key, golden, encounter, summon, agent-index,
layering and structure tests pass.

### Step 12: Close the area

Full suite; a `code-reviewer` pass on the area's commits; update CS-054,
CS-044, CS-053, CS-042 and CS-004 with `smells.py`; this area's row is
**Done**.

**Status:** done 2026-12-13 (R37). The full suite passes (13,172 passed,
7 skipped, 19 xfailed). The `code-reviewer` pass over Steps 2-11 found
the GM's view, the logs and the goldens unchanged apart from the listed
changes. It also found three missed callers, all fixed here:
`run-apps/screenshot.py --summon` crashed on 4a's `SummonSource`
(DI-157); `run_combat_simulator.py` read `character_name`, an `Optional`,
into lists of names (two pyright errors since Step 5), and now uses
`campaign.character_names(party)`, which `member_names` uses too; and
three `config is None` checks left by Step 5 went (the combat-effects
script and two tests). CS-044 is closed. CS-053 (size done; `monster_type`
and `alignment` still take text), CS-054 (`Fight/` and UI copies), CS-042
(the script's main block) and CS-004 (seven copies) stay open with notes.

## Area: combat/tools/

**Files:** the nine scripts in `combat/tools/` (2,942 lines:
`scrape_monsters.py` 457, `generate_monster_cr_compare.py` 448 (330 of
them its HTML), `monster_enum_format.py` 412, `create_player_statistics_report.py`
385, `generate_monsters.py` 329, `generate_monster_cr_distributions.py` 312,
`monster_score.py` 265, `monster_cr_compare.py` 210, `prepare_encounters.py`
124), and what imports them: the balance-monster skill's `check_monster.py`,
the combat-effects skill's `effects.py`, and four test files.
**Baseline commit:** `13aabd8a`. **Claimed** 2026-12-13: no uncommitted
work in these files. The UI plan touches `Tools/` in two steps, both open:
its 11f (where the reports are written, after its Q15) and its 12f (it
moves `scrape_monsters.py` to `tools/scrapers/` and renames
`create_player_statistics_report.py`). This area changes neither path nor
output location.

**Safety net (Step 0, done 2026-12-13):**
- *Snapshot.* `tools_snapshot.py <out.txt>`, run from the repo root (session
  scratchpad, `C:/Users/46768/AppData/Local/Temp/claude/s/028608782997/scratchpad/`;
  rebuild it from this recipe if the scratchpad is gone). It reads outputs,
  not insides, so it runs unchanged while the modules are moved and
  reshaped: `monster_score.py -v` and `monster_cr_compare.py -v` over all
  561 monster names (official and homebrew; a name held twice gives the
  "N matches" path), plus a name that matches nothing and "Goblin", which
  matches nine; `check_monster.py --all-homebrew`; both HTML reports and
  what they print, written to a temp folder; `generate_monsters`' text for
  every CR tier's `monsters.py` and `__init__.py`, and what it prints, from
  `monsters_raw.json` (nothing in `content/monsters/` is written); the
  player statistics report for both campaigns with a player log; and
  `prepare_encounters --all --check`. 62,686 lines, 12 s, and two runs are
  byte-identical. Baseline: `tools_before.txt` beside it.
- *Tests* (108 passed): `test_player_log_stats`, `test_monster_ability_text`,
  `test_monster_effect_text`, `test_encounter_loading`,
  `test_combat_ui_structure`, `test_reflection_sites`, `test_text_readers`,
  `test_layering` (listed in `tools_tests.txt` beside the snapshot).
- *pyright:* `./typecheck.sh combat/tools`: 0 errors; the two skill scripts
  are checked by name (R37).

### Findings

Lines as of `13aabd8a`.

| # | Problem | Where | Principle | Step |
|---|---------|-------|-----------|------|
| T1 | The monster statistics model is spread over four scripts that import each other's insides: reading the stat blocks and `cr_key` live in the distributions report's script, the fit and the score in `monster_score.py`'s CLI, implied CR in `monster_cr_compare.py`'s CLI; `generate_monster_cr_compare.py` and `check_monster.py` import from all three | `generate_monster_cr_distributions.py:85-255`, `monster_score.py:33-180`, `monster_cr_compare.py:44-125` | P10 | 1 |
| T2 | An attribute is written in three places that must agree: its key and label, whether lower is better and whether it's scored in `ATTRS` (4-tuples unpacked positionally in six loops and in `check_monster.py`), and how it is read from a stat block in `extract_module`'s 27-key dict | `monster_score.py:41-67`, `generate_monster_cr_distributions.py:213-251` | P2, P4 | 2 |
| T3 | Results as tuples and text: `build_stats`' `(mean, std, median, min, max, n)`, `score_monster`'s `(scores, k, breakdown)` with 8-tuple rows full of `None`, `implied_cr`'s `(value, "low" \| "high" \| None)`, `composite_z`'s `(avg_z, k)`, `find_matches`' `(monster, is_homebrew)` pairs, `extract_all`'s `dict` with three known keys | `monster_score.py:72`, `:158`, `:183`, `monster_cr_compare.py:79`, `:99`, `generate_monster_cr_distributions.py:254` | P4, P3 | 3 |
| T4 | Rules written twice: the name lookup and its two messages ("no monster found", "N matches, be more specific") in both CLIs; splicing data into a report's HTML two ways (one escapes `</` and doesn't check the marker, the other checks the marker and doesn't escape); the walk over a module's stat-block classes in the report and in `check_monster.py`; a save modifier as `(score - 10) // 2` beside `rules.numbers.ability_modifier`, over a hand-written list of the six abbreviations | `monster_score.py:209-226`, `monster_cr_compare.py:144-160`, `generate_monster_cr_compare.py:441`, `generate_monster_cr_distributions.py:300`, `:198`, `check_monster.py:59`, `generate_monster_cr_distributions.py:155-176` | P12 | 4 |
| T5 | Declared fields read by name: `getattr(instance, field, None)` over `_ACTION_LIKE_FIELDS` (CS-058; one of CS-004's copies) and `getattr(instance, "hp_formula", "")` | `generate_monster_cr_distributions.py:119`, `:211` | P5 | 4 |
| T6 | `prepare_encounters` reads `empty_log`'s result as text: it maps two texts to "would be ..." texts and finds a broken log by `what.startswith(BROKEN)`, a text it glued an error onto; results are `(id, text)` pairs | `prepare_encounters.py:32`, `:55-58`, `:106-111`, `combat/fight/encounter_log.py:258` | P3, P4, P7 | 5 |
| T7 | `create_player_statistics_report.main` is 330 lines with four nested functions; HTML glued with `+=`; a home-made `escape` beside `html.escape`; a column's key is a text or a `(dict key, name)` tuple; `player_roster` catches any `Exception` around an attribute read that can't raise; `stats_by_name.get(name) or {}` five times | `create_player_statistics_report.py:37-51`, `:54-381`, `:203` | P12, P1, P3, P8, P7 | 6 |
| T8 | `generate_monsters.py` does its work in a 60-line `__main__` block; it writes its file header and then patches it with `.replace`; `effect_imports` imports `SpellClassConverter`'s privates (`_names_used`, `_IMPORTS`) inside the function, and the combat-effects skill's script copies the same five lines; `cr_to_tier` turns an unreadable CR into tier 0; `generate_init_file` takes a list it never reads | `generate_monsters.py:197-208`, `:224-242`, `:46-58`, `:253`, `:262-329`, `effects.py:340-347` | P12, P7, P10, P8 | 7 |
| T9 | `monster_enum_format.py` keeps six hand-written copies of enums' member names (`_ABILITY_ABBR_TO_ENUM`, `_SKILL_NAME_TO_ENUM`, `_DAMAGE_TYPE_TO_ENUM`, `_CONDITION_NAME_TO_ENUM`, `_CREATURE_TYPE_TO_ENUM`, `_ALIGNMENT_TO_ENUM`); its parsers return 3-, 4- and 5-tuples and `(text, unmapped)` pairs; `monster=None` is untyped; three function-level imports | `monster_enum_format.py:19-84`, `:181-194`, `:231-246`, `:86-175`, `:198`, `:270`, `:315`, `:356-398` | P2, P4, P5, P10 | 8 |
| T10 | Comments and docstrings carry history and change notes: "(Phase 4.2)", "(Notes/active/explicit-attributes-plan.md, Phase 4.1)", "the original metric (unchanged)", "Kept exactly as before"; `monster_enum_format`'s header names an `ast.literal_eval` use that no longer exists | `generate_monsters.py:126`, `:140`, `monster_score.py:96-98`, `:121`, `monster_enum_format.py:1-12` | P11 | 9 |

Not in scope (and why):
- **`scrape_monsters.py`**: it reads a web site, and there is no saved page
  to check a change against offline. The UI plan's 12f moves it to
  `tools/scrapers/`, and its cleanup goes with the scrapers' (the
  `content-scraper` agent's), as does its unused `DAMAGE_TYPES` set.
- **Where the reports are written** (the UI plan's 11f, Q15) and **the
  scripts' names** (its 12f).
- **`sys.path.insert` in three scripts**: CLAUDE.md, HOWTO.md and the
  balance-monster skill run `python tools/monsters/monster_score.py` by path,
  which needs it. Running them with `-m` everywhere is a docs change of
  its own.
- **`print` for output**: these are command-line tools, and their prints
  are their output (the UI plan's 11e leaves `Tools/` out for that reason).
- **CS-055** (`generate_monsters` writes text inside hand-typed quotes):
  `repr` changes the generated text, which DI-156 (the generator no longer
  reproduces the committed files) has to settle first. That fix brings the
  generator up to the files, and CS-055 goes with it.
- **`or []` / `or {}` on stat-block fields** (`instance.actions or []`): the
  fields are typed `list | None` in `engine/creatures/combatants.py`, though
  `__attrs_post_init__` fills them. Narrowing those types is `model/`'s
  change, for every reader at once.
- **The statistics in the distributions report's JavaScript**: the browser
  draws the curves from the data, and `build_stats`' comment says the two
  must agree. It stays a comment.

### Step 1: The monster statistics model in one module

**Goal:** T1. A pure move: no line of logic changes.
- `tools/monsters/monster_stats.py` gets the model: reading the stat blocks
  (`extract_all`, `extract_module`, `cr_key`, the per-ability readers and
  their regexes), fitting the tiers (`build_stats`), scoring (`ATTRS`,
  `SCORED_ATTR_COUNT`, `AGGREGATIONS`, `aggregate_scores`, `normal_cdf`,
  `score_monster`), implied CR (`build_continuous_stats`, `_interp`,
  `composite_z`, `implied_cr`) and the name lookup (`find_matches`).
- The four scripts keep their command lines, output and HTML, and import
  the model: `monster_score.py` and `monster_cr_compare.py` become their
  `main`s, and the two report scripts keep their templates and writing.
  `check_monster.py` imports from `monster_stats` only.
- *Rejected:* leaving the model in `monster_score.py` and having the others
  import it (a CLI that other code imports is what T1 is about); a package
  (four small scripts and one model).

**Verify:** each moved definition's AST is identical; the snapshot
byte-identical; the tests; pyright on `combat/tools` and `check_monster.py`.
**Status:** done 2026-12-13. `split_tools.py` (session scratchpad) moved
the 31 definitions, each with the comment above it, in the files' order.
All 31 have an identical AST, and the scripts' `main`s are unchanged. Three
moved docstrings named a function's old home (`monster_score.build_stats()`,
`monster_score's "mean"`, "the HTML report's JS") and now name it as it
is. The four scripts and `check_monster.py` import the model from
`monster_stats`. No doc names where these functions live. The snapshot is
byte-identical, the 108 tests pass, and pyright is clean on `combat/tools`
and `check_monster.py`.

### Step 2: One table for the attributes

**Goal:** T2.
- `Attribute` (frozen): `key`, `label`, `read: Callable[[ExtendedCombatantData],
  float | None]`, `lower_is_better`, `scored`. `ATTRIBUTES` holds the 25
  rows in today's order, each reading its stat-block field or calling the
  reader that works it out (`_damage_per_round`, a save modifier, ...).
- `MonsterStats` (frozen): `name`, `cr`, `values: dict[str, float | None]`
  keyed by `Attribute.key`, built as `{a.key: a.read(block) for a in
  ATTRIBUTES}`. `as_json()` gives today's dict (`name`, `cr`, then the
  values in table order), so both reports' data, and the HTML, stay
  byte-identical. Readers use `monster.values[attribute.key]` and
  `attribute.label`, `.lower_is_better`, `.scored`, not positions.
- *Rejected:* a field per attribute on `MonsterStats` (25 fields, and every
  loop over the table would need `getattr` by the key); keeping `ATTRS` and
  only naming its tuple (the read stays in a second place).

**Verify:** snapshot byte-identical; the tests; pyright.
**Status:** done 2026-12-13, with one change from the design (R39).
`ATTRIBUTES` is one table of 25 `Attribute` rows. Each row reads its value
with a small reader (`_fixed_hp`, `_ability_score("STR")`,
`_save_modifier("STR")`) or a one-line lambda. The table's comment says why
DMG and DPR are unscored. `MonsterStats.of(block)` builds the values from
the table, and `extract_module` calls it, so its 27-key dict and the old
`ATTRS` are gone. The model's six loops and `check_monster.py` read
`attribute.key`, `.label`, `.lower_is_better`, `.scored`, and
`monster.name`, `.cr`, `.values`. The snapshot is byte-identical, both
reports' HTML included. The 108 tests pass, and pyright is clean on
`combat/tools` and `check_monster.py`.

### Step 3: Named records for the results

**Goal:** T3.
- `TierStats` (`mean`, `std`, `median`, `low`, `high`, `count`) from
  `build_stats`; `Reading` (`attribute`, `value`, `tier: TierStats | None`,
  `z: float | None`) for each row of a score's breakdown; `MonsterScore`
  (`scores`, `scored_count`, `readings`); `Clamp` (`StrEnum`: `LOW`,
  `HIGH`) and `ImpliedCr` (`value`, `clamp: Clamp | None`); `CompositeZ`
  (`average`, `count`); `Match` (`monster`, `homebrew`); and
  `MonsterData` (`monsters`, `homebrew`, `cr_order`, with `as_json()` for
  the reports) from `extract_all` (done in Step 2, R39).
- Their readers in the CLIs, both reports and `check_monster.py` change in
  the same commit (R37: `for a, b in fn(` greps too).

**Verify:** snapshot byte-identical; tests; pyright, `check_monster.py` and
the CLIs run by name.
**Status:** done 2026-12-13, with two additions to the design (R41).
`TierStats`, `Reading`, `MonsterScore`, `TierPoint` (a mean and std at a
numeric CR, which `build_continuous_stats` gives and `_interp` returns
instead of a pair or `(None, None)`), `CompositeZ`, `Clamp`, `ImpliedCr`
and `Match` are frozen records. `MonsterData` came in Step 2. The model's
functions are typed with them. The two CLIs, the compare report and
`check_monster.py` read them by field, and `check_monster.py`'s
`SCORED_LABELS` went with the positional rows it filtered. The compare
report's `"clamped"` is the `Clamp` member, which `json.dumps` writes as
its text. The snapshot is byte-identical, both reports' HTML included.
The 108 tests pass, and pyright is clean on `combat/tools` and
`check_monster.py`. A grep for `for a, b in` over the model's results
finds none left.

### Step 4: One rule, one place

**Goal:** T4, T5.
- **The name lookup:** `find_one(name, data) -> Match | str` (the match, or
  the message the CLIs print) in `monster_stats`, used by both CLIs and
  `check_monster.py` if it repeats it. Check whether a `Match | str` reads
  better as a small `Lookup` record first.
- **A report's data in its HTML:** `fill_template(template, marker,
  payload) -> str` escapes `</` and raises unless the marker is there
  exactly once; both report scripts call it. No monster's data holds `</`,
  so both HTML files stay the same (the snapshot shows it).
- **The stat-block classes of a module:** `stat_block_classes(module)` in
  `monster_stats`, read by `extract_module` and `check_monster.py`'s
  `homebrew_classes`.
- **A save modifier:** `Ability` and `rules.numbers.ability_modifier` instead
  of `_SAVE_ABILITIES` and `(score - 10) // 2`. Check that they agree for
  every score the stat blocks hold (both floor).
- **Declared fields read as fields:** the action-like sections as
  `(block.actions, block.bonus_actions, ...)`, and `block.hp_formula`.
  CS-058 closes; CS-004 gets a note.

**Verify:** snapshot byte-identical; tests; pyright.
**Status:** done 2026-12-13, with the lookup as an exception and
`check_monster.py`'s own message kept (R43). `monster_stats` has
`find_one` (raises `MonsterNotFound`, whose text is the message both CLIs
print), `fill_template` (escapes `</`, raises `ValueError` unless the
marker is there once), `stat_block_classes(module)` (read by
`extract_module` and `check_monster.homebrew_classes`), a save modifier
that reads one ability's listed save or `ability_modifier` of its score
(`_SAVE_ABILITIES` and `_save_mods` go), and `_action_like_abilities`, the
six sections read as fields. `_fixed_hp` reads `block.hp_formula`. CS-058
is fixed and CS-004 has a note. The snapshot is byte-identical; the CLIs'
"no monster found" and "48 matches, be more specific" output and exit code
match HEAD; the 108 tests pass; pyright is clean on `combat/tools` and
`check_monster.py`.

### Step 5: prepare_encounters reads outcomes, not text

**Goal:** T6. Reaches into `combat/fight/encounter_log.py`, whose area is
closed; the change is one return type.
- `empty_log` returns a `LogPreparation(StrEnum)` (`CREATED_EMPTY`, `EMPTY`,
  `EMPTIED`, `IN_PROGRESS`, `ENDED`). A member equals its text, so its
  tests keep passing. The member gives the "would be ..." wording of a
  check (a property), so the dict of texts goes.
- `prepare_campaign` returns `Prepared(encounter, outcome: LogPreparation
  | None, error: str)` records: a broken log is `outcome=None` with its
  error, not a text with the error glued on.

**Verify:** snapshot byte-identical (the `--check` output); the encounter
loading tests; pyright.
**Status:** done 2026-12-13, with one change from the design (R40).
`empty_log` returns a `LogPreparation` member, and its tests, which compare
it with the text, pass unchanged. `prepare_campaign` gives `Prepared`
records. A broken log's outcome is its `BrokenLogError`, and
`Prepared.text(write)` says what the tool prints, the "would be ..." of a
check included. The dict of texts and `startswith(BROKEN)` are gone. The
snapshot is byte-identical. A scratchpad probe prints every outcome with
and without writing, at HEAD and now, and they are the same. The 108 tests
pass (two of the tool's tests read records now), and pyright is clean on
`combat/tools` and `combat/logs`.

### Step 6: The player statistics report in parts

**Goal:** T7.
- `main` parses the arguments, reads the history and writes the file. The
  page is built by small functions, one per part: the summary chips, the
  party cards, a bar section, a table, the details, the page. Each lists
  its pieces and joins them. `html.escape(..., quote=False)` replaces
  `escape` (the same three replacements).
- `Column(header, value: Callable[[dict], int])` replaces the text-or-tuple
  key, so `_column_value`'s `isinstance` goes.
- The roster is `campaign.character_names(campaign.players())` (R37);
  `player_roster` and its `except` go, and `test_player_log_stats` reads
  the helper. `stats_by_name.get(name, {})` reads once per player.
- The party's name is `title_from_id(args.log.stem)` ("main_party" gives
  "Main Party" either way).

**Verify:** snapshot byte-identical (both campaigns' HTML);
`test_player_log_stats`; pyright.
**Status:** done 2026-12-13, with the roster read differently (R42).
`main` parses, reads the history, builds the page and writes it. The page
comes from `summary_chips`, `detail_sections` (each table's label and
`Column`s), `table`, `player_card` (the card's stats are a `(label, key)`
table), `bar_section` (the four bar charts are a table too), `details` and
`page`. The CSS is a module constant. `escape` is `html.escape(text,
quote=False)`. The per-player stats are read once into a dict by name, in
roster order. The snapshot is byte-identical, the 108 tests pass
(`test_player_log_stats` reads `campaign.member_names()`), and pyright is
clean on `combat/tools`.

### Step 7: generate_monsters in parts

**Goal:** T8.
- `main()` does what the `__main__` block does, in named parts (read the
  raw file, group by tier, write a tier, write the package `__init__`).
- The file header is built from its parts: the `engine.creatures.monster_abilities`
  import names `MonsterCast` when a class uses it, instead of a `.replace`
  on the written text.
- `SpellClassConverter` gets a public `effect_import_lines(code,
  already=...)` (from its `_names_used` and `_IMPORTS`), which
  `generate_monsters` and the combat-effects skill's script both call.
- `cr_to_tier` reads a fraction as 0 and an integer as itself, and raises on
  anything else (every raw monster's CR parses: check first).
  `generate_init_file` takes no argument.

**Verify:** snapshot byte-identical (every tier's text); the combat-effects
script's `--check`; tests; pyright.
**Status:** done 2026-12-13, as designed. `main()` is `read_raw_monsters`,
`group_by_tier`, `write_tier` and `package_init`; the raw file and the
Monsters folder are module constants. `file_header(class_codes)` lists the
import lines, `MonsterCast` among them when a class casts.
`SpellClassConverter.effect_import_lines(code, already=...)` is imported at
the top, and `effects.py`'s `draft_module` calls it too.
`cr_to_tier` raises on a CR that is neither `1/<n>` nor an integer (all
513 raw CRs are one or the other). Verified: the snapshot is
byte-identical; HEAD's script and the new `main()`, each writing into a
scratch folder, write identical trees (54 files) and print the same;
`draft_module` gives the same file at HEAD and now for a probe of drafts;
the 108 tests and `test_spell_classes` pass (1,484); pyright is clean on
`combat/tools`, the converter and `effects.py`. The script's
`draft` command crashes on an upcast `Dice` at HEAD and now, before it
reaches `draft_module`: logged as DI-158.

### Step 8: monster_enum_format from the enums

**Goal:** T9.
- The six name maps come from the enums (`Ability`, `Skill`, `DamageType`,
  `Condition`, `MonsterType`, `Alignment`): a lookup by the lower-cased
  text a stat block uses, built once. Check first that each derived map
  equals today's (the snapshot proves the output, a scratchpad check the
  maps).
- `MonsterTypeText` (`size`, `type_text`, `alignment`, `flags`),
  `CreatureTypeText` (`type`, `note`, `flags`), `SpeedText` (`ground`,
  `fly`, `climb`, `note`, `flags`) and `Formatted` (`source`, `unmapped`)
  for the parsers' results; `generate_monsters` reads them by field.
- `monster: dict | None`; the imports at the top, if nothing imports in a
  cycle (check by importing).

**Verify:** snapshot byte-identical; `test_monster_ability_text`,
`test_monster_effect_text`; pyright.
**Status:** done 2026-12-13, with the size list derived too and two
condition entries gone (R44). The maps are one line each, from the enums,
and give members; `Formatted`, `MonsterTypeText`, `CreatureTypeText` and
`SpeedText` hold members or None, not names or "". `generate_monsters`
reads them by field. The imports are at the top (importing the module, the
effect-text module first and `generate_monsters` all work). A scratchpad
check compared each derived map with today's. The snapshot is
byte-identical, 134 tests pass (the 108 plus the two ability-text test
files), and pyright is clean on `combat/tools` and `check_monster.py`.

### Step 9: Docstrings say what and when

**Goal:** T10. Last, after the moves. Each script's header says what it
does and how to run it; history and plan ids go.

**Verify:** tests; the scripts' `--help` runs.
**Status:** done 2026-12-13. `generate_monsters` and `monster_enum_format`
have headers that say what they write and how to run them (the
`ast.literal_eval` use the old header named is gone); the "Phase 4.1/4.2"
and plan-path comments go. `monster_score`, `monster_cr_compare` and both
report scripts name `monster_stats.py` as the model's home instead of each
other ("monster_score.py's ATTRS list"), and "the original metric
(unchanged)" and "Kept exactly as before" go. The snapshot is
byte-identical, the 134 tests pass, pyright is clean on `combat/tools`, and
every script with options answers `--help`. The two report scripts take no
options, so `--help` regenerates their (git-ignored) HTML, with the same
data.

### Step 10: Close the area

Full suite; a `code-reviewer` pass on the area's commits; close CS-058, note
CS-004 and CS-055; this area's row is **Done**.

**Status:** done 2026-12-13 (R45). The full suite passes (13,172 passed, 7
skipped, 19 xfailed). The `code-reviewer` pass over `13aabd8a..bb974644`
found no unlisted behaviour change and no missed caller, and six small
things, all fixed here: a stale "monster_score.py's ATTRS" comment in the
distributions template; `check_monster.py`'s dmg/dpr comment left above
an unrelated import; a local `html` in the player report's `main` that
hid the `html` module; the report's `(label, key)` and `(heading, key,
css_class)` tuples and `detail_sections`' pairs, now `CardStat`, `BarStat`
and `DetailSection`; tuple notation in two parser docstrings; and
`MONSTERS_DIR` defined twice (`generate_monsters` imports it from
`monster_stats`). The snapshot differs from the baseline only in that
template comment, and the distributions HTML's size by the 5 bytes it
adds. CS-058 was fixed in Step 4 and CS-004 noted there. CS-055 stays
open with a note: it waits for DI-156.

## Area: campaigns/

**Files:** the seven modules in `campaigns/` (526 lines:
`CurseOfTheLich/encounters.py` 334, `TimeLoopPR/encounters.py` 116,
`GrimsCastle/encounters.py` 32, three `campaign.py` of 10 lines,
`CurseOfTheLich/players.py` 14), `ENCOUNTERS.md`, and what reads them:
`campaigns/__init__.py`, `run_build_groups.py`,
`tests/combat/fight/picker/test_feature_combat_effects.py`, `tests/combat/ui/arena/test_arena_ui.py`.
**Baseline commit:** `efbfc653`. **Claimed** 2026-12-13: no uncommitted
work. The UI plan's step 10 touches the campaigns' content and its 12c
their `combat_logs/` name; this area changes neither the logs nor their
folders. Most of the area is content (the GM's encounters), which stays
as written: the steps change only the code around it.

**Safety net (Step 0, done 2026-12-13):**
- *Snapshot.* `campaigns_snapshot.py <out.txt>`, run from the repo root
  (session scratchpad, `C:/Users/46768/AppData/Local/Temp/claude/s/703203919281/scratchpad/`;
  rebuild it from this recipe if the scratchpad is gone). It reads
  outputs through `campaigns`, so it runs unchanged
  while the modules move: per campaign its name, title, folder, default
  player log, description, members, allies and `validate`'s problems; per
  scenario its campaign, its record (without the lambdas' addresses), the
  names and classes it builds for monsters and allies, and its specs'
  summaries; and `get_players_group_not_obmar()`'s names. 168 lines; two
  runs are byte-identical. Baseline: `before.txt` beside it.
- *Tests* (92 passed): `test_encounter_loading`, `test_party_allies`,
  `test_player_log_stats`, `test_layering`, `test_combat_ui_structure`.
- *pyright:* `./typecheck.sh campaigns`, `combat/encounters` and
  `run_build_groups.py`: 0 errors.

### Findings

Lines as of `efbfc653`.

| # | Problem | Where | Principle | Step |
|---|---------|-------|-----------|------|
| G1 | `basic_stat_blocks` imported as `Combatants`, the name of the module it replaced (`combat/Combatants.py`, moved in loose Step 1), so `Combatants.Priest` reads like a member of a class; the other two campaigns import their stat blocks by name | `CurseOfTheLich/encounters.py:6`, `:223` | P11 | 1 |
| G2 | Curse of the Lich's docstring gives the check command without `--campaign`, which works only while it is `DEFAULT_CAMPAIGN`; the other two name theirs | `CurseOfTheLich/encounters.py:4` | P11 | 1 |
| G3 | The party without Obmar is picked by a name test of its own (`character_name.startswith("Obmar")`), beside the config's rule for naming a member (`names_matching`, a case-insensitive part), and keeps a member without a name, which a built character never is (CS-062). The member is a builder class in the config, so the class says who he is | `CurseOfTheLich/players.py:10-14` | P5, P12 | 2 |
| G4 | Three `campaign.py` files hold the same line (`Campaign.from_config(CONFIG, Path(__file__).resolve().parent)`) and the same docstring; a new campaign copies one, `ENCOUNTERS.md` lists it as a file "nobody" writes, and the registry imports the three `CAMPAIGN`s by alias | `*/campaign.py`, `campaigns/__init__.py:13-20` | P12 | 3 |

Not in scope (and why):
- **The encounters' text** (titles, descriptions, `difficulty=`, the
  combatants' names): the GM's content. Two notes on it are open
  questions: the XP sums in `difficulty=` are worked out by hand (Q11),
  and each campaign's description repeats how its logs work, which
  `ENCOUNTERS.md` says once.
- **`run_build_groups.py`'s hard-coded group name**: a root script, not this
  area. Step 2 keeps its import working.
- **The cheat sheets' "(ended)", "(in progress, round 4)"**: the GM's
  notes, and Load Encounter shows each fight's state live.

### Step 1: Names and docstrings

**Goal:** G1, G2.
- `from combat.encounters.basic_stat_blocks import Priest`, and
  `CombatantSpec(Priest, ...)`, as Grim's Castle imports `Bull`.
- The docstring's command gets `--campaign curse_of_the_lich`.

**Verify:** the snapshot is byte-identical; pyright.
**Status:** done 2026-12-13 as designed. The snapshot is byte-identical.

### Step 2: The party without Obmar by his builder

**Goal:** G3.
- `players.py` builds the config's members but
  `Y2024ArtificerCartographerObmarStalskaggCharacterBuilder`, in party
  order, from `CONFIG` (so it stops importing the campaign). The
  alternative, `resolve_players` with every other name, writes the party
  out a second time.
- `run_build_groups.py` keeps calling `get_players_group_not_obmar()`.

**Verify:** the snapshot's `not_obmar` line is identical; pyright on
`run_build_groups.py`.
**Status:** done 2026-12-13 as designed. The snapshot is byte-identical,
and `run_build_groups.py` imports.

### Step 3: Each campaign made in one place

**Goal:** G4.
- `campaigns/__init__.py` makes each campaign from its
  `encounters` module: `Campaign.from_config(module.CONFIG,
  campaign_folder(module))`, where `campaign_folder` is the folder of the
  module's file (and raises for a module without one). The three
  `campaign.py` files go. `CURSE_OF_THE_LICH`, `TIME_LOOP_PR` and
  `GRIMS_CASTLE` stay as the registry's names, and
  `test_feature_combat_effects.py` imports `TIME_LOOP_PR` from there.
- Rejected: reading `CONFIG` off a `ModuleType` in a loop (an attribute
  read by name, P5), and a folder name typed next to each config (a string
  that can drift from the folder's).
- `ENCOUNTERS.md` loses its `campaign.py` row, and `campaigns.py`'s
  docstring says a new campaign is a folder with an `encounters.py` and a
  line in the registry.

**Verify:** the snapshot is byte-identical (the folders and player logs
are the same paths); the tests above and `test_feature_combat_effects`;
`test_layering`; pyright.
**Status:** done 2026-12-13, with three more readers than designed (R47).
The snapshot is byte-identical; 177 tests pass; pyright is clean.

### Step 4: Close the area

Full suite; a `code-reviewer` pass on the area's commits; this area's row
is **Done**.

**Status:** done 2026-12-13 (R48). The full suite passes (13,172 passed, 7
skipped, 19 xfailed). The `code-reviewer` pass over `efbfc653..4a0302ca`
found no behaviour change, no import cycle and the same folders, and two
stale references, both fixed here: the `combat-simulator` agent's prompt
still listed a `Campaign.py` in each campaign folder (twice), and CS-062
still named `players.py` as one of its readers (a note now says Step 2
removed it; the smell stays open for its other readers).

## Area: combat/fight/'s picker

A sub-area of `combat/fight/` (R50): what the Custom Effect picker offers,
which the UI plan's 5.4 doesn't move. The rest of `Fight/` waits for 5.4.

**Files:** `combat/fight/effect_options.py` (1,936 lines) and the three
pieces cut off it at its line cap, `weapon_rows.py` 212, `trigger_rows.py`
67 and `row_notes.py` 63; and the importers of what moves (8 UI modules, 6
`Fight/` modules, about 55 tests, the `combat-effects` skill and two agent
prompts). **Baseline commit:** `2bda19df`. **Claimed** 2026-12-13: no
uncommitted work. The UI plan's 5.4 is between slices (R46 done); its next
ones (`_apply_effect_to_targets`, the attack roll's resolution, the
triggers) read `EffectOption` and call `triggered_rows`, so each step here
lands as one commit before 5.4 moves on.

**Safety net (Step 0, done 2026-12-13):**
- *Goldens.* `tests/combat/fight/picker/test_picker_rows.py` holds every row of each campaign
  party member, of the homebrew monsters with described abilities and of
  every spell with combat effects, field by field. It is the snapshot.
- *Tests* (1,897 passed, 126 s): the 62 test files that import
  `effect_options`, `weapon_rows`, `row_notes`, `trigger_rows` or
  `monster_effect_text`, with `test_layering`, `test_combat_ui_structure`
  and `test_text_readers` (the list: `grep -l -E
  "effect_options|weapon_rows|row_notes|trigger_rows|monster_effect_text"
  tests/*.py`, plus those three).
- *pyright:* `./typecheck.sh combat/fight`: 0 errors.

### Findings

Lines in `effect_options.py` as of `2bda19df`.

| # | Problem | Where | Principle | Step |
|---|---------|-------|-----------|------|
| K1 | One module, eleven jobs: reading rules text, slots and action costs, a row's line, spell rows, monster rows, weapon rows, feature rows, a described effect's row, the categories, how far a pick reaches, triggered rows. It is over the 1,000-line limit (allowlisted "split in 9a"), and `weapon_rows.py`, `trigger_rows.py` and `row_notes.py` were cut off it at its cap | the whole file | P10 | 1 |
| K2 | Private names imported across modules: `_REPEATS_THE_SAVE`, `_inflicted_condition`, `_read_gain` (by `monster_effect_text.py`), `_spell_named` (by `arena_mixin.py` and four tests), `_described_feature_options` (by a test) | `monster_effect_text.py:17`, `arena_mixin.py` | P10 | 1 |
| K3 | One rule written twice: a feature of char's by name (`owned_feature`, and again inside `_trigger_row_uses`); the uses left of a row that counts its own (three times); char's actions by their name alone (`effect_options` lets the first of a name win, `opportunity_attack_row` the last) | `:1885`, `:1916`; `:1284`, `:1931`, `:1148`; `:1614`, `:1699` | P13 | 2 |
| K4 | `CombatEffect.roll`, the `EffectRoll` enum, compared with the text `"save"` and `"attack"` (CS-047's picker half); `monster_actions.py` compares it with the members | `:727`, `:728`, `:915`, `:1123`, `:1359`, `:1360` | P5 | 2 |
| K5 | Action costs matched by their text (CS-046): `FEATURE_ACTION_COSTS` is keyed by `ActionType`'s text, and `casting_time_cost` keeps a `CastingTimeType`'s text when it is `in ACTION_COSTS`; both return `str` | `:111`, `:117`, `:592`, `:601`, `:1410` | P5 | 3 |
| K6 | Results that travel as positional tuples: `_inflicted_condition` (four), `_joined_rolls` and `_damage_of_the_roll` (three), `_effect_amounts` (four), `_spells_it_casts` (three, its spell typed `object`), `_availability` (two), `spell_slot_choices` (a label and a level) | `:322`, `:357`, `:385`, `:1505`, `:920`, `:842`, `:567` | P4 | 4 |
| K7 | Untyped parameters: `spell`, `feature`, `parent` and `sheet` throughout; `_spell_named` returns an untyped value and `_spells_by_name` a bare `dict`; `_described_option(**fields)` passes anything on to `EffectOption` | throughout; `:1349` | P5 | 5 |
| K8 | Text unpicked after it is built: `_without_slot_note` removes with a regex the slot note that `spell_options` wrote, `_monster_spell_option` swaps the damage inside a finished summary with `str.replace`, and a weapon row cuts `UNKNOWN_BONUS` out of its spell's note | `:1005`, `:984`, `weapon_rows.py:178` | P7 | 6 |
| K9 | `_described_option` is 142 lines doing three jobs (the roll's numbers, the row's line and notes, the option's fields), and it builds an `EffectText`, the text reader's record, only to hand four of its fields to `_roll_summary` and `_unknown_number_notes` | `:1331`, `:1379` | P10, P3 | 7 |
| K10 | Docstrings and comments carry plan history ("arena step 21", "step 22", "(6.9)", "DI-121", "DI-081", "arena step 24", "step 9.11", "at its line cap", plan paths) | `:1087`, `:1109`, `:1266`, `:1613`, `:1712`, `weapon_rows.py:1`, `trigger_rows.py:1` | P11 | 8 |

Not in scope (and why):
- **The rest of CS-047** (`EffectOption.kind`, `.roll` and `.amount_kind`
  as enums): they are defined in `saves.py` and compared about 80 times in
  `Fight/` and the UI's apply path, which 5.4 moves next. The Fight area
  does it.
- **`PactSlot`**, an `int` subclass that carries "paid with Pact Magic":
  its readers spend slots (`Fight/resources.py`, `spells_mixin.py`), on
  5.4's path. The Fight area.
- **`EffectText` and the text readers**: the explicit-attributes plan's
  Phase 5 retires them as content gets described; `test_text_readers`
  lists the regexes. Step 1 only moves them.
- **`monster_actions.py` and `monster_effect_text.py`**: the turn column
  and the tools read them too. The Fight area decides whether they join
  `picker/`.
- **`EffectOption.until` as a `(str, str)`**: Q8. **`char: dict`**: Q3.

### Step 1: Into a `Fight/picker/` package

**Goal:** K1, K2 (the UI plan's 9a for `effect_options.py`).
- `combat/fight/picker/`, one module per job, each named so it clashes
  with no other module in `combat/` (`Arena/ranges.py` and `Fight/spells.py`
  exist):

  | Module | What | From |
  |---|---|---|
  | `effect_text.py` | reading an effect from its rules text: the regexes, `HitPointGain`, `EffectText`, `read_effect_text`, upcast and cantrip dice | `:107-551` |
  | `costs.py` | what a row costs: `PactSlot`, the slots to pay with, the action a spell or feature takes | `:553-604` |
  | `row_line.py` | a row's line and the notes on its numbers: `roll_summary`, `amount_text`, `unknown_number_notes`, `with_modifier`, `gain_note`, `character_level` | `:282-303`, `:638-681` |
  | `described.py` | a row from a `CombatEffect`: `described_option` and its amounts and condition notes | `:1331-1587` |
  | `spell_rows.py` | spell rows, the caster's DC, bonus and modifier, `spell_named` | `:607-635`, `:684-840`, `:934-941` |
  | `monster_rows.py` | a stat block's rows | `:842-1072` (but `_spell_named`) |
  | `weapon_rows.py` | moved; gains the weapon, mastery and Shove rows and `wielded_weapons` | `:1074-1140`, `:1677-1683` |
  | `feature_rows.py` | feature rows and their uses | `:1142-1328` |
  | `effect_options.py` | moved; keeps the categories, `effect_options`, the standard actions, the Opportunity Attack and area rows | `:98-105`, `:1589-1726` |
  | `pick_ranges.py` | how far a pick reaches | `:1729-1779` |
  | `trigger_rows.py` | moved; gains the triggered rows, a badge's row, regained uses | `:1782-1936` |
  | `row_notes.py` | moved as it is | |

- A private name another module reads becomes public (no underscore).
  `picker/__init__.py` lists the modules; it re-exports nothing.
- Importers change in the same commit; `test_text_readers`' keys follow
  the regexes; the file-size allowlist loses its entry; the
  `combat-effects` skill, its script and the two agents name the new
  paths. The plans' history keeps the old ones.

**Verify:** every moved definition's syntax tree is the old one but for
the renames (a scratchpad script); the picker goldens; the 62 test files;
pyright on `combat/fight` and `combat/ui`.
**Status:** done 2026-12-13, as designed but for one move (R51).
`combat/fight/picker/` has the twelve modules (2,473 lines; the longest
`effect_text.py` 502, then `described.py` and `weapon_rows.py` 300).
`UNKNOWN_BONUS` moved from `weapon_rows.py` to `row_line.py`, since
`described` reads it through `row_line` and `weapon_rows` reads
`described`: in `weapon_rows` it made an import cycle. Sixteen names went
public: `REPEATS_THE_SAVE`, `ANY_UPCAST`, `CANTRIP_STEP`,
`inflicted_condition`, `read_gain`, `upcast_dice`, `with_cantrip_level`,
`roll_summary`, `unknown_number_notes`, `with_modifier`,
`character_level`, `described_option`, `spell_named`, `NAME_ALONE`,
`weapon_options` (beside the weapon's own `weapon_option`, as
`spell_options` sits beside `spell_option`) and
`described_feature_options`. 46 importers changed (9 UI modules, 6 in
`Fight/`, 31 tests; five took `EffectOption` or `MONSTER_ACTION`, which
`effect_options` only imported, from `saves`), and the `combat-effects`
skill's script, which had `effect_options as eo`. All 138 moved
definitions have the old syntax tree but for the renames. The picker
goldens are unchanged; 1,897 tests pass; pyright is clean on
`combat/fight`, `combat/ui` and the skill's script.

### Step 2: One rule, one place

**Goal:** K3, K4.
- `_trigger_row_uses` finds its feature with `owned_feature`.
- `own_uses(char, name, most) -> Uses`: the uses left of a row that
  counts its own, read by the three places.
- `actions_by_name(actions)`, the first of a name winning (the rule
  `effect_options` already keeps for DI-081), read by `effect_options`
  and `opportunity_attack_row`. The second changes only for two Actions of
  one name; check that no stat block has that.
- `EffectRoll.SAVE` and `EffectRoll.ATTACK` instead of the text.

**Verify:** goldens; the picker tests; pyright.
**Status:** done 2026-12-13 as designed. `trigger_rows._trigger_row_uses`
finds its feature with `owned_feature`; `feature_rows.counted_uses(char,
name, most)` is the uses left of what char counts by name, read by
`feature_uses`, a row with its own count and a triggered row's;
`monster_rows.actions_by_name` (the first of a name wins) is read by
`effect_options` and `opportunity_attack_row`, and `_NAME_ALONE` is
private again. None of the 559 stat blocks has two Actions of one name, so
the Opportunity Attack row picks the same action. The six comparisons use
`EffectRoll`'s members. Goldens unchanged; 1,897 tests pass; pyright
clean on `combat/fight`.

### Step 3: Action costs by member

**Goal:** K5, CS-046's picker part.
- `FEATURE_ACTION_COSTS: dict[ActionType, ActionCost]` and
  `CASTING_TIME_COSTS: dict[CastingTimeType, ActionCost]`, read with
  `.get(member)`; `feature_action_cost` and `casting_time_cost` return
  `ActionCost | None`. `ACTION_COSTS` goes if nothing else reads it.
  Find out first why `casting_time_cost` catches `ValueError`.
- `EffectOption.action_cost` typed `ActionCost | None`. `CustomEffect`,
  `resources.py` and `StepResult.spent` stay `str` for the Fight area;
  `ActionCost` is a `StrEnum`, so they take it as they are.

**Verify:** goldens; the picker tests; pyright.
**Status:** done 2026-12-13, with one listed change. `costs.py` has
`FEATURE_ACTION_COSTS: dict[ActionType, ActionCost]` (read by
`feature_action_cost` and `described_option` with the member) and
`CASTING_TIME_COSTS: dict[CastingTimeType, ActionCost]`; both functions
return `ActionCost | None`, as do `described_option`'s `action_cost` and
`EffectOption.action_cost`. `ACTION_COSTS` is gone. `casting_time_cost`
no longer catches `ValueError`: every spell's casting time reads
(`test_spell_fields`' every-record test checks it, and none of the game's
spells raises), so a casting time that can't be read now fails loudly
instead of costing no action (P8). Goldens unchanged; 2,264 tests pass
(the picker's, `test_combat_ui_custom_effect`, `test_spell_fields`);
pyright clean on `combat/`. CS-046 keeps `CustomEffect`, `resources.py`
and `StepResult.spent` for the Fight area.

### Step 4: Named records for the results

**Goal:** K6. Frozen dataclasses: `InflictedCondition`, `RollDamage`
(rolls, what follows, whether it adds the modifier), `EffectAmounts`,
`SpellCast` (its spell a `Spell`), `RowName` (name, greyed out),
`SlotChoice` (label, level). Readers change in the same commit, the
dialog's and `resources.py`'s of `spell_slot_choices` too.

**Verify:** goldens; the picker tests; pyright.
**Status:** done 2026-12-13, with two changes from the design. The
records are `InflictedCondition` (name, other, until, note) and
`RollDamage` (rolls, after, adds_modifier) in `effect_text.py`,
`EffectAmounts` (rolls, upcast, kind, notes) in `described.py`,
`Availability` (row_name, unavailable; the design's `RowName`, named for
the function that makes it) and `SpellCast` (its spell a `Spell`) in
`monster_rows.py`, and `SlotChoice` in `costs.py`. `_monster_spell_options`
and `_monster_spell_option` take a `SpellCast` instead of its three
values. Added: `WeaponHit` (rolls, notes) for `weapon_rolls`, a pair the
findings missed. Readers changed with them: `monster_effect_text.py`
(`inflicted_condition`), `resources.py`, the Use / Cast dialog and two
tests (`spell_slot_choices`). Goldens unchanged; 2,235 tests pass;
pyright clean on `combat/` (the one error in
`tests/combat/ui/test_pact_slots.py:185` is CS-062's, from before).

### Step 5: Types for the parameters

**Goal:** K7. `spell: Spell`, `feature` and `parent: Feature`, `sheet:
Character | None`, checked against the layering test first;
`spells_by_name() -> dict[str, Spell]`; `described_option` takes the
fields it passes on by name.

**Verify:** goldens; the picker tests; pyright on `combat/fight` and
`combat/ui`.
**Status:** done 2026-12-14, with what the types found (R52). Every
parameter and return in `picker/` has a type: `spell: Spell`, `feature`
and `parent: Feature` (an item is a `Feature` too), `sheet: Character` or
`Character | None` where the code handles none, `spell_named -> Spell |
None`, `owned_feature -> Feature | None`, `weapon_rolls`' parts a
`list[BonusPart]`. `described_option` names the nine fields it passed on
(`row_name` to `weapon_attack`), which takes it to 158 lines: the
long-function ratchet lists it at that until Step 7 splits it. The types
found two things. The weapon rows take `sheet: Character`: a combatant
with weapons is a player, which has its sheet, so `effect_options` reads
`who["_stat_block"]` beside them and `_shove_options` and
`_mastery_options` lose their dead `sheet is None` checks. And
`FeatureActivation.action_type` is declared as the enum or its text,
though it is always the member once built (CS-063, a `model/` change):
`feature_action_cost` converts with `ActionType(...)` until that's fixed.
Goldens unchanged; 2,226 tests pass; pyright clean on `combat/`.

### Step 6: Text built from values

**Goal:** K8. A monster's spell row is built without the slot note
instead of having it cut out, and its summary is built from the rolls at
its level instead of being patched.

**Verify:** goldens; the picker tests.
**Status:** done 2026-12-14, all three, by giving each row builder the
value before it writes the text (R53). `spell_options` takes `cast_at`,
the level a stat block casts the spell at, which spends no slot: its rows
are built without a slot or the slot note, with their amounts at that
level and nothing left to upcast (`described_option`'s `cast_at`, through
`_cast_at`, and `_text_spell_option`'s). `_monster_spell_option` passes it
and no longer patches the summary, recomputes the rolls or cuts the note;
`_without_slot_note` and its regex are gone. The arithmetic of "each part
gains its upcast per level above" is `saves.upcast_rolls`, which
`EffectOption.rolls_at` reads too. A spell's or feature's attack made
with a weapon asks `weapon_rows.fitting_weapons` first, and with a weapon
that fits, `described_option(bonus_from_weapon=True)` leaves out the
unknown-bonus note that `_with_weapon` used to cut. Goldens unchanged;
2,226 tests pass; pyright clean on `combat/`. `described_option` is 166
lines now (its cap raised again, for Step 7).

### Step 7: The described row in named parts

**Goal:** K9. `described_option` calls named parts for the roll's numbers,
the line and the notes; `roll_summary` and `unknown_number_notes` take
the values they read, not an `EffectText`.

**Verify:** goldens; the picker tests; pyright.
**Status:** done 2026-12-14. `row_line.RollNumbers` (attack or save, ability,
DC, bonus) is what `roll_summary` and `unknown_number_notes` read; the
half-on-save and the condition shown are plain arguments. `described.py`
has `_roll_numbers`, `_notes`, `_line`, `_type_choices` and
`_condition_untils`, and builds no `EffectText`. Goldens unchanged, 2,251
picker and structure tests pass, pyright clean on `combat/`.

### Step 8: Docstrings say what and when

**Goal:** K10, and the module headers say what each module holds.

**Verify:** the syntax trees are identical but for docstrings; tests.
**Status:** done 2026-12-14. The plan history is gone from the package's
docstrings and comments (arena steps 21, 22 and 24, 6.9, 9.11, DI-121, Q42,
the plan path, "moved out of effect_options.py"), and `row_notes`'s header
names `described.described_option` instead of its old path. The eight
functions without a docstring that aren't a `__repr__` or a one-line
closure have one. A scratchpad script compared every module's syntax tree,
docstrings left out, with the one before: all 13 identical.

### Step 9: Close the area

Full suite; a `code-reviewer` pass on the area's commits; close the code
smells it fixed (CS-046 and CS-047 get notes on what is left).
**Status:** done 2026-12-14 (R54). The full suite passed at 5409803c
(13,177 passed, 7 skipped, 19 xfailed). The `code-reviewer` dumped every
EffectOption field of 24,147 rows (153 builds, all 559 stat blocks) from
exports of 2bda19df and 5409803c and found them byte-identical, so the
area changed no behaviour. Its four low findings are fixed: see R54.
CS-046 and CS-047 have notes on what's left (the Fight area's half), and
CS-046, CS-047, CS-049 and CS-052 have their new picker locations.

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

1. **The principles (P1-P12) are the yardstick** (the user, 2026-12-07: clean,
   readable, well designed beats short and hacky, even at the cost of more
   code and refactoring).
2. **No feature or agent branches, no worktrees** (the user, 2026-11-10):
   every step lands in the main checkout and is pushed to origin main.
3. **`combat/lasting_effects/` first, then `combat/arena/`** (Q2, settled by its
   own rule: main session, 2026-12-08, R1). Effects has the most signals per
   1,000 lines (52), 8 open code smells, and overlaps the UI plan only in
   its step 9a, which Effects' Steps 1 and 2 now do. Arena comes next
   (44, two smells, names only). `Fight/` waits for the UI plan's 5.4. The
   user can reorder.
4. **The principles are the rules of the whole repo** (the user,
   2026-12-09: "I want them to be the rules of this repo"). They moved,
   with the Signals table and the general half of the process and
   constraints, into the `coding-guidelines` skill, which agents that write
   or review code preload and which `subagent-protocol` points every agent
   at. This plan keeps what is about `combat/` (R8).
5. **A map file with an invalid value fails to load** (Q9; the user,
   2026-12-09: "do step 8 with your recommendations"). A key a map file or
   a fight log's map lacks keeps its default; a value it has that isn't
   valid raises `ValueError` naming the cell (or the combatant, for a
   starting cell) and the key. Heights stay clamped to the painter's
   ±500 ft.

## Open questions

- **Q1. dataclasses or attrs for new types in `combat/`?** `combat/` uses
  stdlib dataclasses almost everywhere (37 files against 1 using attrs),
  while `model/content/` (CombatEffect and its parts) uses attrs.
  *Suggestion:* dataclasses in `combat/`, attrs where a type extends one in
  `model/content/`. Don't convert existing types only for consistency.
- **Q2.** Settled: Decision 3.
- **Q3. The combatant dict.** A fight's combatants are dicts typed by the
  UI plan's `Combatant` TypedDict (its step 2). P4 asks for objects. Is a
  combatant class in scope for this plan, or the UI plan's?
  *Suggestion:* the UI plan's, since it touches every module. This plan
  works with the TypedDict as it is.
- **Q4.** Settled: its suggestion is the rule in the `coding-guidelines`
  skill (R8). It asked: **how strict is "behaviour doesn't change"?** A `repr` or a debug
  string may change (as MonsterAbilities' `repr` did). *Suggestion:* yes for
  `repr`, logging text and tool output that nothing reads back. No for
  anything the GM sees, a log holds or a golden records, unless the step
  lists it.
- **Q5. Who does an area's steps?** *Suggestion:* the main session for the
  pure moves (Effects' Steps 1-2: scripted, checked by AST and the
  snapshot), and `combat-simulator` (opus) for the design steps, one at a
  time, each briefed with its step's text, the snapshot recipe and the
  off-limits files.
- **Q6 (settled, main session, 2026-12-09, R11: the suggestion).** **Where do the plain-English text helpers live?** `_a` ("a"/"an") and
  `_and` (an "and" list) are copied in `Effects/`, `Fight/gates.py` and
  `arena_mixin.py`. MonsterAbilities' `StatBlockText.joined` is the same
  kind of helper. *Suggestion:* a small `utils/wording.py` (`a_or_an`,
  `and_list`, `joined`): they are English, not combat, and three packages
  need them. `StatBlockText` imports `joined` from it. The alternative,
  `combat/lasting_effects/wording.py` (Effects is the lowest Combat package), puts
  English under the rules.
- **Q7. Does the Effects area reach into `model/content/`?** Step 8 (sight as
  a field) changes `CombatModifiers.py`, `RulesConditions.py` and a spell.
  *Suggestion:* yes, as one step, since the reader is in `Effects/` and
  the meaning of the content doesn't change. Check the effects plan's open
  steps first.
- **Q8 (settled 2026-12-15: done, CS-048).** **A requested duration (`CustomEffect.duration`, `EffectOption.until`)
  as a record?** CS-048's request side is a dict (`{"seconds": n}`,
  `{"until", "of": "source" | "target" | "current"}`) or a `(str, str)`
  tuple, made in `Fight/` and the dialog. *Suggestion:* a frozen
  `DurationRequest` in `active_effects.py` (where `duration_entry` reads
  it), with `of` a `StrEnum`, if `CustomEffect.duration` is never written
  to a log. If it is, it waits for the Fight area, which owns how a
  `CustomEffect` is logged.
- **Q9 (settled: Decision 5).** **Should a map file with an invalid value fail to load?** Map files
  (`maps/*.json`) and a fight log's `"arena"` are read leniently today: an
  unknown ground, light or cover becomes plain ground, a height that isn't
  a number becomes 0, and a bad starting cell or terrain entry is skipped,
  all silently (Arena's A17). Only the Map Painter writes them.
  *Suggestion:* a missing key keeps its default (older files have fewer),
  and a present but invalid value raises `ValueError` naming the cell and
  the key, so a hand-edited or damaged file is found rather than played
  on a quietly different map. Heights stay clamped to ±500 ft., which is
  the painter's range, not a repair. The alternative, keeping the lenient
  reading and logging a warning, keeps every file opening but still plays
  the wrong map.
- **Q10 (settled, main session, 2026-12-10, R33: the suggestion).** **Does the loose modules' Step 7 reach into `Fight/` and the UI?**
  A player's `"ac"` as a number (CS-044) and `"size"` as the enum (CS-053)
  are made in `new_combatant.py` and `wild_shape.py`, but read in
  `Fight/attack_rolls.py`, `Fight/attacks.py`, `Fight/gates.py`,
  `Effects/stats_in_use.py` and the card's AC text in the UI.
  *Suggestion:* yes, as one step, like Effects' Step 8 reached `model/`:
  the readers change in the same commit as the shape, and the card shows
  the same sentence. The alternative, waiting for the Fight area, leaves
  the regex on every attack until then.
- **Q11. The XP sums in an encounter's `difficulty=`.** Texts such as
  "Moderate for the full party (6x level 4): 2500 XP, 2300 net of
  Greypaw" are worked out by hand from the stat blocks' CRs, which
  balancing a homebrew monster changes, and nothing checks them.
  `combat/encounters/difficulty.py` computes the same numbers.
  *Suggestion:* leave the texts as they are in this plan: they are the
  GM's notes, and computing them changes what the GM sees. A later change
  could show the computed rating beside the note in Load Encounter, or
  have `prepare_encounters --check` warn when a note's XP differs.

## Revisions

- 2026-12-07: skeleton written from the MonsterAbilities cleanup (Steps 0-10).
  Principles P1-P12, the Signals table, the process and the area list.
  No area is inventoried yet.
- 2026-12-13, R50: with every area Decision 3 allows done, `Fight/`'s
  picker is claimed as a sub-area (main session). The process allows
  splitting an area and working between the UI plan's slices; 5.4's next
  slices read the picker's rows but don't move its code, and it holds
  the largest Qt-free file left (`effect_options.py`, 1,936 lines, which
  the UI plan's 9a splits). Step 0 done, findings K1-K10, Steps 1-9
  designed.
- 2026-12-13, R51: Picker Step 1 done. `UNKNOWN_BONUS` (the note a
  described attack row gives when nobody's bonus is known) went to
  `row_line.py` instead of staying in `weapon_rows.py`, which would have
  made `described` → `row_line` → `weapon_rows` → `described` a cycle.
  The split script also showed `_ANY_UPCAST` and `_with_cantrip_level`
  crossing modules, which the design's list missed. The UI plan's 9a row
  for `effect_options.py` is done by it; its file-size allowlist entry is
  gone. Process note: `git mv` leaves the moves staged, and a commit plan
  refuses a path with staged changes of its own; `git restore --staged`
  them before handing the commit over.
- 2026-12-14, R52: Picker Step 5 done. Naming `described_option`'s
  pass-through fields took it over the 150-line cap; it is on
  `LONG_FUNCTIONS` at 158 until Step 7 splits it, rather than squeezed.
  The types showed `FeatureActivation.action_type`'s declared type is
  wider than its value (CS-063, logged for `model/`).
- 2026-12-14, R53: Picker Step 6 done with a different shape from the
  design. Rather than building a monster's row and fixing its summary, the
  level travels into the row builders (`cast_at`), so the slot note is
  never written and the summary's damage is the row's own; the weapon
  rows likewise ask first whether a weapon fits. The new parameters took
  `described_option` to 166 lines; its ratchet entry follows until Step 7.
- 2026-12-14, R54: Picker Step 9 closes the area, with four review fixes.
  (1) Step 6's `bonus_from_weapon` dropped every unknown-number note, not
  only the attack bonus's: `unknown_number_notes(roll, bonus_from_weapon)`
  now drops just that one (a test pins it). The caller's weapons are
  worked out once and passed to `with_weapon_rows`, which no longer looks
  them up again. (2) `effect_options`' `all_spells` is
  `Iterable[Spell]`. (3) A test fake gave its weapons no sheet (`None`
  against `sheet: Character`); it has one now. (4) Stale paths in
  `combat-effects-plan/design.md` and an agent memory. Left for later:
  `effect_options` still returns (category, rows) pairs that callers
  unpack by position (not a K finding).
- 2026-12-08, R1: Q2 settled by counting. A scratchpad script counts the
  Signals table's patterns per area (per 1,000 lines: Effects 52, Fight 49,
  Arena 44, CombatUIQt 38, loose 21, Tools 12, Campaigns 2). It also
  counts open code smells (Effects 8, Arena 2). Effects comes first
  (Decision 3). The Areas table now has the counts.
- 2026-12-13, R49: the `coding-guidelines` skill has P13-P16
  ([coding-guidelines-plan.md](coding-guidelines-plan.md)), and findings
  from here on may name them. Of the findings so far, E4-E6 and every
  area's "one rule, one place" step are P13, E15 is P15, E17 is P16; they
  keep the P12 and P5 they were filed under.
- 2026-12-13, R48: the campaigns area is done (7d28496d, ed8f5183,
  4a0302ca, then the review fixes). A lesson for the next area: when a
  step deletes or renames a file, grep `.claude/agents/` and
  `.claude/skills/` for its name case-insensitively too; Step 3's grep
  matched the folder path and missed the agent prompt's bare
  `Campaign.py`. The areas left are `Fight/` (after the UI plan's 5.4) and
  `CombatUIQt/` (after its step 7).
- 2026-12-13, R47: Campaigns Step 3 done. Besides `ENCOUNTERS.md`, two
  more documents told a new campaign to copy a one-line `Campaign.py`:
  `campaigns/CHEATSHEET.md` (its layout tree too) and `HOWTO.md`; both now say
  to make its `Campaign` in `campaigns.py`. `test_combat_ui_structure.py`'s
  `REPEATED_BY_DESIGN` keeps only `encounters.py` for a campaign folder,
  and the UI plan's rule on name clashes says the same.
- 2026-12-13, R46: campaigns/ claimed, the next area Decision 3's
  rule allows (`Fight/` still waits for the UI plan's 5.4, `CombatUIQt/`
  for its step 7). Step 0 done (snapshot, 92 tests, pyright clean),
  findings G1-G4, Steps 1-4 designed, Q11 opened. The area is mostly
  content, so it has four small steps.
- 2026-12-13, R45: the combat/tools area is done. Its ten steps are
  pushed (158010e9 to bb974644, then the review fixes). Two process notes
  for the next area: comparing against HEAD with `git stash` is unsafe
  while commit agents run (use `git show HEAD:<file>` into the
  scratchpad), and two git-commit agents at once share a message file in
  the scratchpad, so run them one at a time.
- 2026-12-13, R44: Tools Step 8 done, with two changes. The size names
  (`_SIZE_NAMES`, a seventh hand copy) come from `CreatureSize` too. The
  derived condition map lacks the old map's "bloodied" and
  "concentrating", which `Condition` has no members for: the old map would
  have written `Condition.BLOODIED`, a name that doesn't exist, into a
  generated file. Now such a value is kept as text and flagged like any
  other unmapped one. No raw monster has either, so no output changes.
- 2026-12-13, R43: Tools Step 4 done, with two changes from the design.
  The lookup is `find_one -> Match`, raising `MonsterNotFound`, not
  `Match | str` or a `Lookup` record: the CLIs print the error and go on
  to the next name, and a `str` beside a `Match` would be one value with
  two shapes. `check_monster.py` keeps its own lookup: it prints a
  different message ("use the exact combatant_type") for the agents that
  run it, so only the walk over a module's classes is shared with it.
  `fill_template` lives in `monster_stats` beside the data both reports
  embed.
- 2026-12-13, R42: Tools Step 6 done. The roster is
  `campaign.member_names()`, not `character_names(campaign.players())` as
  designed: `member_names` already returns exactly that, so the report and
  its test read the campaign's own method. A player whose builder fails
  now stops the report with the builder's error, where `player_roster`
  printed a warning and left the player out (the `except` the design
  removes).
- 2026-12-13, R41: Tools Step 3 done, with two additions. `ImpliedCr.text`
  ("<=0.00", ">=30.00", "4.37", "n/a") is the one place a clamped value
  gets its prefix. The CLI and `check_monster.py` each wrote that mapping
  themselves, which was Step 4's kind of finding, but it comes with the
  record. `monster_cr_compare.py`'s table rows were 7-tuples sorted by
  `r[3]`, and are now a private `_Row(match, assigned_cr, implied,
  score)`.
- 2026-12-13, R40: Tools Step 5 done. A broken log's outcome is its
  `BrokenLogError`, not `None` plus an error text: one field that is either
  what happened or why nothing could, read in one place (`Prepared.text`).
  The "would be ..." wording stays in the tool. It is what the tool says,
  not what happened to the log, so `LogPreparation` holds only the
  outcomes. `prepare_log`'s results ("prepared", "updated", ...) are text
  too, but only tests read them, so they stay text until something reads
  them.
- 2026-12-13, R39: Tools Step 2 done, with `MonsterData` brought forward
  from Step 3. Once `extract_module` gave `MonsterStats` records,
  `extract_all`'s dict of lists could no longer go into the reports'
  `json.dumps` as it was. So its record, with `as_json()`, came in the
  same step. The alternative was converting the dicts back in both
  reports, only for Step 3 to undo that.
- 2026-12-13, R38: `combat/tools/` claimed and inventoried (T1-T10), with
  Steps 1-10 designed. The area's core is the monster statistics model that
  `monster_score.py`, `monster_cr_compare.py`, both reports and the
  balance-monster skill share. Its one table of attributes (Step 2) is the
  center of the cleanup. `scrape_monsters.py` is left out: it is
  network-bound, and the UI plan's 12f moves it to `tools/scrapers/`. The
  snapshot reads only outputs (CLI text, HTML, generated code), so it
  needs no lookup by home across the moves, as Effects' and Arena's did.
- 2026-12-13, R37: the loose modules' area closed. Its review found that
  Steps 4a and 5 had missed callers in scripts no check covers: a skill
  script and the root `run_combat_simulator.py`. R31 had already noted that
  kind of miss once. So the `coding-guidelines` skill's "Changing existing
  code safely" now says to grep those scripts, run pyright on them by name,
  and look for callers that unpack a changed return shape. The
  `character_names(party)` helper exists because the runner already holds
  the built party, and `member_names()` would build it again. Its error no
  longer names the campaign, but no finished character reaches it.
- 2026-12-13, R36: loose Step 10 done, with one name more than designed.
  `"active_spells"` has a constant too (`Arena/lasting.ACTIVE_SPELLS_KEY`),
  so it switched as well. `"concentration_checks"`, `"action_uses"`,
  `"ac_above"` and `"ac_at_most"` stay as text, because no module defines
  them as constants. They are the UI's and `Fight/`'s, so they get their
  constants in those areas.
- 2026-12-13, R35: loose Step 9 done, with one change from its design.
  `session_label` reads a table, not a property on `SessionType`. It also
  has to name an older log's `"adventure"` entries, and R28 kept that type
  out of the enum. A table keyed by the stored text holds both, and an
  entry with no type the feed knows reads "Session". Before, a made-up
  type was spelled out from its text, but no log has one. To give the new
  log's file name a `datetime`, the caller needs the time as both the
  `datetime` and the stored text. So `player_log.timestamp(moment)` holds
  the format, and `now()` uses it.
- 2026-12-13, R34: loose Step 8 done as designed. `stat_block_statistics`
  holds the 21 entries a stat block gives as written. Its docstring says
  what it leaves to each builder (AC, size, scores, saves, skills,
  resistances), so a reader can tell it is a subset on purpose. The keys
  come in the same order as `_STAT_BLOCK_KEYS` did, so the form's `kept`
  and `added` lists don't change. A monster's dict now gets its keys in
  another order, which nothing reads: the goldens and the snapshot sort
  them, and undo copies by key. CS-004 stays open for its other seven
  copies. It gets a note that the Wild Shape copy is gone.
- 2026-12-10, R33: loose Step 7 done, and Q10 settled as suggested (the
  readers in `Fight/`, `Effects/` and the UI changed in the same commit).
  Two changes from its design. A player without a Shield shows only their
  AC on the card ("15", which was "15 (no Shield)"): the sentence is
  shown only with a Shield (`has_shield`), as a monster or Wild Shape
  form already showed the number alone. Keeping "(no Shield)" would have
  needed a key that is there but None to mean something its absence
  doesn't, and a form (which sets it to None) would have started saying
  it. The `try`/`except ValueError` was in `Effects/stats_in_use.py`
  only (`Fight/gates.py` already read `size_in_use`). About 60 test dicts
  across 25 files gave a size as text. They give the member now, and the
  turn list's test case of a "resumed fight's" text size went, since no fight
  holds one.
- 2026-12-10, R32: loose Step 6 done, with three changes from its design.
  The difficulties are properties, not fields: they follow from the XP and
  the thresholds (P2), and with allies there are two of them
  (`difficulty`, rated on `net_xp`, and `monsters_difficulty`). `as_dict`
  went instead of becoming `dataclasses.asdict`: once the `__main__` block
  was tests, nothing read it. The `--difficulty` report is the same but for
  its numbers' ".0": "Adjusted XP" and "Net XP" printed the old float.
  Running the report for every scenario found `yellow_capes_patrol`
  crashing on a basic stat block without a CR (DI-153), the same before and
  after; it isn't this step's to fix.
- 2026-12-10, R31: loose Step 5 done, with three changes from its design.
  A builder class called with nothing fits `Callable[[], CharacterBuilder]`,
  so `PartySpec.members` needs no Protocol of its own. Typing
  `Campaign.players` showed that `Character.character_name` is Optional
  even on a finished character (CS-062, logged for `model/`, which is
  outside this area). `Campaign.member_names()` reads the names and raises
  ValueError for a missing one; `prepare_encounters` uses it, and the
  Curse of the Lich party filter checks for None. The test of a plain-list
  party went with the feature, and the test of a prepared log without
  summons lost its unused sheets (and `HANNA_BUILD`).
  `ENCOUNTERS.md` no longer offers a plain list.
  It missed three callers in `.claude/skills/` (the run-apps and
  combat-ui-explore scripts' `sheets=`, `effects.py`'s
  `party_spec`), which a repo-wide search for the old names finds; they
  were fixed after Step 7 (DI-154). A step that removes a name greps
  `.claude/skills/` too.
- 2026-12-10, R30: loose Step 4b done, with one change from its design.
  The probe showed `isinstance(value, dict)` doesn't narrow to a
  TypedDict, so a `TypeGuard`, `summoning.is_summon_event`, reads a log
  event's value as a `SummonEvent`, with no `cast`. `Fight/rebuild.py` had
  a third copy of the check; it reads the guard too, so the rule has one
  place.
- 2026-12-10, R29: loose Step 4 split in two: 4a the records, 4b the
  TypedDicts after their probe. In 4a `Round` was already there (Step 2,
  R27). `KnownSpell` lives in `Fight/combatant.py`, not `new_combatant.py`,
  so `PlayerKeys` can name it without an import cycle. The golden
  `combatants.json` changed: it writes a combatant through
  `LogJSONEncoder`, which writes a record field by field. No log holds a
  player's `spells_with_level` (a log keeps only `PLAYER_FIGHT_KEYS` of a
  player), so no file a GM keeps changes. `summons.summon_source` still
  returns a 4-tuple (owner, sheet, feature, spec): it is `Fight/`'s, for
  its area.
- 2026-12-10, R28: loose Step 3 done, with one change from its design.
  `SessionType` has no `ADVENTURE`: nothing reads or writes that type (old
  adventure entries are read by their keys, not their type), so a member
  would be dead. The `difficulty.py` self-check under `__main__` now
  prints the result's `as_dict()` with the member's repr; nothing else
  reads `as_dict`, and Step 6 replaces both.
- 2026-12-10, R27: loose Step 2 done, with four changes from its design.
  `rounds` gives a `Round` record now, not the tuple Step 4 would have
  turned into one. `title_from_id` lives in `utils/wording.py`, not
  `Encounters/campaign.py`: the session labels in `Logs/` and the UI use it
  too, and it is wording, not a campaign rule; no test read the fallback
  title, so none changed. `event_text` stays, because the UI's log feed
  and Undo read bare lines; `session_rounds` keeps its dict of round lists,
  because replay and statistics read that shape. Both switch in their own
  areas, and CS-054 stays open for them. The carry-over helper is named
  `carried_past_the_fight`, and the name rule got a sibling,
  `create_name`, which `_definition_of` needed too.
- 2026-12-09, R26: the loose modules claimed, next after Arena. Every area
  left waits for a UI plan step. `Fight/` waits for its 5.4, an XL step
  still moving code in. The loose modules wait for its 10b, which is only
  moves and is designed. So this area's Step 1 does 10b, as Effects' Steps
  1-2 did 9a. Step 0 done (snapshot of 357 lines, 3,071 tests, pyright
  clean), findings L1-L23, Steps 1-12 designed, Q10 asked. Two things
  10b's layout didn't foresee. Its merge of `Summons.py` into
  `Fight/summons.py` makes three import cycles (L3), so the two stay apart
  as its Q10 says, under the name `summoning.py`. And `Effects/` and
  `Arena/` import three one-key readers from `Summons.py` and
  `PartyAllies.py`, which import `Effects/` back (L2), so those readers
  move to `Effects/sides.py` first. The area has four open code smells of
  its own (CS-042, CS-044, CS-053, CS-054) and a part of CS-004.
- 2026-12-09, R25: Arena Step 11 done, and the area closed. The full suite
  passed (13,131 passed, 7 skipped, 19 xfailed). The `code-reviewer` pass
  over Steps 1-10 found no behaviour change but Step 8's, and in it a bug,
  fixed here: a map that fails to load stopped the window halfway.
  `_load_log_from_path` read the map after the log's combatants had
  joined, so a log or painted map with a bad value left the window with
  the new combatants and the old log; it now reads and checks the map
  first. And `_place_on_arena` reads the painted map again as a fight
  starts, after the phase has changed; a file broken since the encounter
  opened now gives no starting cells and the status line says which file
  and value, instead of stopping the switch to combat. R22's "as a missing
  definition already stops a log" was wrong: that one raises before
  anything changes. Two tests cover them (`tests/combat/ui/arena/test_map_painter.py`).
  It also found docstrings that weren't true, fixed: `walking_speed_ft`
  said "there is no Swim Speed field" (there is; it doesn't count),
  `geometry.py` and `areas.py` said nothing outside geometry reads a
  cell's coordinates (`areas.side_name` does: logged as CS-061),
  `terrain.py` pointed at `arena.py` for the movement rules (they are in
  `movement.py`, `walking.py` and `placement.py`), five module headers had
  first lines over 100 characters, and `maps.py` ended "as before". The
  other things it checked held: no truth test of a `CoverReading`, no
  tuple read of the new records, no `Cell` passed to `Cell.of`, every
  saved kept area upgraded on the one path that reads them back, and the
  Map Painter can't write a map the strict reading refuses (300 random
  maps round-trip). CS-056 was closed in Step 2. CS-004 and CS-060 stay
  open, out of this area's scope.
- 2026-12-09, R24: Arena Step 10 done as designed. The 54 lines of plan
  history in `combat/arena/` docstrings and comments are gone: plan paths,
  step, Decision and Q numbers, "Later" and "before step 24". Where one
  stood for a reason, the text gives the reason: a new grid shape needs
  no change outside `geometry.py` (the arena plan's Decision 3), an aim
  past a range is warned about because the GM may know better (its
  Decision 19), there is no Swim Speed field (its Q7), the default map is
  24 x 16 cells (its Q1). Most already said the rule beside the number,
  which is now all that's left. `__init__.py` lists all 16 modules.
- 2026-12-09, R23: Arena Step 9 done, with one change from its design.
  `name_with_note` moved from `StatBlockText.py` to `utils/wording.py`
  beside the new `plural`, as `joined` did in R11: it is English, and
  `MapObject.describe` and the stat blocks' traits both use it now. Its
  importer (`Traits.py`), its test and the two skills that list the
  helpers (`coding-guidelines`, `monster-stat-blocks`) name
  `utils.wording`. `time_left_text` uses `plural`, `MoveRule.text`
  `a_or_an`, and `AreaOfEffect.text` joins its size, shape and "around
  you" / "from you" with `joined` instead of appending to the text.
  `AttackRange.range_text` writes its two whole texts ("80/320 ft.", "120
  ft.") instead of gluing an optional "/320", and `AreaPrompt.prompt`
  picks its "when" with if / else instead of overwriting it.
- 2026-12-09, R22: Arena Step 8 done, and Q9 settled as suggested
  (Decision 5), with three changes from its design. A file's cell is read
  by a new `Cell.read(data, where)`: two whole numbers in a list, or a
  `ValueError` naming `where`; `Cell.of` keeps reading what a combatant or
  record holds (`Sequence[int]`, no `Cell`). An object's `blocks`,
  `difficult` and `hazard` must be true or false and its `name` text: a
  `bool()` read made `"false"` true, so they count as invalid values too.
  `read_map` puts the file's path in front of the error, so the GM sees
  which file; a fight log's map raises from `Fight/log.saved_map` without
  one, as a missing definition already stops a log from opening (no new
  dialog). The rest is as designed: "none" is still no cover, a missing
  key keeps its default, a height past ±500 ft. is clamped, and an entry
  that isn't a cell is refused. Pyright then found two readers of a kept
  area's `aim` in the arena mixin that checked it for None and read it
  again; each reads it once into a local.
- 2026-12-09, R21: Arena Step 7 done, with two changes from its design.
  The weapon table stays a dict, now `dict[type[AbstractWeapon], tuple[int,
  int]]` keyed by the 16 classes (imported from `content.items.
  Weapons`), and keeps its name `WEAPON_RANGES_FT`, in `ranges.py`;
  `_table_range` returns the first class the weapon is an instance of.
  That is the same answer as the `__mro__` walk because no class in it is
  made from another (checked). Its (normal, long) pair stays a tuple: it
  is unpacked where it's read, and `weapon_range` turns it into an
  `AttackRange`. `Vision.ranges()` leaves out a sense the Vision doesn't
  give (`None`), as `sense_ranges` left out a falsy one: a given range is
  above 0 (`__attrs_post_init__`). Its check of the three fields still
  loops over their names, for its error text. `reach.POLEARM_MASTER` had no
  other reader and is gone.
- 2026-12-09, R20: Arena Step 6 done, with three changes from its design.
  `slot_level` is `NotRequired`: only a record cast with a slot has it
  (the dialog's `_with_slot`). The upgrade runs once, in `Fight/log._join`,
  for every combatant a log's fight is read back into (players from
  their saved state, the others laid by `lay_fight_state`); Undo copies
  records already in memory, and a summon or ally joins with fresh ones,
  so neither needs it. Since every record has its key, `area_key` takes
  only the active spell entry, and `record_rules`, `record_timing` and
  `record_move` lose their `name` (it was only the old record's
  fallback); their callers in `senses.py` and the arena mixin changed with
  them. `upgrade_kept_areas` looks a missing "rules" up as `record_rules`
  did: the first of the pick and the entry's name that is a spell gives
  its `combat_area`, even when that is None. The two tests of the old
  fallbacks moved from `tests/combat/arena/test_lasting.py` to `tests/combat/fight/test_log.py`,
  where they test the upgrade, with one that it leaves a full record
  alone. `CustomEffect.area`, the form's `area`, the dialog's
  `_with_slot`, `effects_given.area_where` / `log_area_kept` and the
  window state's `_log_area_kept` stub are typed `AreaRecord`.
- 2026-12-09, R19: Arena Step 5 done, with two changes from its design.
  `AreaName`'s fields are `caster` and `name` (not `area`), and `Entered`'s
  are `who` and `area`, so a reader writes `now_in.area.name`, not
  `.area.area`. `AreaName` is `order=True`, so `entered` sorts each
  creature's new areas by caster, then name, as it sorted the tuples.
  `arena_mixin._area_entered` takes the `AreaName` instead of a caster and
  a name. `senses._stronger`, which compared the tuples' first items, is
  now `_hides_more(a, b)`, the same test on two `AreaSight`s. Removing
  `__bool__` is a change pyright can't see (a dataclass is always true),
  so every reader of a `CoverReading` was found by hand: the one in
  `arena_mixin._distance_note` (`elif reading:`) and nine test asserts now
  read `.gives_cover`. The readers of `find_area` unpack the record as
  `found.caster, found.entry` where they used both.

- 2026-12-09, R18: Arena Step 4 done, with three changes from its design.
  Cover uses the model's `AreaCover` ("the battle map's terrain cover
  keys") as `AreaCover | None` instead of a new `CoverDegree`: one enum for
  one set of keys, though its name says "area". `None` is no cover, and
  map files read `"none"`, a missing key or an unknown one as `None`. So
  `cover._ORDER` stays, as `AreaCover` has no order. There is no enum of
  the standard actions, and adding one would reach far past Arena, so
  `movement._in_force` and the two feats use the `DASH` and `DISENGAGE`
  constants. `Movement.after` stays text, logged as CS-060. The constants
  `ENTERS` ... `ENDS`, `DARKNESS`, `DEEP_DARKNESS` and `FOG` are gone:
  callers use `AreaTiming` and `AreaSight` themselves, and
  `CombatArea.timing` returns `frozenset[AreaTiming]`. The Map Painter
  converts Qt's plain text back to `Ground` and `Light` where it reads a
  radio button, and picks cover by the combo's index (`_COVER_CHOICES`).
  The arena bar does the same with `SpeedMode`.
- 2026-12-09, R17: Arena Step 3 done as designed. `_Walker.step_cost`
  takes the height it steps from, since the start's height is the
  search's (its own anchor may be a cell `into` refuses, as for a swimmer
  out of the water). The rules `_walk_search`'s docstring listed are now
  in `_Walker._entering`'s and `step_cost`'s, each beside its code. The
  copy of `occupied`'s dict the closure kept is gone.
- 2026-12-09, R16: Arena Step 2 done, with three changes from its design.
  The one reader of the speed fields is a new `speeds.field_speeds` (the
  fields alone), under `stored_speeds` (which adds what a Movement gives):
  `walking_speed_ft` and `has_climb_speed` never counted a Movement's
  speeds, and reading `stored_speeds` would have changed that. The `bool`
  guards are gone: the builders (`PlayerCombatant.py`, `WildShape.py`)
  store `int` or `None`, as `Combatant` says. `nearest_cell` takes its
  starting cells as given: `nearest_free` leaves out those off the map
  first, as before, and `dragged_to` doesn't, so both search in the same
  order as they did. `distance_from` and `distance_ft` share a private
  `_distance_between`.
- 2026-12-09, R15: Arena Step 1 done, with three changes from its design.
  `_ANY_DISTANCE` stays private: all its readers are in `walking.py`.
  `Fight/cascade.py` imported `movements` through `arena.py`, which had it
  only because it imported it from `speeds.py`; it now imports it from
  `speeds.py` (pyright found it, as the rewriter only moves names a module
  defines). `grapples.py`'s header named `arena.GRAPPLER_KEY` and
  `arena.reachable`, and now says what the module holds. The imports of
  every `Arena/` module are grouped and sorted again (no isort here: a
  scratchpad script); elsewhere the rewritten import stands where the old
  one stood. The `map-painter` skill's index and text name the new
  modules.
- 2026-12-09, R14: Arena claimed. Step 0 done (snapshot of 14,106 lines,
  555 tests, pyright clean), findings A1-A19, Steps 1-11 designed, Q9
  asked. Arena has one open code smell of its own (CS-056) and one shared
  with seven other places (CS-004, out of scope). Two things the area
  list didn't foresee: `Arena/ranges.py` imports `Fight/` while `Fight/`
  imports `Arena/` (A3, Step 1 moves the one function), and the one kept
  area a campaign log holds is an old record with no `rules`, `key` or
  `pick`, so Step 6 needs an upgrade where fights load.
- 2026-12-09, R13: Step 12 done, the area closed but for Step 5 (it waits
  for the UI plan's 5.4) and Q8 (the request-side duration). The
  `code-reviewer` pass over Steps 4-11 found no behaviour change and these,
  fixed: `modifier_from_dict`'s old-phrase check raised TypeError for a
  list or dict `when` (now `isinstance(when, str)`, and `MODE_MODIFIERS`
  for the hand-written pair); `used_up_by_attack` would spend a `once`
  badge whose `sight` the map hadn't settled (now it needs `sight is None`,
  as it needs no `when`); `attack_plan`'s docstring still said sight
  settles a `when`; `_as_seen` says why Dodge's gate phrase is never asked;
  `judged.HOLDS` was unused (gone), and `Judged` refuses an `ask` on a
  gate that doesn't hold; `_check_sight` is typed; four docstrings Step 11
  left unreflowed are reflowed; the coding-guidelines skill's P7 example
  names `utils/wording.py` for `joined`. Its point that `rows_owner` and
  `sides(...).owner` must agree for every outcome but an attack's is now
  a test (`tests/combat/lasting_effects/test_trigger_outcomes.py`). The two `isinstance(outcome,
  KnockoutOutcome)` left in `triggers.py` stay: one narrows the type for
  the nearby knockout's fields, the other is the one outcome whose target
  may be dead. The signals (R1's count) are 46.8 per 1,000 lines, down
  from 52. P11 history is 0. What's left is nearly all `char: dict`, the
  combatant dict every area passes, which is a question for the Fight area
  or a repo-wide one, not Effects'.
- 2026-12-09, R12: Step 11 done. The 24 lines of plan history in
  `combat/lasting_effects/` docstrings and comments are gone: step and phase
  numbers, a Decision, DI/CS/R/Q ids, "plan principle N" and the plan
  paths. Where an id stood for a reason, the text says the reason
  ("not outcome_firings' status line" for Q42). Two headers were stale
  after the moves: the package's list now names `outcomes`, `firings`,
  `ability_scores` and `judged`, and `roll_plans.py` says a sight is a
  field the map settles, as a distance is.
- 2026-12-09, R8: the principles became the repo's coding guidelines
  (Decision 4). P1-P12, the Signals table and the general rules of the
  process and constraints moved to the `coding-guidelines` skill, worded
  for the whole repo and numbered as before, so the findings' P numbers
  still hold. Q4's suggestion (a `repr` or logging text may change) is
  written there as the rule. Q1 stays open; the skill says only to use
  what the package already uses.
- 2026-12-09, R11: Step 10 done, and Q6 settled as suggested.
  `utils/wording.py` has `a_or_an`, `and_list`, `if_clause` and `joined`.
  `joined` moved from `StatBlockText.py`, and its four MonsterAbilities
  importers, its test and the `monster-stat-blocks` skill's list now name
  `utils.wording`. In Effects, `triggers._a` and `roll_modes._and` are gone,
  `hits.extra_text` and `roll_plans._uncounted` use `if_clause`,
  `armor_class._base_text` lists a base and its abilities and joins them
  ("13 + DEX"), and `ComingDamage` joins its amount's parts instead of
  splitting out the double space it made. The other `" (x)" if x else ""`
  fragments stay: each is one optional part, read where it's used.
  `Fight/gates._a` and `arena_mixin._and` switch in their own areas. Also a
  fix to Step 9: its `typing.cast` for old timers broke
  `test_layering.test_no_cast`, a test Step 9's run left out. `upgrade_old_keys`
  now converts an old timer with `_old_duration`: a timer keeps the keys it
  has, a turn edge is rebuilt, and one with neither shape gets no duration
  (it could never run down).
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
  are in `combat/lasting_effects/judged.py`. `_gate_holds` and `_asked` return it,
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
  `combat/lasting_effects/ability_scores.py`, and `Fight/saves.py` and four UI
  modules import it from there.
- 2026-12-08, R4: Step 2 done as designed. `firings()` became
  `turn_firings()` in its two callers (`turn_panel_mixin.py`,
  `test_turn_triggers.py`). The word in prose and the `firings` parameters
  stay. `turn_panel_mixin.py` stays at its 1,149-line cap. The rewriter only
  handles absolute imports, so `damage_firings.py`'s relative import of
  `.triggers` was split by hand.
- 2026-12-08, R3: Step 1 done, with four changes from its design.
  `_plan` stays private: `save_plan`, its only user outside the module, is
  now in the same module as it. `tests/combat/lasting_effects/test_combat_modifiers.py` imported
  `combine_modes` through `modifiers.py`, which had it only because it
  imported it from `roll_modes`, so the test now imports it from
  `roll_modes`. `turn_panel_mixin.py`'s cap in the structure test goes 1,148 →
  1,149: three imports where one was, a move and not new code, with a
  comment as in the dice plan's precedent. Two stale references fixed on the
  way: `sight.py` named `modifiers.attack_plan`, and
  `combat_effects/modifiers.py` put `SaveAgainst` in `modifiers.py`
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

- DI-157 (loose Step 12): `run-apps/screenshot.py --summon` unpacked
  `feature_summons`' records as tuples since Step 4a. Fixed in Step 12.
