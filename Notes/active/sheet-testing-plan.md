# Plan: test the sheet's parts instead of hashing whole pages

## How to use this document

This is a living plan. Tick **Status** in the same change as the step it
records. Write better solutions into **Revisions**, move answered **Open
questions** to **Decisions**, and log bugs found along the way with the
`discovered-issues` skill. Between edits, run only the test files a step
lists, and run the full suite before ticking a step.

## Goal

The user (2026-12-19): "I think I want to remove the character sheet snapshot
testing. I think it's better to test the components themselves instead?"

Stop comparing every rendered HTML page with a stored hash
(`tests/snapshots/sheet_hashes.json`). Instead:

- check that every build renders;
- check that the order invariance holds by comparing two renders of the same
  build with each other, without a stored copy;
- test the sheet's parts (helpers and sections) with expected values taken
  from the rules and the build's own data.

## Why

| Problem with `sheet_hashes.json` | Evidence |
|---|---|
| A failure doesn't say what broke, only which page changed | `sheet_differences()` reports `changed pages ['features/level_03.html']`; the `snapshot-diffs` script is needed to see why |
| Regenerating it has become routine | regenerated in 64 of the last 667 commits (about 1 in 10) |
| It only detects change, so it can't tell a right sheet from a wrong one | the expected value is the last output, not the rules, against the test standard in the `coding-guidelines` skill |
| Every presentation change fails it, even when the change is meant | CSS, a label, the order of cards: each fails up to 154 builds |

Run time is **not** a reason: `test_build_snapshots.py` takes about 11 s and
`test_order_invariance.py` about 14 s.

## What stays

- **`tests/snapshots/build_stats.json`** and `test_build_stats_unchanged`.
  A failure names the stat (`ac: golden=16 actual=17`), the file changed in
  only 16 of the same 667 commits, and it catches features that interact in
  real builds, which unit tests miss. See Open question 1.
- **`tests/builds/test_all_builds.py`**: build, invariants and idempotent rebuild for
  every build.
- **The combat UI goldens** (`combatants.json`, `combat_ui_cards.json`,
  `combat_ui_more_info.json`, `picker_rows/`) are out of scope for this
  plan. They follow the same pattern; decide them separately, once this plan
  has shown how it goes.

## What the hashes catch today, and what replaces it

| Caught today | Replacement |
|---|---|
| A build that no longer renders (exception in a writer) | Step 1: render smoke test |
| A feature or spell missing from the sheet | Step 1: structural checks on the rendered pages |
| The sheet depending on apply or grant order | Step 2: compare a normal render with a reordered render, in the same run |
| A wrong number or text in a section | Steps 3 and 4: section and helper tests with expected values |
| An unintended visual change (CSS, layout) | Not replaced. Look at a sheet with the `run-apps` skill when a change touches `sheets/` |

## Steps

### Step 1. Render every build and check its structure

New `tests/sheets/test_sheet_render.py`, parametrized over `BUILD_PARAMS`:

- render with `CapturingSheetWriter` (it moves out of `_snapshot_helpers.py`,
  see Step 5), with no hashing;
- the expected pages exist: `character.html`, `full_character_sheet.html`,
  `items.html`, one `features/level_NN.html` per character level that has
  features;
- every feature the character has (`Character` feature list, after
  `validate()`) appears by its label (`feature_label`) on some features
  page;
- every spell the character knows or has prepared appears as a spell card;
- every page's nav links point at pages that exist.

Expected values come from the built `Character`, not from earlier output.
Parse with `html.parser` (standard library); don't add a dependency.

### Step 2. Order invariance without a stored copy

Rewrite `tests/sheets/test_order_invariance.py`'s `_assert_sheet_unchanged`: render
the build once in its normal order, render it again reordered, and compare the
two page dicts (bytes or hashes, in memory). Keep the `slow` marks and the
seeded shuffles. On a difference, report the first differing line of the first
differing page, not only the page name.

### Step 3. Test the helpers that are already pure

`sheets/character_sheet_writers.py` has static helpers that take values
and return text. Test each with values worked out from the rules:

- `_format_gold`
- `_hit_dice_html` (for example a Fighter 3 / Wizard 2: 3d10 + 2d6)
- `_format_class_level_history`
- `_skill_modifier_breakdown`
- `_collect_gear`, `_ownership_tags`
- `_description_or_dash`, `slugify_name`, `get_output_folder`

