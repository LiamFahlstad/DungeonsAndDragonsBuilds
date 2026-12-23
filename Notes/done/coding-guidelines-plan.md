# Plan: complete the coding guidelines

A living plan for filling the gaps in the `coding-guidelines` skill
([.claude/skills/coding-guidelines/SKILL.md](../../.claude/skills/coding-guidelines/SKILL.md)),
the repo's one set of coding rules.

## Goal

The user (2026-12-09), on [combat-clean-code-plan.md](combat-clean-code-plan.md)'s
principles: "I want them to be the rules of this repo", as "a centralized
document that can be read by all agents". The skill now holds P1-P12 from
that plan. Asked whether anything is missing, a comparison with the repo's
other design plans found two contradictions and several rules that are
decided elsewhere but never reached the skill.

**Done means:** an agent that reads only the skill knows every
repo-wide coding rule that a plan, CLAUDE.md or a review checklist already
decided. No rule in the skill contradicts one of them.

## How to use this document

- **Status**: one row per step, ticked in the same change as the skill, with
  the date.
- **Revisions** (R1, R2, ...): when writing the text shows a better way, do
  the better thing and write down what changed and why.
- **Open questions** (Q1, Q2, ..., never reused), each with a *Suggestion*,
  which is what gets built if nobody says otherwise. Answered ones move to
  **Decisions**.
- **Keep P1-P12's numbers.** `combat-clean-code-plan.md`'s findings and the
  code-smells log name them. New principles get new numbers (P13 onward).
- **This plan changes documents only**, never code. Old code that breaks a
  new rule is not fixed here: it goes into the code-smells log when someone
  meets it, or into a cleanup plan.

## Sources

Where each missing rule is already decided:

| Source | What it decides |
|---|---|
| [engine-simplification-plan.md](engine-simplification-plan.md) §2a | Enum, not `Literal` plus a parallel tuple; no reflection; a loop with a condition is a loop; a function returns one thing; one way to do each thing; rulebook numbers named in `rules/numbers.py` |
| same, §2b, and `tests/codebase/test_layering.py` | layers L0-L5, imports point down; `model/` and `content/` describe, `sheets/` renders |
| same, §2e and §2f | order independence (`Effects` is write-only, values resolve on read, commutative merge rules); a number that is one feature's own rule stays in that feature |
| [explicit-attributes-plan.md](../active/explicit-attributes-plan.md), Principle | a rule the simulator acts on is a field; text is parsed at most once, when content is authored or generated; the fight never parses rules text |
| [dice-object-plan.md](dice-object-plan.md), Principle, and CLAUDE.md | every amount is a `Dice`; text becomes one where it enters |
| [combat-ui-refactor-plan.md](../active/combat-ui-refactor-plan.md) §1b, §2 | rules apart from widgets (the Qt-free `combat/fight/` core); rendering never changes the fight; stringly-typed state becomes enums |
| CLAUDE.md, code-smells skill | `duplication`: the same rule in several places that must change together |
| combat-clean-code-plan.md, findings E4-E6, E17 | "one rule, one place" (Effects Step 3); a reader that returns live state its caller mutates |
| `test-bughunter` agent prompt; auto-memory "Haiku test writing" | expected values come from the rules, never the code's output; strict `xfail` for a confirmed bug; no tautological tests |
| `review-house-rules` skill | `core/rules` constants; order-insensitive `apply()`; `format_changed.sh`, not `format.sh` |

## Status

| Step | What | State |
|---|---|---|
| 1 | Fix the two contradictions (P5's `Literal`, P12's repetition) | **Done** 2026-12-13 |
| 2 | New principles P13-P16 | **Done** 2026-12-13 (R1) |
| 3 | A **Tests** section | **Done** 2026-12-13 |
| 4 | A **Repo conventions** section | **Done** 2026-12-13 (R1) |
| 5 | Fold the small rules into P1, P4, P11, P12 | **Done** 2026-12-13 |
| 6 | Signals table rows for the new rules | **Done** 2026-12-13 |
| 7 | Point the rest of the setup at the new parts | **Done** 2026-12-13 (R1) |
| 8 | Verify and commit | **Done** 2026-12-13 |

