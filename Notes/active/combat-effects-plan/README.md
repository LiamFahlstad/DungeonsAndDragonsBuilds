# Plan: one way to say what Features and Spells do in a fight

This folder is the combat effects plan, split into one file per part. This
page is the entry point: start here, then open the file you need.

## How to use this plan

This is a living plan. Whoever works on combat effects updates it in the same
change:

- tick the step in [Status](status.md), and in the phase file's own steps
  table;
- when the code shows a better way than the plan, do the better thing and
  write down what changed and why in [Revisions](revisions-r184-on.md) (new
  ones go at the end of the newest revisions file);
- add new questions to [Open questions](open-questions.md) (with a
  suggestion), and move them to [Decisions](decisions.md) once answered;
- log bugs found along the way with the `discovered-issues` skill and list
  their ids in [Discovered issues](discovered-issues.md);
- when a step closes a gap in [Closing the gaps](phase-09-closing-the-gaps.md)
  (Phase 9), take it out of that step's tables (or the
  [Appendix](phase-09-appendix.md)'s lists) and refresh the counts; a gap
  found later goes in the table of the step that would close it.

References elsewhere in the repo say things like "Notes/active/combat-effects-plan/,
step 9.2", "Decision 22", "R168" or "Q63": the index below says which file
holds each kind.

**Keep the overhead low (the user, 2026-11-10).** Only the user works in this
codebase, so a step doesn't need the full multi-agent ceremony. Make the
change and move on; the full suite can run later.

- Don't run the whole suite after every step. Run only the few test files the
  step touches (e.g. `./run_tests.sh -q tests/combat/fight/test_extra_damage.py
  tests/combat/lasting_effects/test_active_effects.py`).
- Skip the character-creation tests: sheet snapshots
  (`test_build_snapshots`, `test_order_invariance`, `test_all_builds`), the
  builder, class, subclass, feat, species and spell-slot tests. A combat
  effects step doesn't change a character sheet; run them only if the step
  edits builder or sheet code.
- No parity runs against main, `verify-agent-work`, `code-reviewer` or
  `rules-checker` passes per step unless asked.

## Index

### Where things stand

| File | What's in it |
|---|---|
| [status.md](status.md) | Every phase and step with its state, and the log of content described so far |
| [decisions.md](decisions.md) | Decisions 1 onwards: what the user decided, and when |
| [open-questions.md](open-questions.md) | Q-numbered open questions, each with a suggestion |
| [discovered-issues.md](discovered-issues.md) | The DI ids found while working on this plan (the entries themselves live in [Notes/discovered-issues.md](../../discovered-issues.md)) |

### The design

| File | What's in it |
|---|---|
| [design.md](design.md) | Goal, design principles (numbered; "principle 7" etc.), and the design as built: the model, a spell's entry, the picker, the dialog |
| [spells-as-classes.md](spells-as-classes.md) | Phase S: every spell a Python class (S.1-S.5) |
| [testing.md](testing.md) | Testing strategy, and the checklist for adding a field to the model |

### The phases

| Phase | File | What it covers |
|---|---|---|
| 1-2 | [status.md](status.md) | Scaling amounts, strict dicts, spell variants, several conditions (done; their steps live only in Status and Revisions) |
| 3 | [phase-03-lasting-effects.md](phase-03-lasting-effects.md) | Lasting effects: `ActiveEffect`, modifiers, extra damage, turn triggers, concentration (steps 3.1-3.6) |
| 4-5 | [phase-04-05-content-and-beyond.md](phase-04-05-content-and-beyond.md) | Content and tooling (4.1-4.4); beyond the dialog (optional) |
| 6 | [phase-06-triggers.md](phase-06-triggers.md) | Triggers: when a row is used (a hit, damage taken, dropping to 0, ...), AUTO or ASK (6.1-6.10) |
| 7 | [phase-07-stat-changes.md](phase-07-stat-changes.md) | Stat changes while an effect is on: AC, defenses, Speed, size, Hit Point maximum (7.1-7.6) |
| 8 | [phase-08-rolled-at-the-table.md](phase-08-rolled-at-the-table.md) | Every roll can be made at the table instead (8.1-8.7) |
| 9 | [phase-09-closing-the-gaps.md](phase-09-closing-the-gaps.md) | The 2026-11-24 audit: rank and kind, coverage, steps 9.1-9.17 (including the 9.16 subclass sweep tracker) |
| 9 | [phase-09-appendix.md](phase-09-appendix.md) | Phase 9's long lists (A.1-A.6): spells, features, extensions, triggers and monster abilities still to cover |
| 10 | [phase-10-adjustments.md](phase-10-adjustments.md) | Adjustments: one feature changing another's effect, as data (Decision 26) |

### Revisions (better solutions found while building)

| File | Revisions |
|---|---|
| [revisions-r001-r065.md](revisions-r001-r065.md) | R1-R65: phases 1-5 and spells as classes |
| [revisions-r066-r124.md](revisions-r066-r124.md) | R66-R124: phases 6-8 |
| [revisions-r125-r183.md](revisions-r125-r183.md) | R125-R183: phases 6-10 |
| [revisions-r184-on.md](revisions-r184-on.md) | R184 onwards: phases 9-10; **new revisions go here** (start a new file once it passes about 800 lines) |

## Related plans

[combat-arena-plan.md](../../done/combat-arena-plan.md),
[combat-ui-refactor-plan.md](../combat-ui-refactor-plan.md),
[summon-framework-plan.md](../summon-framework-plan.md),
[combat-area-gaps-plan.md](../../backlog/combat-area-gaps-plan.md),
[explicit-attributes-plan.md](../explicit-attributes-plan.md),
[missing-combat-effects.md](../../backlog/missing-combat-effects.md), and the older
[spell-mechanics-plan.md](../../done/spell-mechanics-plan.md) this one superseded in
part.