Tests that reach a private `_` name are fine here. If a helper deserves a
public name, renaming it is a separate, behaviour-free change (coding
guidelines: moves apart from design apart from fixes).

Two of these break the coding guidelines, so fix them first, each as its
own behaviour-free commit, and test the result (checked 2026-12-23):

- `_hit_dice_html` is written twice, in `sheets/character_sheet_writers.py`
  and `sheets/interactive_sheet_writer.py` (P13, one rule in one place).
  Make it one function both writers call, then test that one.
- `_collect_gear` returns a tuple its callers unpack by position (P4).
  Give the result a small frozen record with named fields.

### Step 4. Section tests on small fixture characters

Build two or three small characters (reuse `builds/test_characters/spell_slot_test_*`
where they fit, or `make_sources` from `conftest.py`) and check what each
section shows, against values worked out from the rules:

| Section | Checks, for example |
|---|---|
| Overview | AC, HP, initiative, speed, proficiency bonus, hit dice |
| Abilities and saves | score, modifier, proficient saves marked |
| Skills | modifier and its listed sources, expertise mark, advantage reason |
| Spellcasting | save DC, attack bonus, slots per level, pact slots |
| Weapons | attack bonus and damage per weapon |
| Items | gold, carrying capacity, attuned items |
| Feature cards | label, origin, action type and usage tag chips |

Test each section's values, not its HTML: after Open question 2's
refactor, a section is a small frozen record built from the `Character`
and a function that renders it, so a test checks the record's fields and
parses no HTML.

### Step 5. Remove the sheet hashes

Only once Steps 1-4 are in and pass:

- delete `test_build_sheets_unchanged` and the `HASHES_PATH` half of
  `test_no_stale_goldens` in `tests/sheets/test_build_snapshots.py`;
- delete `tests/snapshots/sheet_hashes.json`;
- in `tests/_snapshot_helpers.py`: remove `render_and_hash`,
  `sheet_differences`, `SHEET_MODES`, `HASHES_PATH` and the
  `SNAPSHOT_DUMP_DIR` dump; move `CapturingSheetWriter` to a helper module
  the new tests import (for example `tests/_sheet_render.py`);
- `tests/conftest.py`: check its `UPDATE_SNAPSHOTS` docstring still holds.

### Step 6. Update the docs, agents and skills

Every place that tells someone about sheet snapshots. Found with
`grep -rln "sheet_hashes\|test_build_snapshots\|UPDATE_SNAPSHOTS\|snapshot-diffs\|test_order_invariance"`
(excluding `.claude/worktrees/` and `.git/`):

- `CLAUDE.md`, `HOWTO.md`, `Notes/agent-workflow.md`
- skills: `snapshot-diffs` (SKILL.md and `snapshot_diff.py`: keep the stats
  part, drop the page part), `review-house-rules` (SKILL.md and
  `check_diff.py`: "snapshot changes explained"), `verify-agent-work`,
  `coding-guidelines`, `commit-plans` (SKILL.md and `commit_plan.py`),
  `multiclass-builds`, `run-apps`, `combat-effects`
- agents: `character-engine-dev`, `equipment-inventory`,
  `subclass-implementer`, `feature-combat-effects`,
  `spell-improved-descriptions`, `code-reviewer`, `test-bughunter`
- `tests/tooling/test_skill_scripts.py`, if it runs `snapshot_diff.py` on pages
- `engine/character/character.py`, if its comment points at the sheet hashes

Leave finished plans and revision logs under `Notes/` alone; they record
what was true then. The `agent-index` skill rebuilds itself through its hook.

## Order and verification

Steps 1-4 add tests while the hashes are still there, so nothing is lost
in between. Step 5 removes the hashes only once the new tests pass. Step 6
can go in with Step 5 or right after it.

Per step, run the step's own test files, then before ticking it:

```bash
./run_tests.sh -q -x
```

Before Step 5, check that the new tests would have caught real regressions:
break a writer on purpose (drop a feature card, swap two skill modifiers,
make the overview read a feature in apply order) and confirm a new test
fails. Record what was tried under **Revisions**.

## Status

- [x] Step 1. Render every build and check its structure
  (`tests/sheets/test_sheet_render.py`, 2026-12-19: 10 checks x 154 builds, all
  pass, about 13 s; no sheet bugs found)