## Step 1: Fix the two contradictions

- **P5 and enums.** P5's treatment says "`Literal`/enums for closed sets".
  The engine plan says a fixed set of choices is an `Enum`, "not a `Literal`
  plus a parallel tuple". New wording: "an `Enum` for a closed set the code
  chooses between (never a string compared in several places, nor a
  `Literal` plus a tuple of its values); `Literal` only where the text
  itself is the interface (a JSON key, an external API)." See Q3.
- **P12 and repetition.** P12 says "Repeating code is better than a trick
  that hides it." Read alone, that permits copying a rule, which CLAUDE.md
  logs as the `duplication` smell. New wording: "Repeating a few plain lines
  is better than a trick that hides them. Repeating a *rule* is not: see
  P13."

## Step 2: New principles

Each in the skill's format: the rule, *Smell*, *Treatment*, *Example* (from
the source plans, with real names).

### P13. One rule, one place

A rule of the game or of the code is written once, and everything that
needs it calls that one place. There is one way to do each thing: one way
to grant, to record a bonus, to read a value.
- *Smell:* the same check in two modules (losing Dodge, an ability
  modifier); two helpers that do the same job under different names; a
  second way to grant something beside the builder's.
- *Treatment:* one function or method, in the lowest layer that needs it;
  the copies call it.
- *Example:* `ability_modifier_of` moved down to
  `combat/lasting_effects/ability_scores.py` and `Fight/saves.py` uses it (CS-059);
  one `counted_once` collector instead of three.

### P14. Layers point down; describe apart from render

Every module belongs to a layer, and imports only point down
(`tests/codebase/test_layering.py`). Data and rules describe; presentation renders.
- *Smell:* content importing `Combat`; a Qt import in `combat/fight/`,
  `combat/lasting_effects/` or `combat/arena/`; HTML or widget code inside a
  feature; a view refresh that changes the fight; a `TYPE_CHECKING` block
  hiding an upward import.
- *Treatment:* move the code to its layer; the lower layer owns the
  interface (a Protocol such as `CharacterView`) and the higher one
  implements it; rules return results and the UI draws them.
- *Example:* `combat/lasting_effects/` and `combat/arena/` are Qt-free and imported
  by the UI, never the other way round. `_land_fallers` in `_refresh_views`
  is the counter-example.

### P15. Rules are fields, not parsed text

A rule the code acts on is a typed field. Text is parsed at most once,
where it enters: content as written, a log or JSON file, what the GM types,
a scraper or generator, where a person or a golden test reviews the result.
Past that point nobody parses it. Amounts are `Dice`.
- *Smell:* a regex or `in` test on rules text at runtime; splitting on `"d"`
  or `" + "`; a `when` string compared against known phrases.
- *Treatment:* a field on the content object, filled by the author or the
  generator; `Dice.parse` or a field converter at the boundary;
  `str(dice)` only for display.
- *Example:* `CombatDamage("2d6 + 3", ...)` turns its text into a `Dice` as
  it is built. Sight is a `SightGate` field
  (`combat_effects/modifiers.py`), not matched `when` text.

Overlaps P3 and P7. P3 is about one type per value, P7 about writing text;
P15 is about reading it. The skill says so in one line.

### P16. Readers don't change state; values don't change

A function that reads doesn't change what it read, and doesn't hand back
live state for its caller to change. Value objects are frozen.
- *Smell:* a getter that returns the stored list (or a throwaway `[]` when
  there is none) and a caller that mutates it; a value object with setters;
  a "query" that also records something.