- [ ] Step 2. Order invariance without a stored copy
- [ ] Step 3. Test the helpers that are already pure
- [ ] Step 4. Section tests on small fixture characters
- [ ] Step 5. Remove the sheet hashes
- [ ] Step 6. Update the docs, agents and skills

## Decisions

- Keep `build_stats.json` for now (2026-12-19, recommendation; see Open
  question 1).
- The combat UI goldens are out of scope.
- No new test dependency: parse HTML with the standard library.

## Open questions

1. **Drop `build_stats.json` too?** It is also a golden file, but a
   readable one. If it goes, `tests/character_creator/test_roundtrip.py` compares the
   generated build's stats with the original build's, computed in the same
   run, instead of with the golden file.

   **Suggestion: keep it, and decide again after Step 4.** Unlike the page
   hashes, a failure names the stat and both values
   (`ac: golden=16 actual=17`). It changed in only 16 of the last 667
   commits, so an update is still worth reading. It is also the only test that
   catches features interacting in a real build (a feat and a subclass both
   adding to AC), which unit tests on one feature can't see. Even so, change
   `tests/character_creator/test_roundtrip.py` to compare with the original build now: that
   test checks that the Creator reproduces a build, which doesn't need the
   golden file.

2. **Should the section writers return HTML instead of writing to a file?**
   Returning a string (or a small view-model rendered later) makes Step 4's
   tests simpler and the writer easier to read. That's a refactor of
   `CharacterSheetWriters.py` (1852 lines).

   **Decided (2026-12-23, see Revisions): a record per section, then the
   HTML from it.** Each section becomes two parts: a small frozen record of
   what it shows, built from the `Character` (`OverviewSection(armor_class,
   hit_points, ...)`), and a function that renders that record as HTML.
   That's the coding guidelines' P14 (describe apart from render) and P4
   (named records), and it's the usual way to make a view testable: Step
   4's tests check record fields against the rules and parse no HTML. Do it
   as its own plan, after Step 3 and before Step 4, one section per commit.
   No output changes, and Step 1's render tests and the page hashes (still
   there until Step 5) prove that. A section whose record would only
   repeat a value the `Character` already gives directly can return HTML
   from that value instead: the record is for sections that work something
   out.

3. **Who does the work?**

   **Suggestion:** `test-bughunter` (opus) for Steps 3 and 4: its rule of
   expected values from the rules fits, and Step 1 showed it works here.
   `character-engine-dev` for the writer refactor in question 2, since that's
   presentation code, not tests. The main session for Step 2, which is small
   and needs a careful diff, and for Steps 5-6. Run them one after another,
   since all of them touch `tests/` or `sheets/`. Do the test layout
   move ([test-layout-plan.md](../done/test-layout-plan.md)) before Step 2, so new
   test files land in `tests/sheets/` directly.

## Revisions

- **Step 1 (2026-12-19), as built.** Beyond the plan, it also checks that
  every page's nav names every other page, that extensions show (as their own
  card or nested as "<label>: <name>"), and that fighting styles and
  invocations have cards. Feature and spell cards are counted, so a lost
  duplicate fails too. Two rules are taken from the writer, each with a
  comment pointing at it: a feature with no description gets no card
  (`render_feature_description(...) is None`), and when the Items page is
  written (`has_items_page`). Features pages are numbered by class-relative
  level (Paladin 4 / Wizard 3 goes up to `level_04`), as `_feature_level`
  documents. One module-scoped fixture renders each build once for all ten
  checks (30 s down to 11 s).
- **Step 1, regression check.** The writer was patched in memory (no repo
  edits) on four builds, and at least one check failed for each break:
  a feature card skipped, spell cards skipped, a nav link misspelt, a page
  left out of the nav, the level 3 page not written, wrong origin labels,
  nested extension blocks gone, standalone extension cards gone, no
  fighting style cards, no invocation cards.
- **Step 1 doesn't cover what a card says.** It checks only that the card is
  there, with the right name and origin. The numbers and text are Steps 3
  and 4.

- **Design review (2026-12-23).** Open question 2 changed from "return
  HTML strings, view-models later" to a record per section. A string still
  has to be parsed to test it, which is the brittle part this plan is
  removing. Step 3 also gained two fixes to make first: `_hit_dice_html`
  is written in both writers (P13) and `_collect_gear` returns a tuple
  (P4).