- *Treatment:* frozen dataclasses or attrs classes for values; a reader
  returns a copy or a tuple; a writer is named for what it changes and works
  on the stored state itself.
- *Example:* `active_effects(char)` returns the live list or a throwaway
  `[]`, and `set_duration` mutates what it returns (Effects finding E17).

## Step 3: A Tests section

Short, with a pointer to the `test-bughunter` agent for the full method:
- Expected values come from the rules (the PHB table, the Rules Glossary,
  the spell's text), typed into the test, never from the code's own output
  or table.
- Every test calls the code under test. A test that recomputes the answer
  with the code's own formula proves nothing.
- A confirmed bug becomes `@pytest.mark.xfail(strict=True, reason="BUG:
  ...")` with the correct expected value, and goes into the discovered-issues
  log.
- New behaviour comes with a test. A refactor comes with an unchanged
  safety net (the **Changing existing code safely** section).
- Parametrize a rules table instead of writing one test per row.

## Step 4: A Repo conventions section

Rules that are about this codebase, not clean code in general. Each a
bullet with its source:
- **Rulebook numbers** get a name in `rules/numbers.py` (`ALL_LEVELS`,
  `ability_modifier()`). A number that is one feature's own rule stays in
  that feature. A presentation number (CSS, a column width) stays where it
  is used.
- **The character engine is order-independent.** `apply()` only records;
  anything that depends on another stat is a formula evaluated on read.
  `Effects` is write-only. Checked by `tests/engine/character/test_feature_apply_order.py`,
  `tests/sheets/test_order_invariance.py` and `tests/engine/ledger/test_part_merge_rules.py`.
- **Module names follow their folder**: CamelCase in `rules/`, `model/`,
  `content/`; snake_case in `combat/`. See Q4.
- **Tools:** every new or changed signature is annotated; `./typecheck.sh
  <folder>` shows no new errors; format your own files with
  `format_changed.sh`, never the whole repo with `format.sh`.
- The content rules already in CLAUDE.md (`origin=`, 2014/2024 subclasses,
  generated files, homebrew monster limits) stay there, linked as today.

## Step 5: Fold the small rules into existing principles

- **P4:** add "A function returns one thing. Two results get a small record
  with named fields."
- **P11:** widen to comments: "A comment says why, not what the next line
  does." Rename to "Docstrings and comments say what, when and why, not
  history."
- **P12:** add to *Smell* "`next(x for x in ... if ...)` or a nested
  comprehension where a loop would read plainly", and to *Treatment* "a loop
  with a condition is written as a loop".
- **P1:** add "no reflection in program logic" (no `getattr`/`hasattr` on
  our own types, no `vars()` walks, no MRO or module-path sniffing), which
  P5 already names as a smell; P1 says why.

## Step 6: Signals table

New rows:

| Signal | Principle |
|---|---|
| the same condition or formula in two modules | P13 |
| `import PyQt6` under `combat/fight`, `Effects`, `Arena`; HTML in `model/` or `content/` | P14 |
| `re.` or `in` on rules text outside a scraper, generator or parser; `.split("d")` | P15 |
| a function returning a stored list or dict that callers append to | P16 |
| `Literal[` beside a tuple of the same values; `== "SOME_STATE"` | P5 |
| `next(` with a generator and a condition | P12 |
| a magic number from the rulebook outside `rules/numbers.py` | Repo conventions |

## Step 7: Point the rest of the setup at the new parts

- **The skill's `description`**: P1-P16, and mention tests and repo
  conventions, so routing finds it for "how should I test this?".
- **CLAUDE.md**: "P1-P12" becomes "P1-P16".
- **`review-house-rules`**: its "Code design" item names P1-P16 and the
  Tests section. Its `rules-constant` check stays (the script enforces it);
  the rule's text points at the skill's Repo conventions.
- **`test-bughunter`**: one line saying its standard is the skill's Tests
  section, and the skill is the shared version of it. Its prompt keeps the
  detailed method.
- **`combat-clean-code-plan.md`**: a Revision saying P13-P16 exist and that
  its findings may now name them (E4-E6 are P13, E15 is P15, E17 is P16).
- Rebuild the agent index (`build_index.py`).

## Step 8: Verify and commit

- `python -m pytest -q tests/tooling/test_claude_config.py` (frontmatter, links,
  agent index).
- Read the skill top to bottom once: no principle contradicts another or a
  source plan; every example names code that exists (grep each name).
- Commit through `git-commit` (documents only), with this plan's Status.

## Decisions

1. **P1-P12 keep their numbers** (main session, 2026-12-09): the Combat
   plan's findings and the smells log use them.
2. **This plan edits documents only** (main session, 2026-12-09). Code that
   breaks a new rule is found and fixed by the cleanup plans.
3. **Q1-Q5 settled by their suggestions** (main session, 2026-12-13, as
   the plan's rule says when nobody answers): the seven agents that don't
   preload the skill keep their pointer through `subagent-protocol` (Q1);
   order independence is in the skill's Repo conventions (Q2); `Literal`
   only where the text is the interface (Q3); module names follow their
   folder, a new top-level folder snake_case (Q4); the skill stays one file
   (Q5: 197 lines, under the ~300 line mark).

## Open questions

- **Q1. Should the seven agents that don't preload the skill now preload
  it?** (git-commit, code-lookup, rules-checker, feature-card-tagger,
  spell-improved-descriptions, monster-balancer, combat-ui-tester.) They get
  a pointer through `subagent-protocol`. *Suggestion:* no; they don't write
  or judge code, and the skill grows with this plan. Revisit if one of them
  breaks a rule.
- **Q2. Engine-specific rules (order independence) in the skill, or only in
  `review-house-rules`?** *Suggestion:* in the skill's Repo conventions as
  two lines with the tests that check them, since `character-engine-dev`
  writes `apply()` and preloads the skill but not the review checklist.
- **Q3. Is `Literal` ever right?** *Suggestion:* only where the text itself
  is the interface (a JSON key, a value an external API takes). Six
  `Literal` uses exist in `combat/`, `model/` and `rules/`; checking them is
  for the cleanup plans, not this one.
- **Q4. Module naming.** New folders: CamelCase or snake_case? The UI plan
  renames `combat/` modules to snake_case; `model/` is CamelCase.
  *Suggestion:* follow the folder you're in; a new top-level folder follows
  PEP 8 (snake_case). Renaming old modules is the UI plan's step 12, not
  this plan.
- **Q5. Should the skill stay one file?** With P13-P16, Tests and Repo
  conventions it grows to about 250 lines, all injected into every
  preloading agent. *Suggestion:* one file while it is under ~300 lines;
  past that, move the Examples to a `examples.md` beside it, read on demand.

## Revisions

- 2026-12-13, R1: Steps 1-8 done in one change, with four changes from
  the text above, each because the code has moved on since 2026-12-09.
  P13's example: `Fight/saves.py` no longer calls `ability_modifier_of`;
  the AC rules and the UI do. P16's example: Effects Step 9 already made
  `set_duration` work on the stored list, so the example says what went
  wrong and what it does now. Repo conventions: the engine's write-only
  record is `LedgerWriter` (`engine/ledger/ledger_writer.py`), no longer
  named `Effects`. Step 7: `subagent-protocol` and the combat clean-code
  plan's Principles section also said "P1-P12", and now say P1-P16; the
  combat plan's Decisions and Revisions keep "P1-P12" as history.
- 2026-12-09: plan written from the gap review of the skill against the
  engine-simplification, explicit-attributes, dice-object, combat UI
  refactor and combat clean-code plans, CLAUDE.md, the code-smells skill,
  `review-house-rules` and `test-bughunter`.

## Discovered issues

(ids of `discovered-issues` entries found while working through this plan)
