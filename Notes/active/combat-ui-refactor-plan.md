# Plan: clean up and restructure the combat UI

Goal: the combat UI (`combat/ui/`, about 24,700 lines in 40 files)
grew one feature at a time, mostly through
[combat-effects-plan/](combat-effects-plan/README.md) and
[combat-arena-plan.md](../done/combat-arena-plan.md). Nobody has gone back over it
as a whole yet. This plan does that, without changing what the GM sees or
what a fight does:

1. **Rules away from widgets.** What a fight *does* (damage, conditions,
   turns, casting, undo, the log) lives in a Qt-free core that can be tested
   without a window. The window only shows the fight and turns clicks into
   calls.
2. **No function you can't read in one sitting.** The 1,580-line Use / Cast
   dialog and the 680-line `_build_window` become classes with named parts.
3. **Types where there are dicts and strings now.** A combatant has a
   declared shape, the phase is an enum, and pyright catches a mistyped key.
4. **One way to do each thing:** one way to refresh the views after an
   operation, ask the GM a question, style a widget and build a button.
5. **No file you have to scroll through to find a part of it.** A file over
   about 1,000 lines that holds several separate jobs is split into one
   module per job (step 9).
6. **A folder says what's in it, and a name means one thing.** `combat/`'s
   loose modules go into packages named for their job, two modules never
   share a name, and runtime code leaves `Tools/` (step 10). Once the rest
   is done, a module's name covers everything in it and one thing has one
   name everywhere (step 12).

Written 2026-11-21. Steps 0 to 2 built 2026-11-22. Step 9 (splitting large
files) and step 10 (folders and names) added 2026-11-23. Step 11 (loose
ends) and step 12 (the names left after everything else) added 2026-11-24.

**What never changes during this plan:** the behaviour, the widget
`objectName`s (the tests, the golden widget dumps and the `combat-ui-explore`
harness find widgets by them), the encounter and player log formats (unless
Q1 says otherwise), and every test passing at the end of each step.

## How to use this document

This is a living plan, like the two combat plans. Whoever works on a step
updates it **in the same change** as the code:

- **Status**: tick the step, with the date and the Revisions it made.
- **Revisions**: when the code shows a better way than the plan, do the
  better thing and write down what changed and why (R1, R2, ...).
- **Open questions**: Q1, Q2, ..., never reused, each with a *Suggestion*,
  which is what gets built if nobody says otherwise. Answered ones move to
  **Decisions** (numbered, never renumbered, each saying who decided and
  when).
- **Discovered issues**: bugs found while moving code go into
  `Notes/discovered-issues.md` through the `discovered-issues` skill's
  script, and their ids go here. **A refactor step does not fix them**: it
  moves the bug along unchanged, so a test diff never mixes "moved" with
  "fixed". Fix them in a step of their own.
- **The other two plans** describe where code lives ("The dialog
  (`conditions_mixin.py`)", "How it fits the code that's there"). A step
  that moves that code updates their file references in the same change.

**Keep the overhead low (the user, 2026-11-10).** Run the combat UI tests
and the few others a step touches, not the character-sheet tests. Steps 3,
5 and 7 are large enough to also warrant a `code-reviewer` pass and a
`combat-ui-explore` sweep before they're called done.

## Status

| Step | What | Size | State |
|---|---|---|---|
| 0 | Safety net: a structure test that ratchets the numbers below down, fix the one pyright error | S | **Done** 2026-11-22 (R1, R2): `tests/codebase/test_combat_ui_structure.py`; pyright clean on `combat/`; the UI tests take about 77 s (1,498 tests, xdist) |
| 1 | Hygiene: enums for phase and action types, styles into QSS, dead code out | S-M | **Done** 2026-11-22: 1.1, 1.2, 1.6 (R3, R5); 1.3 (R6, R7): inline styles 98 → 23; 1.4 moved to 5.4, 1.5 dropped (R4) |
| 2 | A typed combatant (`Combatant` TypedDict) | M | **Done** 2026-11-22, revised (R8): the schema and a key test; annotating signatures moved to step 5 |
| 3 | The Use / Cast dialog as a class, its form-to-effects logic Qt-free | L | 3a **done** 2026-11-22 (R9): `use_cast/form.py`, dialog 1,580 → 1,440 lines; 3b **done** 2026-11-22 (R10): `_UseCastDialog`, `run()` 616 lines + 44 methods; 3c's move **done** (R11): `use_cast/dialog.py`, `conditions_mixin.py` 3,500 → 1,674 lines; 3c's split **done**, revised (R12): `run()` is 14 lines calling 10 builder methods, the longest 126; 3d **done** (R13): `do_apply` 146 → 50 lines over Qt-free `read_amount`, `check_applicable` and `build_effect`; reviewed (R14): no behaviour change; **step 3 done** |
| 4 | The window built from panels, shortcuts as a table | M | **Done** 2026-11-23 (R15, R16): `_build_window` 680 → 13 lines over 12 builders (the longest 111); the shortcuts a table (`shortcuts.py`) checked against KEYBOARD_SHORTCUTS.md |
| 5 | The Qt-free fight core (`combat/fight/`), one mixin at a time | XL | 5.1 **done** 2026-11-23 (R17): seven Qt-free modules moved to `combat/fight/`; 5.5's guard test in place; 5.2 **done** (R18): `Fight` holds the fight's state; 5.3 started (R19, R20): damage's defenses and arithmetic in `combat/fight/damage.py`, health (death state, healing, Temporary Hit Points, Death Saving Throws) in `combat/fight/health.py`; the map's questions (distance, sight, cover, range, Critical Hits within 5 feet) are `Fight` methods (R21); an attack roll's check is `combat/fight/attacks.py` (R22); gaining and losing a condition is `combat/fight/conditions.py` (R23); the turn order is `Fight`'s (R24); casting's slots, recipients and timers are `combat/fight/spells.py` (R25); joining and leaving the turn order are `Fight`'s, summons' questions and carry-over `combat/fight/summons.py` (R26); Wild Shape's uses and badge `combat/fight/wild_shape.py` (R27); a short rest's regains and Hit Dice `combat/fight/rests.py` (R28); saving, loading and replaying the fight `combat/fight/log.py` (R29); 5.3's areas are each started; what's left of them (features, triggers, the cascades a condition sets off, `_log_event`) waits for 5.4's `Asker` and step 6; 5.4 started (R30): the `Asker` asks "out of resources, go ahead anyway?", and the checks are `combat/fight/resources.py`; the core logs through a `Logger` (Decision 4, R32), first spending an Action, a feature use or a slot; what the players know is `combat/fight/player_knowledge.py` (R33); conditions and their cascades are `combat/fight/cascade.py`, run on a `Step` whose `StepResult` the window draws (R34); the Use / Cast apply path's pieces (what an effect gives each target, what holds it, what using the pick spends) are `combat/fight/effects_given.py`, `badge_text.py` and additions to `resources.py` (R44); one hit's damage and what it sets off is `combat/fight/damage.py`'s `deal_damage`, a summon leaving the fight `summons.py`'s (R45); moves on the map (a walk, a teleport, a push or pull, a drag, grapples stretched past their range) are `combat/fight/moves.py`, with the turn-column buttons a move offers in `StepResult.prompts` (R46); the Use / Cast apply path itself is `combat/fight/apply.py`'s `apply_effect`, with its costs in `paying.py` and its saves in `effect_saves.py`, and what still asks the window goes through `ApplyHooks` (R49); one hit's damage with what it asks first, its Concentration save and its repeated saves is `damage.py`'s `deal_hit` (R50); what the creatures answer an attack roll, a hit or a failed save with is `combat/fight/trigger_answers.py`'s, the pop-up the `Asker`'s `answer_triggers` (R51); what an Apply's outcomes trigger is `outcome_triggers.py`'s and using a row `apply.py`'s `apply_row` (R52); a spell's summon is `summons.py`'s `summon_from_spell`, its pick the `Asker`'s `pick_summon`, and bringing summons in `bring_in` (R53), so the Use / Cast apply path is Qt-free; using a triggered row is one body, `row_user.py`'s `RowUser`, for the window, the tests and a simulator (R54); **5.4 continues with turn passing** ([combat-simulation-plan.md](combat-simulation-plan.md)'s step 2, R8's 7 slices): its duration ticks are `combat/fight/durations.py`'s (R55), its end-of-turn saves `repeat_saves.py`'s `end_of_turn_saves` (R56), a monster's turn start `turn_start.py`'s `start_monster_turn` (R57), its turn triggers `turn_triggers.py`'s `turn_triggers` (R58), its kept areas' reminders `area_reminders.py`'s `remind_lasting_areas` (R59), passing the turn itself `turn_passing.py`'s `next_turn` (R60), rolling Initiative and starting the fight `combat/fight/initiative.py`'s `start_fight`, its tie-break the `Asker`'s `order_ties` (R61): turn passing is Qt-free |
| 6 | One refresh path after every GM operation | M | Not started |
| 7 | Mixins into composed views and one module per dialog; `CombatWindowState` gone | L | Not started |
| 8 | Docs, agents and skills point at the new layout | S | Not started |
| 9 | Large files split into one module per job, with a file-size ratchet | M | Started 2026-11-24 (R39): 9.0 **done** (the file-size ratchet: 9 modules over 1,000 lines, 8 to split, `arena_view.py` kept whole). 9a (Qt-free files) can start now; its `Effects/` splits are the clean-code plan's Effects Steps 1-2 (`modifiers.py` and `triggers.py` **done** 2026-12-08), and `Fight/effect_options.py`'s is its Picker Step 1 (**done** 2026-12-13: `Fight/picker/`, twelve modules); 9b (UI files) after step 7 |
| 10 | Folders and names: `combat/`'s loose modules into packages, clashing names apart, runtime code out of `Tools/`, stray files gone, `CombatUIQt/` in subfolders | M | Started 2026-11-24 (R35): 10.0 **done** (three ratchets in `test_combat_ui_structure.py`); 10a **done** (stray files gone or moved, `monster_effect_text.py` in `Fight/`: loose files in `combat/` 18 → 16 besides the two kept, `combat.tools` runtime importers 9 → 0); 10c **done** (R35, R38: name clashes 6 → 2). 10b **done** 2026-12-10 as the clean-code plan's loose-modules Step 1 (`Logs/`, `Encounters/`, `Data/`, three modules into `Fight/`; `Summons.py` kept apart as `Fight/summoning.py` because a merge makes import cycles: that plan's R26; the three allowlists of 10.0 are empty). 10d (UI subfolders) moved into steps 7 and 9b (R47). **Done** 2026-12-23 |
| 11 | Loose ends: dead code and unused imports, code only tests call, one d20 roller, narrow `except`s, `print` to `logging`, `Tools/`' outputs | S | Started 2026-11-24 (R36): 11a **done** (R40: six dead functions and four unused imports gone, with their ratchet); 11c **done** (R41: one d20 roller); 11e **done** (R42: the window's `print`s go through `logging`); 11b **done** (R43: 10 of the 14 kept with a reason, 4 gone). 11d after 10b; 11f after Q15. Checked 2026-12-23 (R47): `combat/` has no `except Exception` left, so check that 11d's three sites were narrowed rather than moved, then tick it |
| 12 | The names left: `Fight/` modules named for one part of what they hold, `Effects/` and the third `Summons`, one name for the Use / Cast dialog, the campaigns' `combat_logs/`, test names by package, `Tools/` and the scrapers, module headers | M | Not started (added 2026-11-24, R37; checked 2026-12-23, R47: 12a, 12c, 12d, 12f and 12g still apply, 12b's package rename is done, 12e superseded). After steps 0 to 11 and step 8; 12.0 first; 12c after Q16, 12d after Q18 |

Steps 0-2 are cheap and safe and make the later ones easier, so do them
first. Steps 3 and 4 are independent of each other. Step 6 needs step 5's
results. Step 7 comes last of the restructuring steps. Steps 9's and 10's
parts fit in between (see each step), and step 8 runs after the last part
of both, so the docs are updated once. Step 12 runs after everything else,
step 8 included, once the layout is final, so nothing is renamed twice; it
updates the prose that names what it renames in the same commit.

## 1. Findings (2026-11-21)

Measured with an AST walk over `combat/ui/`. Step 0 turns these
numbers into a test.

### 1a. Size

| What | Now |
|---|---|
| Lines in `combat/ui/` | 24,740 in 40 files |
| Largest files | `conditions_mixin.py` 3,585; `arena_mixin.py` 2,114; `effect_options.py` 2,071; `dialogs_mixin.py` 1,393; `turn_panel_mixin.py` 1,190; `damage_mixin.py` 1,185 |
| Functions over 100 lines | 14 (over 50 lines: 64, of 1,225) |
| Longest functions | `_show_custom_condition_dialog` **1,580** lines with 53 nested functions; `_build_window` 680; `_apply_effect_to_targets` 236; `_show_statistics` 177; `_described_option` 161; `do_apply` (nested in the dialog) 137; `_show_player_link_dialog` 134; `_apply_replay_action` 133 |
| Mixins making up `CombatAppQt` | 19 |
| Method stubs in `state.py` (`CombatWindowState`) | 206 |
| Files over 1,000 lines in `combat/` (2026-11-23, after steps 3 and 5.1) | 10: `arena_mixin.py` 2,108; `Fight/effect_options.py` 2,072; `use_cast/dialog.py` 1,908; `conditions_mixin.py` 1,646; `dialogs_mixin.py` 1,380; `turn_panel_mixin.py` 1,191; `Effects/triggers.py` 1,143; `Effects/modifiers.py` 1,120; `arena_view.py` 1,005; `damage_mixin.py` 1,001. Another 6 are over 800 (`state.py` 967, `map_painter.py` 929, `Arena/arena.py` 833, `cards_mixin.py` 830, `window_mixin.py` 803), and `logging_mixin.py` (791) is just under |

### 1b. Design

1. **Rules and widgets are mixed in the same methods.** For example,
   `DamageMixin._deal_typed_damage` works out criticals, asks `_before_hit`,
   deals damage and fires `_after_attack` triggers, and in between it
   clears `self.damage_input`, rebuilds cards and sets the status line.
   `damage_mixin.py` imports no Qt but is still part of the window. So
   every rules test needs a full `CombatAppQt` with its window built (61
   test files call `make_ui`), and a second front end (the player link, the
   map on the Player Screen, arena Later item 11) can't reuse the rules.
2. **Rules inside rendering.** `_refresh_views` starts by landing fliers
   who can't stay aloft (`_land_fallers`), so a view refresh changes the
   fight. `UndoPoint.restore` writes to `damage_input` and
   `attack_roll_input`.
3. **The mixin web.** 19 mixins call each other freely. `state.py` declares
   206 stubs so pyright can check those calls. That works, but every new
   method has to be added in two places, and nothing marks which mixin owns
   which state. The one pyright error right now is a missing stub
   (`_give_effect_conditions`, `damage_mixin.py:582`, from work in
   progress).
4. **Refreshing is manual.** There are 35 `_rebuild_card` calls, 27
   `_refresh_views` calls and 39 `_refresh_*` / `_update_*` / `_rebuild_*`
   functions. Every operation has to remember what to redraw, and tests
   call `_refresh_views` by hand 112 times. `@undoable` already wraps every
   GM operation (52 of them), which makes it the natural single place to
   save, redraw and publish afterwards.
5. **A combatant is an untyped dict**, with about 45 keys read directly
   (`name` 191 times, `stats` 63, `hp` 43, ...) and 236 `.get("...")`
   reads. A `"_"` prefix means the key is fixed for the fight and isn't
   undone. Some registries are keyed by `id(char)`, and many checks rely on
   identity (`any(t is c for c in ...)`). Undo's in-place refill is what
   keeps that identity working.
6. **Stringly-typed state.** `phase` is set to or compared with
   `"COMBAT"`, `"PARTY"` and `"INITIATIVE"` in 54 places. Action types are string literals
   next to `ACTION_ECONOMY_TYPES`.
7. **Styling is spread out.** There are about 100 `setStyleSheet(...)`
   calls outside `styles.py` (`cards_mixin.py` 25, `dialogs_mixin.py` 22,
   `turns_mixin.py` 11, ...).
8. **Old-log compatibility shims** sit in the replay code ("Older logs
   stored the condition name as a plain string", `upgrade_old_keys`). Each
   one is small, but they add up and nothing records which log version
   needs them.

### 1c. What's already good (keep it)

- `combat/lasting_effects/` and `combat/arena/` (6,400 lines) are Qt-free and
  imported by the UI, never the other way round. They're the model for
  step 5.
- 14 UI modules import no Qt at all (`amounts`, `attack_rolls`,
  `effect_options`, `saves`, `monster_actions`, `stats`, `public_log`,
  `undo`, `player_server`, ...). Some of them are really core code that
  sits in the wrong folder.
- The UI is well tested: about 20,000 lines of `test_combat_ui_*` tests,
  golden widget dumps (`tests/snapshots/combat_ui_*.json`), the picker-row
  goldens, and the `combat-ui-explore` harness. That safety net is what
  makes this plan affordable.
- Undo as a captured snapshot plus the log lines it wrote is simple and
  correct. Keep the design and only move it.
- pyright is clean apart from the one missing stub.

### 1d. The constraint: tests reach into the app

Tests use 215 different private members of the app, 2,833 times in all
(`_advance_turn` 175, `_show_custom_condition_dialog` 165,
`_select_character` 161, `_apply_custom_effect` 137, ...), and
`monkeypatch` 1,129 times. Rewriting those tests is out of scope. The
plan is built so they keep passing (Decision 2).

## 2. Target design

A sketch: the plan updates itself as the steps teach us.

```
combat/
  Definitions.py, CHEATSHEET.md   the only loose files left (step 10)
  Effects/, Arena/            unchanged: Qt-free rules pieces
  Encounters/                 setting a fight up: campaigns, encounter configs, difficulty (step 10)
  Logs/                       the encounter and player log files on disk (step 10)
  Data/                       monsters_raw.json, the Rules dialog's reference (step 10)
  Campaigns/, Monsters/, Tools/   content, generated stat blocks, hand-run scripts
  Fight/                      NEW, Qt-free: one fight's state and what the GM can do to it
    combatant.py              Combatant TypedDict, key docs (step 2)
    new_combatant.py          a Combatant from a character or stat block (step 10)
    fight.py                  Fight: combatants, initiative order, turn, round,
                              phase (enum), arena settings, pending prompts
    undo.py                   UndoPoint / gm_operation (moved from CombatUIQt)
    log.py                    encounter log write / read / replay (from logging_mixin)
    damage.py conditions.py turns.py casting.py summons.py
    wild_shape.py rests.py    the operations (from the *_mixin files)
    picker/                   effect_options, saves, amounts, attack_rolls,
                              monster_actions (moved, Qt-free already)
    asker.py                  the Asker protocol: how the core asks the GM something
  CombatUIQt/                 Qt only
    app.py                    CombatAppQt: owns a Fight and the views; GM
                              operations stay as thin methods (Decision 2)
    window/                   control_panel.py, turn_column.py, menus.py, shortcuts.py
    use_cast/                 dialog.py + one widget per section, form.py
    cards/  turn_column/  arena/ (arena_view, map_painter)  player/ (view, server, page)
    dialogs/                  one module per dialog (statistics, player link, add combatant, rules, ...)
    widgets/                  widgets several dialogs share (tree filter, effect dialog widgets)
    styles.py                 all the QSS
```

Step 10 has the file-by-file version of the parts it adds.

**The core's API.** An operation takes the fight and plain arguments, and
returns what happened:

```python
@dataclass
class StepResult:
    changed: list[Combatant]          # whose cards to redraw
    status: str = ""                  # the status line
    prompts: list[Firing | AreaPrompt] = field(default_factory=list)  # turn-column buttons
```

When the core needs an answer in the middle of an operation (an ASK
trigger, "out of resources, use it anyway?", a tie-break), it asks through
an `Asker` it was given. The window implements that with dialogs, and core
tests use a scripted one instead of monkeypatching `QMessageBox`.

**One seam after every operation.** `@undoable` becomes `@gm_operation`.
After the outermost operation it records the undo point (as today), saves
the fight state, redraws whatever the results changed and publishes to the
Player Screen and player link. Operations stop calling `_rebuild_card` and
`_refresh_views` themselves.

**Layering.** `tests/codebase/test_layering.py` gets a `"combat.ui"` layer
above `"combat"`. Nothing in `combat.fight`, `combat.lasting_effects` or
`combat.arena` may import PyQt6 or `combat.ui`.

## 3. Steps

Each step is one or more commits, each behaviour-preserving and green. A
step that moves code moves it unchanged first, in its own commit, and
improves it in a later commit, so each diff is either a move or an edit,
never both.

### Step 0: safety net *(tests only)*

- `tests/codebase/test_combat_ui_structure.py`, in the same ratchet style as
  `test_layering.py`: an allowlist of today's functions over 150 lines in
  `combat/` with their current length, which may only shrink (a listed
  function that's already short enough fails too, so the list can't go
  stale); the number of `CombatWindowState` stubs, which may only fall;
  `setStyleSheet` calls outside `styles.py`, which may only fall.
- Fix the missing `_give_effect_conditions` stub once the work in progress
  in `damage_mixin.py` is committed. It isn't ours to fix while someone
  else is editing that file.
- Time the combat UI tests once (`./run_tests.sh -q tests/test_combat_ui_*`)
  and write the number here, so later steps can tell if they slowed them
  down.

**Done when:** the structure test passes on HEAD and fails when a long
function grows.

### Step 1: hygiene *(mechanical, small commits)*

1. `Phase` as a `str` enum (`PARTY`, `INITIATIVE`, `COMBAT`) in
   `combat/definitions.py`. Its values stay the same strings, so the logs
   don't change.
2. The action economy types as an enum next to it, used for
   `ACTION_ECONOMY_TYPES` and the literals.
3. Inline `setStyleSheet` calls become `objectName`s or dynamic properties
   styled in `styles.py`. The golden widget dumps must stay byte-identical,
   apart from the style text they record, if they record it.
4. *(Moved to step 5.4, R4.)* One helper for the GM's questions.
5. *(Dropped, R4.)* A button factory.
6. **Done** (R5). Dead code: stubs in `state.py` that no mixin implements,
   methods nothing calls.

**Done when:** the UI tests and widget dumps pass, and the Step 0 counters
are lower.

### Step 2: a typed combatant *(types only, no runtime change)* — done, revised (R8)

- **Built:** `combat/fight/combatant.py`. `Combatant` is a TypedDict with
  all 110 keys, each typed and commented, including the `"_"` keys and
  what the prefix means for undo and saving. The 13 keys both builders
  always set are `Required`. The 110 are the union of a static scan and a
  runtime probe of every combatant the 1,589 UI tests build.
- **Built:** `tests/combat/fight/test_combatant_keys.py` checks four things against it:
  both builders' output (all 154 builds and all 513 catalog monsters, with
  the required keys present), `PLAYER_FIGHT_KEYS`, the key constants, and
  every literal key the combat code uses on a combatant (852 sites, found
  by the names it's given). A mistyped key (`char["hp_max"]`) fails the
  test (checked by planting one).
- **Moved to step 5:** replacing `dict` with `Combatant` in signatures.
  Each module switches as it moves into `combat/fight/`.

Whether it becomes an attrs class later is Q2.

### Step 3: the Use / Cast dialog *(the biggest single win)*

`_show_custom_condition_dialog` (`conditions_mixin.py:1870`, 1,580 lines,
53 nested functions sharing state through closures) is where the effects
plan and the arena plan both keep adding things. In sub-steps:

- **3a. Pull out what's already Qt-free.** `rolls_in`, `typed_totals`,
  `typed_attacks`, `typed_extras`, `typed_maximum`, `nth`, `repeated` and
  the module-level helpers (`_picked_effect`, `hit_rider`,
  `_option_duration`, ...) move into `use_cast/form.py` unchanged, with
  their inputs as arguments instead of closed-over widgets.
- **3b. Closure to class.** `UseCastDialog(QDialog)` in `use_cast/dialog.py`:
  closed-over variables become attributes, nested functions become
  methods. A mechanical move, with each `nonlocal` and closed-over name
  checked. `_show_custom_condition_dialog(pick, cost, kept_area)` stays as
  the entry point and builds and runs it (165 test uses).
- **3c. A class per section:** the targets row, the pick list and search,
  the roll section (save / attack), the amount section (damage / healing,
  Times, typed rolls), push, duration and condition, the preview. Each owns
  its widgets and tells the dialog when it changed. The dialog holds a
  `UseCastForm` dataclass (the pick, targets, typed values) that the
  sections read and write.
- **3d. Apply as a function.** `do_apply`'s logic becomes
  `build_effects(form, fight) -> list[CustomEffect]` in `form.py`, tested
  without Qt. The dialog's Apply only collects the form, calls it and
  hands the result to `_apply_custom_effects`.
- Then `_apply_effect_to_targets` (236 lines) is split into its phases
  (cost, rolls, damage, conditions, triggers, summary).

**Done when:** no function in `use_cast/` is over 80 lines, every
`objectName` is unchanged, `tests/combat/ui/test_custom_effect.py`,
`tests/combat/ui/test_effect_steps.py`, `test_picker_rows.py` and the rest of the
UI tests pass, and a `combat-ui-explore` sweep reports nothing new. Update
the effects plan's "The dialog" section.

### Step 4: the window from panels

`_build_window` (680 lines) becomes `window/control_panel.py`,
`window/turn_column.py`, `window/menus.py` and `window/shortcuts.py`, each
a function or a small `QWidget` subclass that returns its widgets.
Shortcuts become a table (key, action, when it's active), and a test checks
the table against `combat/ui/KEYBOARD_SHORTCUTS.md` so the doc
can't drift.
`_show_statistics` (177 lines) and `_show_player_link_dialog` (134) get
the same treatment in step 7.

**Done when:** the widget dumps are byte-identical. Update the arena plan's
"How it fits the code that's there".

### Step 5: the Qt-free fight core *(the design change)*

Strangler-style, one area per commit, the tests green after each:

1. **Move what's already Qt-free.** `undo.py`, `amounts.py`,
   `attack_rolls.py`, `effect_options.py`, `saves.py`, `monster_actions.py`,
   `stats.py` and `public_log.py` go into `combat/fight/` (the picker files
   into `combat/fight/picker/`). Leave re-export shims in their old places
   for one step if that's easier, then delete them.
2. **`Fight` holds the state** that `CombatAppQt.__init__` holds today
   (combatants, order, turn, round, phase, arena settings, history,
   pending prompts). The app keeps properties with the old names that
   forward to `self.fight`, so tests and mixins keep working.
3. **The operations, one mixin at a time**, in this order: damage
   (already Qt-import-free), conditions (`_add_condition_to`,
   `_remove_condition_from`, badges, durations), turns (`_advance_turn`,
   `_start_combat`, end-of-turn saves), casting and features
   (`_apply_cast_spell`, `_apply_feature`, `_apply_effect_to_targets` after
   step 3), summons, wild shape, rests, and last the log
   (`_write_log`, `_load_log_from_path`, `_replay_player_log`). Each mixin
   method becomes `result = damage.deal(self.fight, ...)` plus showing the
   result. The rules code moves and the widget lines stay behind.
4. **The Asker** replaces direct `QMessageBox` and trigger pop-up calls
   from rules code.
5. **Layering test** (section 2) added as soon as `combat/fight/` exists,
   with no allowlist.
6. **`Combatant` in signatures** (from step 2, R8). As a module moves into
   `combat/fight/`, its combatant parameters, returns and attributes say
   `Combatant` instead of `dict`, and so do the callers it touches. A
   TypedDict isn't assignable to or from a plain `dict`, so the change
   has to follow the call chain. That's why it rides along with the move,
   where every call site is touched anyway.
   - **Optional keys:** read `char["x"]` on an optional key only where the
     key is sure to be there (`"x" in char`, or the code that set it),
     else use `char.get("x")`.
   - **Key constants:** `Final`, so pyright reads them as their literal key.

New rules tests are written against `combat/fight/` without a
`QApplication`. Old tests move only when they're touched anyway (Q4).

**Done when:** no PyQt6 import under `combat/fight/`, the mixins hold only
widget code, and all UI tests pass unchanged. This is the step that lets
arena Later item 11 (the map on the Player Screen and player link) and
[player-web-view-plan.md](player-web-view-plan.md) read the fight without
the Qt window.

### Step 6: one refresh path

- `@undoable` becomes `@gm_operation`: after the outermost operation it
  saves the fight state, redraws the cards in the results' `changed` (or
  all of them, if that's simpler and fast enough), refreshes the turn
  column and the arena, and publishes to the player view and server.
- `_land_fallers` moves out of `_refresh_views` into the operations that
  can make a flier fall (moving, a condition, a speed change).
- `UndoPoint.restore` stops writing widgets. The window puts the Damage
  and Attack roll fields back from the restored state in its own redraw.
- Remove the manual `_rebuild_card` / `_refresh_views` calls the seam now
  covers. Tests that call `_refresh_views` by hand still work, since it's
  still there and is now just redundant.

**Done when:** an operation's code contains no redraw calls, and the
`_rebuild_card` count is near zero outside the seam.

### Step 7: composed views, one module per dialog

- With the rules gone (step 5), the remaining mixins are view code. Cards,
  the turn panel, the initiative widget, the arena and the map painter
  become classes the window owns (`self.cards = CardsView(...)`). Each one
  reads the `Fight` and calls back into the app's GM operations.
- `dialogs_mixin.py` (1,393 lines) and `encounters_mixin.py` split into
  `dialogs/<name>.py`, one per dialog.
- `CombatWindowState`'s stubs drop to zero and the class is deleted. The
  app's private method names that tests use become one-line delegates in
  the test driver in `tests/_combat_ui.py` (Decision 2, R48), not in
  `app.py`.

**Done when:** `state.py` is gone, and `CombatAppQt` is under about 500
lines, mostly delegates and wiring.

### Step 8: docs, agents and skills

Update `campaigns/CHEATSHEET.md`, `HOWTO.md`, the `combat-simulator` and
`combat-ui-tester` agent prompts, the `combat-ui-explore` and `map-painter`
skills (their code indexes point at file:line), the agent index, and both
combat plans' file references. Then record the final numbers in Findings.
Runs after the last parts of steps 9 and 10, so the new module names and
folders are final. (Code that imports a moved module, a skill's script
included, is fixed in the move's own commit; step 8 is the prose.)

### Step 9: one module per job *(moves only)*

Steps 3 to 7 shorten functions and pull rules out of the window, but they
leave some files long: a mixin with five jobs, or a Qt-free module that
grew a section per kind of pick. A long file isn't wrong in itself. One
that mixes jobs is, because finding the part you want means scrolling, and
two people editing different jobs in it collide. This step splits those
files along the seams they already have.

**When a file gets split.** It's over the limit (Q6: 1,000 lines) *and*
it holds more than one job, meaning groups of functions that call each
other and barely touch the rest. One cohesive class that's long because
its job is long (`ArenaView`'s drawing, `UseCastDialog`, see R12) stays
whole and goes on the allowlist with its reason. Splitting a class across
files would need more mixins, which step 7 is removing.

**How a split is done** (each split is one commit, a pure move):

- **The old module keeps the entry points** most importers use, and
  imports the pieces from the new modules, so the new modules form a
  layer under it and there's no import cycle. Importers of a moved name
  are pointed at its new home in the same commit. No re-export shims (as
  in R17), since a shim hides which module owns a name.
- **Names don't change.** A private helper that now crosses a module
  keeps its `_` in the move commit. The next commit makes it public under
  a name for what it gives (coding guidelines P10: a private name another
  module imports is a smell), so the split doesn't leave it behind
  (R47).
- **`git mv` the old file to the biggest piece** when the old name stops
  fitting, so `git log --follow` keeps the history of most of the code.
- **What follows file paths has to move with the code:**
  - `monkeypatch.setattr(module, "name", ...)` patches the name where it's
    *looked up*. A test that patched a helper in the old module and now
    patches nothing still passes and silently tests less. So grep the
    tests for every moved name and point each patch at the module that
    calls it.
  - `test_roll_sites`, `test_text_readers` (every `re.compile` by file),
    the structure test's `LONG_FUNCTIONS` (keyed by path), and the
    `map-painter` and `combat-effects` skills' scripts and indexes.
  - The other two plans' file references.
- **Checks:** the moved code is byte-identical apart from imports (compare
  each moved function's AST with the old one, as R14 did), pyright is
  clean, and the full suite passes.

**9.0. The ratchet first.** `tests/codebase/test_combat_ui_structure.py` gets a
file-size rule in the same style as the long-function one: no file under
`combat/` (skipping `Monsters/` and `Tools/`, as R1 does) over the limit,
except an allowlist of today's long files with their length as a cap. A
listed file that drops under the limit must come off the list. Each entry
says either "split in 9a/9b" or why it stays whole.

**9a. The Qt-free files** (any time, but not while a step 5 slice is
moving code into or out of the same file; do the slice first, then split
what's left):

| File | Split into (a sketch; the code's own seams decide) |
|---|---|
| `Fight/effect_options.py` 2,072 | The target design's `Fight/picker/` package: `effect_text.py` (reading an effect from its text, upcasting, cantrip levels), `spell_options.py` (slots, casting cost, spell rows), `monster_options.py` (monster actions and spells), `weapon_options.py` (weapons, Shove, Masteries), `feature_options.py` (feature rows and uses), `described.py` (`_described_option` and the effect amounts), `trigger_rows.py` (trigger and badge rows, regained uses). `effect_options.py` keeps `effect_options`, the standard actions, the area and range rows. `amounts`, `attack_rolls`, `saves` and `monster_actions` join the package then, as section 2 sketched |
| `Effects/modifiers.py` 1,120 | `modifiers.py` keeps held conditions and `modifiers_on`; `roll_plans.py` (save and attack plans, distance and sight), `hits.py` (hit notes, extras and `hit_plan`), `armor_class.py`, `stats_in_use.py` (Hit Point maximum, Speed, size) and `defenses.py` (Resistance, Immunity, Vulnerability) |
| `Effects/triggers.py` 1,143 | `triggers.py` keeps the firing functions; `outcomes.py` (the nine `*Outcome` records), `trigger_rows.py` (`TriggerRow`, `TriggerMode`, `TriggerChoice`, `Firing`), `hit_firings.py` (`HitFiring`, `PendingAttack`, `still_hits`, `reduced_damage`) |
| `Arena/arena.py` 833 | Under the limit: leave it |

`combat/lasting_effects/` belongs to the effects plan as much as this one, so its
splits wait until no effects-plan step has those files open, and that plan's
file references are updated in the same commit.
**Taken over (2026-12-08):** the two `Effects/` splits are Steps 1 and 2 of
[combat-clean-code-plan.md](../done/combat-clean-code-plan.md)'s Effects area, so
only one plan has those files open. `trigger_rows.py` would clash with
`Fight/trigger_rows.py`, so the records go to `Effects/firings.py` there.

**9b. The UI files** (after step 7). Steps 5 and 7 take most of the
mixins apart: their rules move to `combat/fight/` and their views become
classes. So don't split a mixin before then, or its code moves twice. What
can move earlier is the module-level code that sits *beside* a mixin and
never touches it:

- `dialogs_mixin.py`: the More Info panel's 700 lines of builders
  (`_InfoPanel`, `_add_*`, the chance tables) become `dialogs/more_info.py`
  now. They're the first module of step 7's `dialogs/` folder.
- `arena_mixin.py`: the move and area text helpers at its end (`move_line`,
  `forced_move_line`, `area_reading`, `hazards_under`, ...) become
  `arena/texts.py`.
- `use_cast/dialog.py`: its 240 lines of text and tooltip helpers
  (`_attack_text`, `_attack_tooltip`, `_save_text`, `_damage_preview`, ...)
  become `use_cast/texts.py`. The dialog class itself stays whole (R12).
  **Done** 2026-12-22 (DI-169): twelve helpers moved and renamed without the
  underscore, since `conditions_mixin.py` imports them too; the ratchet is now 1852.

After step 7, measure again and split whatever is still over the limit
with more than one job. The likely ones, from today's outlines:
`arena_mixin.py`'s view code (the speed bar, the area bar and targeting,
the area panel, and moving combatants are four separate jobs),
`conditions_mixin.py` (applying an effect vs. conditions, badges and
visibility), and `turn_panel_mixin.py`. `state.py` (967) is deleted by
step 7 and needs nothing.

**Done when:** the structure test's file allowlist holds only files kept
whole on purpose, each with its reason, and the full suite passes.

### Step 10: folders and names *(moves and renames only)*

Step 9 splits files that are too long. This step puts each file where a
reader would look for it and gives it a name that means one thing. What's
there today (2026-11-23):

- **15 modules loose in `combat/`**, beside 7 packages. Apart from
  `Definitions.py` they do four jobs:
  - setting up a campaign's encounters: `Campaign.py`, `Scenario.py`,
    `Scenarios.py`, `EncounterConfig.py`, `EncounterDifficulty.py`,
    `PartyAllies.py`;
  - the log files on disk: `EncounterLogs.py`, `PlayerLog.py`, `LogFiles.py`;
  - making and changing a combatant: `PlayerCombatant.py`, `Summons.py`,
    `WildShape.py`;
  - odds and ends: `Rules.py` (the Rules dialog's reference text, with
    `rules.json`) and `Combatants.py` (ten old hand-made stat blocks: 40
    test files and two campaigns' encounters use them).
- **Names that mean two things.**
  - `combat/Summons.py` and `combat/fight/summons.py`, and
    `combat/WildShape.py` and `combat/fight/wild_shape.py`, are two modules
    each on the same subject.
  - `asker.py` and `resources.py` are in both `Fight/` and `CombatUIQt/`.
    That clash already broke `test_roll_sites`' keys once (R31).
  - `Scenario.py` and `Scenarios.py` differ by one letter (the second is
    the registry of campaigns).
  - `combat/Rules.py` sounds like `rules/numbers.py` (the rules constants
    CLAUDE.md means), and `combat/Combatants.py` has the name of
    `engine/creatures/combatants.py`.
  - `CombatUIQt/rest.py` and `CombatUIQt/rests_mixin.py` sit beside
    `Fight/rests.py`.
- **Runtime code in `Tools/`.** `Tools/monster_effect_text.py` reads a
  stat block's text into the CombatEffects the picker offers.
  `Fight/monster_actions.py` imports it at run time, and so do 8 test
  files. `Tools/` is for scripts run by hand.
- **Two cases in one folder.** `Arena/`, `Effects/` and `Fight/` name their
  modules in snake_case. The top level is PascalCase, and each campaign
  folder has both (`Campaign.py` and `Players.py` beside `encounters.py`).
- **Files nothing reads.**
  - `combat/player_logs/main_party.json`: one session from 2026-10-22, from
    before each campaign had its own `player_logs/`. It's tracked only
    because `.gitignore` covers just the campaigns' folders.
  - `combat/rules.txt`: the raw text `rules.json` was written from.
  - `combat/FEATURE_GAPS.md`: an audit from 2026-08-22 that nothing links
    to.
  - `Tools/migrate_monster_*.py`: three one-time migrations, all run.
- **`CombatUIQt/` is flat:** 37 files. Section 2 sketched subfolders, and
  nothing uses them yet (step 4's `shortcuts.py` went in flat).

**The conventions** (Q8):

- Folders are PascalCase, like the rest of the repo. Modules inside a
  package are snake_case, like `Arena/`, `Effects/` and `Fight/`. A module
  is renamed for its case only when it moves anyway.
- No two modules under `combat/` share a name, ignoring case and `_`
  (`Summons.py` and `summons.py` clash), apart from `__init__.py` and the
  file every campaign folder has by design (`encounters.py`).
- `combat/` itself holds packages, `Definitions.py` (the combat enums: 53
  importers, the counterpart of `core/definitions.py`) and `CHEATSHEET.md`.
- Nothing outside `Tools/` imports `combat.tools`.
- **Class and function names don't change**, as in step 9 (`CombatScenario`
  stays `CombatScenario` in `scenario.py`). Only modules and folders do.

**The layout** (a sketch: check each module's importers before moving it):

| Now | Goes to | Why |
|---|---|---|
| `Campaign.py`, `Scenario.py`, `Scenarios.py`, `EncounterConfig.py`, `EncounterDifficulty.py`, `PartyAllies.py` | `combat/encounters/`: `campaign.py`, `scenario.py`, `campaigns.py` (the registry, was `Scenarios.py`), `config.py`, `difficulty.py`, `party_allies.py` | Setting up what a fight is. `Campaigns/` stays content only: the campaign folders and `ENCOUNTERS.md` |
| `Combatants.py` | `combat/encounters/basic_stat_blocks.py` | Not into `Monsters/`: importing anything there runs its generated `__init__.py`, which loads every monster, and 40 test files import these |
| `EncounterLogs.py`, `PlayerLog.py`, `LogFiles.py` | `combat/logs/`: `encounter_log.py`, `player_log.py`, `files.py` | The log files on disk. `Fight/log.py` (replaying a fight) and `Fight/public_log.py` (what players see) stay with the fight |
| `PlayerCombatant.py` | `Fight/new_combatant.py` | It makes a `Combatant`, beside `combatant.py`, which declares one |
| `Summons.py`, `WildShape.py` | merged into `Fight/summons.py` (about 680 lines) and `Fight/wild_shape.py` (about 320) | One module per subject (Q10) |
| `Rules.py`, `rules.json` | `rules/reference.py` and `reference.json` | No clash with `rules/numbers.py`; the loader stays next to the one file it reads |
| `monsters_raw.json` | `content/monsters/monsters_raw.json` | Data beside data. `scrape_monsters.py` writes it and `generate_monsters.py` reads it |
| `Tools/monster_effect_text.py` | `Fight/monster_effect_text.py`, and into `Fight/picker/` with `monster_actions.py` when 9a makes that | Runtime code |
| `player_logs/main_party.json`, `Tools/migrate_monster_*.py` | deleted (Q9 for the migrations) | Nothing reads them; git keeps their history |
| `rules.txt`, `FEATURE_GAPS.md` | `SourceTexts/` and `Notes/backlog/combat-feature-gaps.md` (Q12) | Where the repo keeps source texts and audits |
| each campaign's `Campaign.py`, `Players.py` | `campaign.py`, `players.py` | One case per folder. `ENCOUNTERS.md`'s "add a campaign" says so |
| `CombatUIQt/asker.py`, `CombatUIQt/resources.py` | `window_asker.py`, `resources_mixin.py` | Named for what's in them (`WindowAsker`, `ResourcesMixin`), and no clash with `Fight/` |
| `CombatUIQt/logger.py` | `window_logger.py` (R35; done, R38) | Named for `WindowLogger`, like `window_asker.py`; no clash with `Fight/logger.py` |
| `CombatUIQt/rest.py` | split in step 7: `short_rest_dialog` into `dialogs/short_rest.py`, the command line's `apply_long_rest` and `run_short_rest` into `rest_commands.py` | It's two things today, and neither is `rests_mixin.py` or `Fight/rests.py` |

**The UI's subfolders** (10d). Every file moves once. A mixin doesn't move,
because step 7 replaces it with a view class, and that class is made in its
folder. 9b's new modules (`dialogs/more_info.py`, `arena/texts.py`,
`use_cast/texts.py`) are made in theirs. Files no step touches move by
themselves, between slices:

| Folder | Now (any time) | When steps 7 and 9b make them |
|---|---|---|
| `player/` | `player_view.py`, `player_server.py`, `player_page.html` (move its `!` line in `.gitignore` with it) | |
| `arena/` | `arena_view.py`, `map_painter.py` | `arena_mixin.py`'s views, `texts.py` |
| `turn_column/` | `log_feed.py`, `trigger_prompt.py` | the turn panel, turns and timer views |
| `window/` | `shortcuts.py`, `window_asker.py` | the panels `window_mixin.py` builds |
| `widgets/` | `tree_filter.py`, `effect_dialog_widgets.py` | |
| `dialogs/` | | one module per dialog, `short_rest.py` |
| `cards/` | | the cards view |

Left at the top of `CombatUIQt/`: `app.py`, `styles.py`, `settings.py`,
`rest_commands.py`, `KEYBOARD_SHORTCUTS.md`, `undo.py` (step 6 decides
where it goes) and `state.py` (step 7 deletes it). Section 2 called the
turn column `turn_panel/`; it's `turn_column/` here because that's what
the GM sees and what the code's docstrings call it.

**How a move is done** (one commit per package or per row, a pure move):

- `git mv`, so `git log --follow` keeps the history. On Windows a rename
  that only changes case (`Campaign.py` to `campaign.py`) needs two
  `git mv`s through a temporary name, since the filesystem ignores case.
- Every importer is pointed at the new path in the same commit. No
  re-export shims (as in R17 and step 9). The importers are not only
  `combat/`: tests, `Run*.py`, the campaigns' `encounters.py` and the
  skills' scripts (`.claude/skills/*/*.py`) import these modules too.
- **What follows file paths moves with them**, the same list as step 9:
  `monkeypatch.setattr(module, ...)` targets (none use a string path
  today), `test_roll_sites`, `test_text_readers`, the structure test's
  lists, and `tests/codebase/test_layering.py`'s layer map (a new package gets its
  layer, or inherits `"Combat"`). Also `pyrightconfig.json` and
  `typecheck.sh` (they name a `Tools/` file), `.gitignore`, and
  `.claude/settings.json` (its allowed `combat/tools/...` commands).
- The logs on disk don't store module paths (checked 2026-11-23), so old
  encounter and player logs still open.
- `content/monsters/` is left alone. Its `__init__.py` and `CR_*/` are
  generated, and their place is in `generate_monsters.py`, the skills and
  CLAUDE.md.
- `Tools/`'s hand-run scripts stay where they are (`monster_score.py`'s
  path is in CLAUDE.md, four skills, the `monster-balancer` agent and the
  permissions).

**10.0. The rule first.** `tests/codebase/test_combat_ui_structure.py` gets three
checks, in the same ratchet style as the others: the files loose in
`combat/` (an allowlist of today's, which may only shrink); module names
that clash (an allowlist of today's clashes, which may only shrink); and no
`combat.tools` import outside `Tools/` (an allowlist with
`monster_effect_text`'s importers).

**The order.**

- **10.0** and **10a** (the deletions and stray files) any time. They're
  tiny.
- **10b** (the loose modules, one package per commit) any time, but never
  during a step 5 slice or a step 9a split that edits the same modules.
  `Summons.py` and `WildShape.py` go after any slice still moving code out
  of their mixins.
- **10c** (the clashing names in `CombatUIQt/` and the campaign folders'
  case) any time.
- **10d** (the UI's subfolders): the "now" column any time between slices,
  the rest as steps 7 and 9b make each module.

**Done when:** `combat/` holds only packages, `Definitions.py` and
`CHEATSHEET.md`; the three allowlists of 10.0 are empty; the full suite and
pyright pass; and `run_combat_simulator.py` opens an encounter and a player
log from the command line, `tools/prepare_encounters.py` checks a
campaign and `monster_score.py` scores a monster (they find their files by
path, which tests don't cover).

### Step 11: loose ends *(small, any time)*

A survey of `combat/` outside `Monsters/` and `Tools/` (2026-11-24, R36)
found it in good shape: no TODOs, 9 imports inside functions, 3 broad
`except`s. What's left is small and doesn't fit steps 1 to 10. Each part is
a commit of its own and changes no behaviour, apart from 11d (only a bug's)
and 11f (where reports are written). The numbers are from that day; check
each before you change it.

- **11a. Dead code.**
  - Functions nothing calls (a whole-repo name search, Qt and
    `BaseHTTPRequestHandler` overrides left out):
    `Campaigns/CurseOfTheLich/players.py`'s `get_players_group`,
    `ConditionsMixin._take_dash` and `_stand_up`, `SpellsMixin._relink`,
    and `TurnsMixin._is_last_turn`. R34 kept `_stand_up` and `_relink` as
    wrappers, and none has a `CombatWindowState` stub left. Delete them.
    Decision 2 covers names the tests use, and the tests use none of
    these.
  - Imports nothing uses (pyflakes, 4 hits): `player_view.py` imports
    `first_number`; `conditions_mixin.py` imports `FEATURE` and `SPELL` at
    line 22 and again at line 80; `Arena/arena.py` re-exports
    `TRAIT_MOVEMENT` under a `noqa`, and nothing imports it from there.
  - Then a ratchet in the structure test: no unused imports in `combat/`
    (an AST check like the others, since pyflakes isn't in
    `requirements.txt`).
- **11b. Code only the tests call.** 14 functions in the app have no
  caller outside `tests/`. Decide each one:
  - **Test hooks on a view, kept:** `arena_view.py`'s `area_color`,
    `aiming_area`, `area_shown`, `hover_text`, `reach_shown` and
    `cell_center`, and `map_painter.py`'s `block_shown`, `set_object` and
    `pick_choice`. They read what the view shows or drive it the way a
    click does. Give each a one-line "for tests" docstring if it lacks one.
  - **Check whether the test should call the real path instead:**
    `Arena/speeds.py`'s `speeds_text`, `Effects/modifiers.py`'s
    `resists_all_damage`, `Fight/saves.py`'s `roll_attack`,
    `SpellsMixin._apply_cast_spell` and `WildShapeMixin._wild_shape_uses_left`.
    If the app does the same thing another way, the test moves to that way
    and the function goes. If not, it's a hook and stays.
- **11c. One d20 roller.** `TurnPanelMixin._roll_d20_for_attack` has the
  same body as `Fight/saves.py`'s `_roll_d20` (advantage, disadvantage,
  `randint`). The window calls the Fight one. `test_roll_sites`'
  `ROLLERS` and `ROLL_SITES` entries for it go too, and no test
  monkeypatches it today.
- **11d. Broad `except Exception`s** that turn any bug into a silent
  default: `dialogs_mixin.py:624` (a feature's description, `pass`),
  `PlayerCombatant.py:135` (a spell becomes level 0) and `WildShape.py:161`
  (a spell has no costly component). Each guards "a spell or feature the
  factory doesn't know". Catch the exception `SpellFactory` and
  `get_description` raise for that, so other errors show. This is
  behaviour-preserving for every known spell and feature, which a test of
  each confirms. Do it after 10b moves the last two.
- **11e. `print` in the window.** `encounters_mixin.py` (2) and
  `logging_mixin.py` (2) print to the terminal: a log set up or restarted,
  an event not logged, an Undo. Send them through
  `logging.getLogger(__name__)`, with the same text at INFO (DEBUG for
  "Undid"), so tests and the explore harness can capture them. The
  `__main__` blocks of `EncounterDifficulty.py` and
  `monster_effect_text.py` keep their prints.
- **11f. `Tools/`'s outputs** (Q15). Three scripts write their HTML into
  `combat/tools/` (`monster_cr_compare.html`,
  `monster_cr_distributions.html`, and `player_statistics_report.html` by
  default into the campaign's folder), where `.gitignore`'s `*.html`
  hides them. Two more files there come from scripts that are long gone
  (`monster_credit_cost_report.html`, `monster_stats_report.html`), and
  the template `generate_monster_cr_distributions.py` reads is ignored
  too, so a fresh clone can't run it (DI-116, a fix of its own).

**Done when:** the five dead functions and four unused imports are gone,
with their ratchet; each of 11b's 14 is kept with a reason or gone; one
d20 roller; no `except Exception` in `combat/` outside `Tools/`; no
`print` outside a `__main__` block or `Tools/`.

### Step 12: the names left *(renames only, after steps 0 to 11)*

Steps 9 and 10 split the long files and move the loose ones. What they
leave (a survey, 2026-11-24, R37) is names a reader still has to learn the
hard way: modules named for one part of what they hold, one dialog with
three names, "log" for four different things, a package whose name means
something else everywhere outside it, and tests named after modules that
no longer exist. This step comes last, after step 8, when steps 7, 9 and
10 have made the layout final, so nothing is renamed twice.

It's renames and moves only, done the way step 10 says ("How a move is
done": `git mv`, every importer in the same commit, no shims, the
path-following tests and lists moved along). Two differences:

- Step 8 has run by then, so each commit also updates the prose that names
  the old name: `campaigns/CHEATSHEET.md`, `HOWTO.md`, the agent prompts and
  skills, and the other two plans.
- 12c renames a method the tests call and two test files, which Decision 2
  and step 10's "class and function names don't change" rule out (Q16).

The sizes and counts below are from 2026-11-24, before steps 5 to 11
finish. Check each row against the code of the day: if a later step
already fixed a name, drop the row.

**12.0. The rules first**, in `tests/codebase/test_combat_ui_structure.py`, as
ratchets like 10.0's:

- The name-clash check also folds a trailing `s`, so `Fight/step.py` and
  `CombatUIQt/steps.py` clash, and so would `rest.py` and `rests.py` if
  step 7 left them. Anything else it finds goes on the allowlist with a
  row in 12a, or with the reason it's fine.
- Test names: a `tests/test_*.py` that tests one `combat/` package starts
  with that package's prefix (12e). An allowlist of today's exceptions,
  which may only shrink. (Superseded 2026-12-19: see 12e.)

**12a. Modules named for one part of what they hold** (one commit per row):

| Now | Goes to | Why |
|---|---|---|
| `Fight/saves.py` (594 lines: saving throws, but also rolling attacks and the d20, `CustomEffect` and `EffectOption`, `damage_text`, the `known_*` numbers, and reading the damage and Hit Points the GM typed) | Split by job, under step 9's rules for a split although it's under the limit: `EffectOption` and `CustomEffect` to `picker/` (as `picker/option.py`), reading typed amounts to `picker/amounts.py`, rolling to `rolls.py`. `saves.py` keeps `SaveResult`, `save_modifier`, `roll_save`, `save_reminder`, `is_immune_to`. The code's seams decide the rest | 36 modules import it, most for something that isn't a save |
| `Fight/attacks.py` (56) and `Fight/attack_rolls.py` (157) | One `Fight/attacks.py`: a roll checked against its target, the rolls the GM types in, and `roll_attack` from `saves.py` | Three modules answer "does this attack hit?". 9a's sketch put `attack_rolls` in `picker/`, but it's about hitting, not about what the picker offers |
| `Fight/log.py` | `Fight/replay.py` | It records the fight into its log and rebuilds a fight from one. "Log" also names `Fight/logger.py` (the `Logger` protocol), `Fight/public_log.py` (the log as the players read it) and step 10's `Logs/` (the files on disk) |
| `Fight/stats.py` | `Fight/battle_statistics.py` | The Statistics dialog's counters. Everywhere else in the repo "stats" means ability scores or a stat block |
| `Fight/cascade.py` | `Fight/condition_cascades.py` | What gaining or losing a condition sets off. In `Fight/` alone, "cascade" doesn't say of what |
| `CombatUIQt/steps.py` | `CombatUIQt/window_steps.py` (in `window/` after 10d) | It runs a `Fight/step.py` operation from the window: named like `window_asker.py` and `window_logger.py`, and no clash (12.0) |

**12b. Packages and content modules named for what's in them.**

- `combat/lasting_effects/` holds the *lasting* effects on a combatant: badges,
  their modifiers and their triggers (its `__init__.py` says so).
  Everywhere else "combat effects" means what using a spell or feature
  does: `combat_effects/combat_effect.py`, every `combat_effects()` method,
  the `combat-effects` skill, and the effects plan's own title. Q17:
  rename it (**done** by the folder-structure plan: `Effects/` is
  `combat/lasting_effects/`, R47), and `combat/arena/lasting.py` (areas
  that stay on the map) to `combat/arena/lasting_areas.py`, so "lasting"
  always says what lasts. That one waits until no effects-plan step has
  the file open, like 9a's splits.
- `engine/spells/summons.py` (`SummonSpec`, what a feature summons) is the
  third module called Summons, beside the `combat/Summons.py` that 10b
  merges and `Fight/summons.py`. Modules are snake_case and named after
  their main class (the naming-convention plan), so it becomes
  `engine/spells/summon_spec.py` (R47). Q19 is settled: the
  folder-structure plan moved the combat vocabulary to `combat_effects/`.

**12c. One name for the Use / Cast dialog** (Q16, one commit). The GM sees
"Use / Cast": the button, the card's menu entry, the window title and
`KEYBOARD_SHORTCUTS.md` all say so, and its code is in `use_cast/`. But
the method that opens it is `_show_custom_condition_dialog` (167 uses in
the tests), 14 docs, skill and agent files call it "the Custom Effect
dialog", `CustomEffect`'s docstring calls it "the Custom dialog", and its
tests are `tests/combat/ui/test_custom_conditions.py` and
`tests/combat/ui/test_custom_effect.py`. Rename the method
`_show_use_cast_dialog`, the tests `test_combat_ui_use_cast_*.py`, and
the prose "the Use / Cast dialog", keeping "the picker" for its list of
rows. `CustomEffect` keeps its name: it is the custom effect the dialog
applies. The `combat-effects`, `spell-combat-effects` and
`feature-combat-effects` descriptions are how Claude picks those, so the
agent index is rebuilt (its hook does that) and checked.

**12d. The campaigns' encounter log folder** (Q18).
`Campaigns/<C>/combat_logs/` holds the encounter logs, and everything else
calls them that: `EncounterLogs.py` (step 10's `Logs/encounter_log.py`),
the window, `prepare_encounters.py`, and its sibling folder `player_logs/`.
So `encounter_logs/` (snake_case, R47). Unlike every other row here, this moves the GM's play
data, which git ignores, so the commit's message says which folders to
move by hand on the one machine that has them (39 files name the folder,
`.gitignore` among them).

**12e. Test names follow the package they test.** *Superseded
2026-12-19 by [test-layout-plan.md](../done/test-layout-plan.md): the tests are in
folders that mirror the code (`tests/combat/arena/`, `tests/combat/fight/`,
`tests/combat/ui/`), so the folder names the package and the prefixes were
dropped. Nothing below is left to do.* Q14 kept `tests/`
flat, and most prefixes already say what's tested: `test_arena_*` (15
files), `test_fight_*` (13) and `test_combat_ui_*` (44). The rest:

- `Effects/`' tests are `test_active_effects.py`,
  `test_effect_modifiers.py`, `test_combat_modifiers.py` and the nine
  `test_*_triggers.py`: `test_effects_*` (or `test_lasting_*` after Q17).
- `test_summons.py` and `test_wild_shape_forms.py` test what 10b merged
  into `Fight/summons.py` and `Fight/wild_shape.py`:
  `test_fight_summon_options.py` and `test_fight_wild_shape_forms.py`.
- `test_log_files.py`: `test_logs_files.py`; `test_encounter_loading.py`
  tests `Tools/prepare_encounters.py` and `Encounters/`, so
  `test_encounters_loading.py`.
- Kept as they are: tests of content (`test_spell_combat_effects.py`,
  `test_monster_*`, `test_feature_summons.py`) and the cross-cutting checks
  (`test_layering.py`, `test_roll_sites.py`, `test_text_readers.py`, the
  structure test), each on 12.0's allowlist with that reason.

A rename only, never a merge of two files, so `git log --follow` and the
test counts stay comparable. Notes, skills and agent prompts that name a
test file by path are updated in the same commit.

**12f. `Tools/` and the tools.scrapers.**

- `tools/monsters/scrape_monsters.py` scrapes aidedd.org like
  `tools/scrapers/aidedd_spell_scraper.py`, and `tools/scrapers/` holds every
  other scraper. It becomes `tools/scrapers/aidedd_monster_scraper.py`, named like
  its neighbours (R47), and still writes `content/monsters/monsters_raw.json`. The
  `content-scraper` agent's description adds it.
- `tools/create_player_statistics_report.py` is the one report script that
  starts with `create_`; the other two are `generate_*`. It becomes
  `generate_player_statistics_report.py`.
- The rest of `Tools/` keeps its paths, for step 10's reasons.

**12g. Module headers that say what's there** (one commit, docstrings
only). 15 of `CombatUIQt/`'s modules open with "X mixin for CombatAppQt."
and 19 of `Fight/`'s cite the step that moved them ("(Notes/
combat-ui-refactor-plan.md, step 5.3, ...)"), which is history git keeps
once the plan is done. After step 7 and the renames above, each module's
first line says what it holds, and cites a plan only for a rule that was
decided there.

**The conventions this step adds** to step 10's:

- A module's name covers everything in it. When a module gains a second
  job, its name or a split follows, whatever its size.
- A UI module is named for what the GM sees (`cards/`, `turn_column/`),
  never for a rule `Fight/` has a module for. 12.0's clash check enforces
  it.
- A Qt module that implements a `Fight/` protocol is `window_<name>.py`.
- One thing has one name in the UI, the code, the tests and the prose:
  the one the GM sees.

**The order.** 12.0 first. Then 12a, 12f and 12g any time within the step,
one commit per row. 12b's `summon_spec.py` any time, `lasting_areas.py`
once the effects plan has nothing open there. 12c after Q16, 12d after
Q18. 12e is superseded (the test-layout plan).

**Done when:** 12.0's checks pass, their allowlists holding only entries
kept with a reason; `git grep` for each old name finds nothing outside
`Notes/`' Revisions; the full suite and pyright pass; and step 10's "Done
when" commands still run, plus the moved scraper and report script start.

## 4. Coordination with the other plans

- **[combat-clean-code-plan.md](../done/combat-clean-code-plan.md)** (2026-12-07)
  covers the design inside each module (data shapes, construction, what
  pyright can see, how text is built). This plan covers where code lives.
  An area of that plan waits for the step here that is moving its files.
- **[combat-simulation-plan.md](combat-simulation-plan.md)** (2026-12-24)
  runs encounters without the window through `combat/fight/`. Its first
  two steps are this plan's: step 5.4's apply path
  (`_apply_effect_to_targets`), and the turn passing `_pass_turn` sets off.
  Do them here, and mark them in both plans.
- **Where they stand.** The effects plan is down to content (Phase 4.3,
  spells and features: content files, not the UI), Phase 5 (sheet chips:
  `sheets/`) and open questions Q63 and Q66. The arena plan's steps
  1-28 are done, and what's left is Later items 11-14. So feature work
  has paused at a good moment for this plan.
- **No two changes to the same file at once.** A refactor step and a
  feature step never edit the same file in parallel. Before a step starts,
  say in its Status row which files it moves. Content work (effects plan
  4.3) can continue throughout, since it doesn't touch `combat/ui/`.
- **Order against the arena's Later items.** Do items 11 (map on the Player
  Screen and player link) and 13 (doors, jumps) after step 5, since they
  read the fight from outside the window. Items 12 (areas count height)
  and 14 (distance rules) are in `combat/arena/` and can go any time.
- **New dialog features** (anything the effects plan adds to Use / Cast)
  wait for step 3 to finish, or go in before it starts. Never during it.
- **File splits (step 9) never run beside other work on the same file.**
  A split touches every importer of the moved names, so it goes in alone,
  between slices, with nobody else's uncommitted changes in those files
  (check `git status` first). The same goes for step 10's moves, which
  also touch `campaigns/` content and the skills' scripts.

## Decisions

1. **Behaviour-preserving only.** No step changes what the GM sees or what
   a fight does. Bugs found are logged and fixed separately. (In the plan,
   for the user to overrule.)
2. **The tests keep their names; the app doesn't keep them for the
   tests** (revised 2026-12-23, R48). The 2,833 test uses of the 215
   private names keep working, but once a method's code has moved to a
   view, its one-line delegate lives in a test driver
   (`tests/_combat_ui.py`, a `CombatAppQt` subclass the tests build), not
   in `CombatAppQt`. Production code then holds no methods that only
   tests call (step 11's own rule), and a test still says what the GM
   does. Tests move to the views' own methods only when they're edited
   for another reason (Q4).
3. **`objectName`s are a contract.** The tests, the widget dumps and the
   explore harness find widgets by them, so a refactor never renames one.
   (In the plan.) An objectName that nothing finds a widget by, used only
   as a style class, may change (R7).
4. **The core logs through a `Logger`** (the user, 2026-11-23). Like the
   `Asker`, a Protocol in `combat/fight/logger.py` that the rules are given:
   the window's forwards each line to `_log_event`, and tests keep them in a
   `RecordingLogger`. Chosen over returning the lines in a result (the
   `StepResult` of section 2), which would split every operation that logs,
   asks and logs again around each question, and over doing step 6 first.
   Line order and Undo stay as they are (R32).

## Open questions

- **Q1. Old logs.** Should every old encounter and player log keep replaying
  forever, or can a log version and a one-off migration script upgrade
  existing logs so the compatibility shims can go? Blocks nothing; it
  decides how much of step 5's log code can be simplified. *Suggestion:* a
  `"version"` field and `combat/tools/migrate_logs.py`, run once over
  `combat/player_logs/` and the campaigns' encounter logs, then delete the
  shims. The player logs are long-lived campaign data, so back them up
  first.
- **Q2. TypedDict or a class?** A `Combatant` attrs class would give
  methods and real attributes, but touches every `char["..."]` in the repo
  and undo's dict copying. *Suggestion:* TypedDict only (step 2). Revisit
  after step 5, when most access goes through the core.
- **Q3. How far to go with mixins?** *Suggestion:* step 7 as written:
  compose the views, which have clear boundaries. If a leftover mixin is
  small and only glue, keeping it is fine.
- **Q4. Moving old tests.** *Suggestion:* don't migrate in bulk. New rules
  tests go against `combat/fight/`, and an old UI test moves only when it's
  edited for another reason.
- **Q5. Who does the work?** *Suggestion:* the `combat-simulator` agent
  (opus) per step, one step at a time (no parallel agents on these files),
  and a `code-reviewer` pass after steps 3, 5 and 7. Steps 0-2 are small
  enough to do in the main session.
- **Q6. The file-size limit.** What length makes a file a candidate for
  step 9? *Suggestion:* 1,000 lines, as the ratchet's limit, with the
  "more than one job" test deciding whether a file over it is split or
  allowlisted. 800 would also catch `map_painter.py`, `cards_mixin.py`
  and `window_mixin.py`, which each do one job today.
- **Q7. Packages or flat siblings?** Should a split file become a package
  (`Fight/picker/`, `Effects/modifiers/`) or sibling modules beside it
  (`Effects/armor_class.py`)? *Suggestion:* a package where section 2
  already sketched one (`Fight/picker/`, `dialogs/`, `arena/`), flat
  siblings elsewhere. Turning `modifiers.py` into a package would change
  the import path of every one of its importers for no gain.
- **Q8. Step 10's conventions and package names.** PascalCase folders,
  snake_case modules inside them, and the new packages `Encounters/`,
  `Logs/` and `Data/`? *Suggestion:* yes, as step 10 lists them.
  `Encounters/` rather than putting the code in `Campaigns/`, so that
  folder stays content a GM edits. *Built (R35), for the parts done so
  far:* the campaign folders' modules are snake_case, and 10.0's checks
  follow these conventions. The new packages come with 10b.
- **Q9. The one-time migration scripts** (`Tools/migrate_monster_*.py`,
  476 lines, all run). *Suggestion:* delete them. git keeps them, and
  `generate_monsters.py` already writes the format they migrated to.
  *Built (R35):* deleted.
- **Q10. Merge or rename?** `Summons.py` into `Fight/summons.py` and
  `WildShape.py` into `Fight/wild_shape.py`, or keep two modules each with
  telling names? *Suggestion:* merge, since both results stay under the
  1,000 lines of Q6. If a merge would make an import cycle, keep two:
  `Fight/summon_options.py` and `Fight/wild_shape_forms.py`.
- **Q11. Rename `CombatUIQt/`** to something shorter, such as
  `combat/Window/`? *Suggestion:* no. 36 test files, 17 agent and skill
  files and HOWTO.md name it, and the name is odd but not ambiguous.
- **Q12. `FEATURE_GAPS.md` and `rules.txt`.** *Suggestion:* move them as
  step 10's table says, unchanged. Whether `FEATURE_GAPS.md`'s open items
  go into `Notes/discovered-issues.md` is a separate triage, not part of a
  move. *Built (R35):* `Notes/backlog/combat-feature-gaps.md` and
  `SourceTexts/RulesDefinitions/rules_definitions.txt`, both unchanged.
- **Q13. Two copies of the rules.** The Rules dialog reads
  `combat/rules.json` (159 entries, written in 2026-07 from what is now
  `SourceTexts/RulesDefinitions/rules_definitions.txt`). The repo also has
  the 2024 Rules Glossary (`SourceTexts/RulesGlossary/`, 155 entries) that
  the `rules-glossary` skill keeps current, and the code and the
  `rules-checker` agent cite it. Should the dialog read the glossary, so
  there's one copy? *Suggestion:* yes, as its own change after 10b, since
  it changes what the GM reads. Then `rules.json`, `rules_definitions.txt`
  and 10b's `Data/rules_reference.*` row go, and the dialog's loader sits
  with the glossary's reader. Until then, 10b moves them as its table
  says.
- **Q14. A folder for the combat tests?** 108 of `tests/`' 170 files are
  combat tests, 44 of them `test_combat_ui_*`, all flat. *Suggestion:* no.
  A flat folder with a prefix is easy to grep and to name in a command,
  and a move would change every test path in the notes, skills and agent
  prompts for little gain. Revisit if `tests/` passes about 250 files.
- **Q15. Where `Tools/`' reports go.** *Suggestion:* `Output/Combat/`,
  which is already ignored and where the repo's other generated pages go.
  The template is tracked beside its script (DI-116), and the two stale
  reports are deleted locally. `player_statistics_report.html` stays in
  the campaign's folder, where the GM looks for it.
- **Q16. Renaming a name the tests use** (12c). Decision 2 keeps every
  private name the tests call, and step 10 keeps class and function names.
  May step 12 rename one whose name says something other than what it
  does? *Suggestion:* yes, only in step 12 and only for such a name (today
  just `_show_custom_condition_dialog`), by an exact search and replace
  over `combat/`, `tests/` and the prose in one commit. Everything else
  stays as Decision 2 says.
- **Q17. Rename `combat/lasting_effects/`?** It holds the lasting effects on a
  combatant, while "combat effects" means what a spell or feature does
  everywhere else. *Settled* (R47): the folder-structure plan named it
  `combat/lasting_effects/`. Left: `combat/arena/lasting.py` →
  `lasting_areas.py`, once the effects plan has no step open in it.
- **Q18. `combat_logs/` → `encounter_logs/`?** (snake_case since the naming-convention plan, R47) *Suggestion:* yes, as 12d
  says, with the GM moving the three campaigns' folders by hand (back them
  up first). No code that reads the old name, since the logs live on one
  machine.
- **Q19. `model/content/`'s combat vocabulary.** 11 of its 20 modules are
  what content uses to describe a fight (`CombatEffect`, `CombatArea`,
  `CombatModifiers`, `CombatTriggers`, `StandardActions`, `Summons`, ...).
  A `model/content/Combat/` subpackage? *Settled* (R47): the
  folder-structure plan moved them to the top-level `combat_effects/`. Before that, the suggestion was no. Hundreds of
  content files import them by their path, the character engine's layout
  is outside this plan, and their names already say "Combat". Only the
  clashing `Summons.py` is renamed (12b).

## Revisions

- **R1 (step 0, 2026-11-22).** The long-function rule skips `combat/tools/`
  (hand-run report scripts, outside this plan) as well as
  `content/monsters/`. Its budgets are caps, not exact numbers: a function
  that shrinks doesn't fail the test, so feature work isn't blocked by
  every line it removes. A function that drops under 150 lines must come
  off the list. The stub budget is 207, not 206: fixing the pyright error
  added the missing stub. The test caught its first growth the same day
  (a two-line comment in the Use / Cast dialog), which moved to a
  docstring.
- **R2 (step 0).** The pyright error was more than a missing stub.
  `PendingAttack.rider` (`combat/lasting_effects/triggers.py`) is typed `object`
  because `CustomEffect` lives in the UI's `saves.py`, which
  `combat/lasting_effects` may not import. `damage_mixin.py` narrows it with
  `isinstance` for now. Step 5.1 moves `saves.py` down, and then the field
  can name its type.
- **R3 (step 1.2).** The action types were defined in four places (the
  app's `ACTION_ECONOMY_TYPES`, `effect_options.FEATURE_ACTION_COSTS`,
  `triggers.REACTION`, `lasting.ACTION` / `BONUS_ACTION`). They're now one
  `ActionCost` StrEnum in `combat/definitions.py`, beside `Phase`. Both
  enums keep the old strings as values, so logs, `action_uses` keys and
  tests comparing with `"COMBAT"` are unchanged. **Lesson for later steps:
  Qt's `findData` matches item data by type**, so an enum member and its
  string don't find each other. Give Qt `str(member)` as item data (the
  Use / Cast dialog's `actionCost` box does).
- **R4 (step 1).** 1.4, one helper for the GM's questions, is folded into
  step 5.4. There are only four yes/no questions, and step 5's `Asker`
  replaces them anyway. 1.5, a button factory, is dropped. Of the 88
  `QPushButton(...)`s, 34 take no setup at all and no sequence repeats
  more than 12 times, so a factory would be cleverness for nothing.
- **R5 (step 1.6).** A scan found no dead mixin methods and no stub without
  an implementation. The only unused UI-side code was `Summons.spec_for`,
  which `source_for` had replaced, and it's deleted.
  `combat/Combatants.py`'s unused `SaberToothedTiger` is encounter
  content, not UI code, and stays.
- **R6 (step 1.3, before starting it).** The golden widget dumps record
  each widget's `styleSheet()` and dynamic properties, so moving inline
  styles into QSS changes `tests/snapshots/combat_ui_cards.json` and
  `combat_ui_more_info.json`. 1.3 is therefore a reviewed output change:
  regenerate them, read the diff (style text replaced by a property, and
  nothing else), and compare a `run-apps` screenshot of the window from
  before and after.
- **R7 (step 1.3, done).** What was built, and what it taught:
  - **ObjectNames as style classes, not a new `role` property.**
    `styles.py` already styles by objectName (`#secondary`, `#divider`,
    `#sectionHeader`), so the 75 static inline styles became objectNames
    (`muted`, `caption`, `goldHeading`, `panelTitle`, `cardResource`, ...)
    with their rules in one block at the end of the QSS. Being last, they
    win any specificity tie. The 23 left inline are computed per state (HP
    bar and badge colours, the damage type's colour, a rolled initiative,
    the player link button) or are a menu's own QSS, which guards it
    against a card's inline style cascading into it.
  - **Decision 3 gets a narrow exception:** three card labels were named
    `secondary` and overrode most of it inline. They're now `cardTempHp`
    and `caption`. Nothing looks them up (no test, no explore harness), so
    an objectName used *only* as a style class may change. One that a test
    or the harness finds a widget by still may not.
  - **The 12 dialogs no longer set the whole QSS on themselves.** The app
    sets it once (`run()`, and `rest.py`'s own entry point). The tests'
    `QApplication` (`tests/_combat_ui.py`) now sets it too, as `run()`
    does. Without that, the Settings dialog laid out in Qt's default font
    and failed `test_the_settings_dialog_fits_the_smallest_window` (620px
    > 600).
  - **The golden dumps changed in exactly two ways:** each inline `style`
    became its `object_name`, and `fixed_height` now appears where the
    app's QSS gives one (HP bars 16px, dividers). Before, a test window had
    no stylesheet, and a dialog only got its own copy lazily, after the
    dump was taken.
  - **Verified pixel-identical** in the real app's styling. The main
    window (initiative, a fight with a summon, the party view) and 25
    dialogs (More Info for all 13 combatants, Add Combatant, Settings,
    Player Link, Statistics, Rules, a rule popup, Load Encounter,
    Encounter Log, Map Painter, Short Rest, the tie-break, the party view)
    were screenshotted before and after and diffed pixel by pixel. The
    only difference was a log timestamp in Load Encounter.

- **R8 (step 2, 2026-11-22).** Annotating every signature with `Combatant`
  at once was tried and measured, then reverted. A sweep switched 703
  annotations (combatant-like parameters, `list[dict]`s, the window's
  attributes), and pyright then reported 922 errors:
  - **443** were reads of optional keys (`char["x"]`). Nearly all were
    keys both builders always set, now `Required`.
  - **About 400** were plain `dict` values flowing in from places the
    sweep couldn't see: dataclass fields like `PendingAttack.attacker`,
    helpers with parameters named `a`/`b`, and locals inferred from
    untyped sources. Each needs its source found by hand, over several
    rounds.
  - **Only 3** were undefined keys, and all three were the sweep's own
    false positives (dicts that aren't combatants).

  So the full switch would have been a diff of a thousand-plus lines that
  found no bug, while step 5 touches each of those signatures anyway. Step
  2 became the schema plus a test that does the type checker's key check
  (any literal key used on a combatant must be declared). The switch to
  `Combatant` in signatures is step 5's item 6. Two smaller lessons:
  - **Partial adoption doesn't work:** a TypedDict isn't assignable to or
    from `dict`, so returning `Combatant` from the builders alone breaks
    every caller.
  - **The runtime probe found three keys the static scan missed**
    (`known_resistances`, `known_immunities`, `shield_off`), so a schema
    should come from both.

- **R9 (step 3a, 2026-11-22).** The readers of rolls typed at the table
  (`typed_totals`, `typed_attacks`, `typed_extras`, `typed_maximum`,
  `rolls_in`), `nth` and the Times copies (`repeated`) are now
  `combat/ui/use_cast/form.py`, Qt-free and unit tested
  (`tests/combat/ui/test_use_cast_form.py`).
  - **Errors as exceptions:** in the dialog, each reader wrote its problem
    into the error label and returned None. Now it raises `FormError`
    with the same text, and the dialog's one-line wrappers show it
    through `read_or_say(read, say)`. Same text, same None.
  - **Plain arguments:** the readers take the boxes' text, not the boxes,
    and `repeated` takes the Damage text, type and amount kind it used to
    read from the widgets.
  - **What's left for 3b:** `do_apply` still builds the effect in the
    closure. Its reading moves out in 3d, once 3b has made the closure a
    class.
  - **How to do 3b safely:** the closure has no `nonlocal` (its shared
    state is dicts and lists), so turning it into a class is a rename.
    Every name a nested function reads from the outer function becomes
    `self.<name>`, and the app's `self` becomes `self.app`. Python's
    `symtable` lists each nested scope's free variables exactly, so the
    rename can be a scripted codemod. A text replace would also hit inner
    parameters that shadow outer names.

- **R10 (step 3b, 2026-11-22).** The closure is now the class
  `_UseCastDialog`, still in `conditions_mixin.py`. Moving it to
  `use_cast/dialog.py` with its imports is 3c's first commit, so that
  commit is a pure move.
  - **Done by a codemod** (a symtable-driven rename, as R9 planned). Of the
    function's 190 locals, 121 became attributes: each one a nested
    function or lambda reads, plus the 45 nested functions themselves,
    which became methods. The other 69 (widgets only the dialog's setup
    uses) stay locals of `run()`. 802 references were renamed, and the
    app's `self` became `self.app`.
  - **`_show_custom_condition_dialog`** keeps its signature and docstring
    and runs `_UseCastDialog(self).run(pick, cost, kept_area)`. Its 165
    test uses work unchanged.
  - **Comprehensions stay as they are:** a name read only by a
    comprehension in the dialog's setup stays a local, because a
    comprehension runs at once and a closure doesn't. The one `:=` (in a
    generator expression) relies on that.
  - **Result:** pyright clean with no hand fixes. 1,829 combat UI tests
    pass. The `combat-ui-explore` sweep over every campaign reports 0
    problems.
  - **Two test lists followed the new names:** `test_roll_sites`
    (`show_typed_type` is a method now) and the structure test (`run()`
    616 lines, `do_apply` 146).

- **R11 (step 3c's move, 2026-11-22).** The class is now `UseCastDialog`
  in `combat/ui/use_cast/dialog.py`. 41 module-level helpers and
  constants moved with it: everything it uses, found by following each
  helper's own uses. `conditions_mixin.py` imports back the three it
  still needs (`_SUMMARY_COLOR`, `_ignores_cover`, `_where_from`). It never
  imports the other way, so there is no cycle.
  - **App type and stubs:** the class types its app as `CombatWindowState`,
    not `ConditionsMixin`, which keeps the module free of the mixin. So the
    4 `ConditionsMixin` methods it calls got stubs (`_apply_custom_effect`,
    `_apply_custom_effects`, `_custom_condition_suggestions`,
    `_effect_picker`), and the stub budget went 207 → 211. Step 7 deletes
    the stubs with the class.
  - **Scans that missed subfolders:** `test_roll_sites` and the
    structure test's inline-style count only scanned the top of
    `CombatUIQt/`, so they would have missed `use_cast/`. Both now scan
    subfolders, and a file there is keyed by its path (`use_cast/dialog.py`).
  - **One test moved its import:** `test_combat_ui_arena_ranges` imports
    `_attack_text` from the dialog module now.
  - **Checks:** 2,009 tests pass and the sweep reports 0 problems.
  - **Logged, not fixed:** typing the touched test files showed a pyright
    error in `test_roll_sites.py` that was already there (DI-112).

- **R12 (step 3c's split, 2026-11-22).** `run()` (616 lines) is now 14
  lines that set the three parameters and call one builder per section:
  `_prepare`, `_build_targets`, `_build_picker`, `_build_roll_section`
  (126 lines), `_build_amount_section`, `_build_condition_section`,
  `_build_cost_section` (97), `_build_footer`, `_connect` and `_start`.
  - **Methods, not a class per section.** The plan said a class per
    section. But the form's readers cut across every section (`do_apply`
    reads all of them, and `show_preview` most), so section classes would
    have been held together by cross-references. Builder methods on the
    one dialog give the same readable shape without that.
  - **Same codemod approach** (symtable). A local of `run()` became an
    attribute only if a section reads it before assigning it, meaning it
    needs another section's value. That was 6 widgets (`outer`, `body`,
    `roll_col`, `effect_col`, `name_edit`, `cancel_btn`), plus the three
    parameters. The other 61 stay local to their section.
  - **One hand fix:** `name_edit`'s not-None assert now narrows a local
    before the attribute is set. An assert in one method doesn't narrow
    the attribute in another.
  - **Checks:** 1,851 tests pass. The sweep over every campaign reports 0
    problems. `run()` is off the long-function list.

- **R13 (step 3d, 2026-11-22).** Apply is now three Qt-free steps in
  `use_cast/form.py`, over a `FormValues` record of plain values that
  `UseCastDialog._read_form()` (48 lines) reads from the boxes:
  1. `read_amount` reads the Damage box.
  2. `check_applicable` checks there's a target and something to do.
  3. `build_effect` builds the `CustomEffect`.

  `do_apply` (146 → 50 lines) runs them, the typed-roll readers between
  steps 2 and 3, and then applies the effect. Errors are shown through
  `read_or_say`, as in 3a.
  - **Dice are rolled once, in the same order.** Reading the Damage box
    rolls its dice, so `read_amount` runs once and its `Amount` is passed
    on, never read again. `build_effect` rolls a hit's critical damage
    after it, as `do_apply` did.
  - **`check_applicable` returns True** rather than None. `read_or_say`
    returns None for an error, so a check that returned nothing couldn't
    be told apart from one that failed.
  - **Tests:** `tests/combat/ui/test_use_cast_form.py` has 8 new tests that build
    effects without Qt: targets, something to do, a spell pick, condition
    names, a typed total, an attack's critical damage and Shield boxes,
    and Temporary Hit Points. The dialog's 1,860 UI tests pass unchanged
    and the sweep is clean.

- **R14 (step 3's review, 2026-11-22).** The `code-reviewer` checked steps
  3a to 3d against 08c8fbaa and found **no behaviour change**.
  - **How it checked:** it compared ASTs after undoing the renames, and
    used symtable to look for renames that went wrong or were missed.
  - **One stale test:** 3a moved the dialog's regexes, but
    `tests/codebase/test_text_readers.py` still listed them under
    `conditions_mixin.py`, and it had failed since 2ab7c0c2 because the
    per-step test lists didn't include it. Fixed with the 3d commit: the
    entries point at `use_cast/form.py`. The full suite passes (12,060).
  - **Verification** now ends each step with a full-suite run.
  - **Step 3 is done.**

- **R15 (step 4's split, 2026-11-23).** `_build_window` (680 lines) is
  now 13 lines that call 12 builder methods on the window mixin:
  `_build_frame`, `_build_selection_labels`, `_build_turn_tracker`,
  `_build_damage_controls`, `_build_healing_controls`, `_build_d20_roll`,
  `_build_more_controls` (111 lines, the longest), `_build_action_buttons`,
  `_build_turn_buttons`, `_build_view_buttons`, `_finish_window` and
  `_build_shortcuts`.
  - **Arguments, not attributes.** Unlike 3c, the builders here are
    methods of the app itself, so `self.` attributes would have put
    temporaries like `left_col` on the app. A section takes what earlier
    ones made as typed parameters and returns what later ones need. Only 5
    locals crossed sections (`root_layout`, `panel`, `panel_layout`,
    `columns_layout`, `left_col`).
  - **Done by a script with a guard:** it refused to run if a nested
    function read a local that a later section sets.
  - **Not new modules yet.** The plan said `window/control_panel.py` and
    so on. The builders stay on the mixin for now, so the window doesn't
    have to be passed around. Step 7, which turns the mixins into
    composed views, is where they move.
  - **Checks:** the main window's screenshots are pixel-identical, and the
    full suite passes.
- **R16 (step 4's shortcuts, 2026-11-23).** The shortcuts are a table,
  `SHORTCUTS` in `combat/ui/shortcuts.py` (Qt-free): one row per
  action with its keys, the app method it calls, the method's arguments
  and whether it's combo-sensitive. `_build_shortcuts` is 31 lines that
  make them.
  - **`ACTION_ECONOMY_SHORTCUTS` folded into the table.** It was only
    used to build the A/B/R shortcuts, so it's gone from `app.py` and
    `state.py`.
  - **Attributes:** the 23 one-per-shortcut attributes nothing read are
    gone. The five that the window or tests read stay as typed attributes
    (`_next_turn_shortcuts`, `_previous_turn_shortcuts`,
    `_spell_slot_shortcuts`, `_more_info_shortcut`,
    `_map_painter_shortcut`), and so does `_combo_sensitive_shortcuts`.
  - **Same behaviour:** the shortcuts are made in the same order, and
    each key gives the same key sequence as before (checked: "Esc" ==
    Key_Escape, and so on). N and the Right arrow, and the like, now share
    a row, as they share a line in the doc.
  - **`tests/combat/ui/test_shortcuts_doc.py`** checks the table against
    KEYBOARD_SHORTCUTS.md both ways. Every action has a documented key,
    and every documented key exists. It catches either kind of mistake
    (checked by adding an undocumented shortcut, and by dropping Ctrl+M).

- **R17 (step 5.1, 2026-11-23).** Seven modules moved from
  `combat/ui/` to `combat/fight/` with `git mv`, unchanged:
  `amounts`, `attack_rolls`, `monster_actions`, `saves`, `effect_options`,
  `stats` and `public_log`. None of them imported Qt or anything in the
  UI, as a dependency walk showed. A script pointed everything at their
  new place: 88 files, including the UI's relative imports, tests, the
  two tools, the combat-effects skill's script, the code-lookup agent's
  prompt and the notes. Then one hand fix: a multi-name import whose other
  names stay in the UI.
  - **Not moved:**
    - `undo.py` still writes the Damage and Attack roll fields as it
      restores, so it moves after step 6 has taken that out.
    - `player_server.py`, `styles.py` and `shortcuts.py` are the window's.
  - **No shims.** Every importer was updated in the same change.
    `Notes/discovered-issues.md` keeps the old paths in its entries, since
    only its script edits it.
  - **Tests that follow file paths:** `test_roll_sites` scans
    `combat/fight/` too (its keys didn't change: they're paths within the
    scanned folder), and `test_text_readers` follows the new paths.
  - **5.5's guard is in** (`tests/codebase/test_combat_ui_structure.py`): nothing
    in `combat/fight`, `combat/lasting_effects` or `combat/arena` imports PyQt6 or
    `combat.ui`. There's no allowlist, because nothing breaks it.
  - **Checks:** the full suite passes (12,064) and pyright is clean.

- **R18 (step 5.2, 2026-11-23).** `combat/fight/fight.py`'s `Fight` (a
  dataclass) holds `characters`, `initiative_order`, `current_turn_idx`,
  `round_number`, `phase` and `arena_settings`. The window holds one,
  `CombatAppQt.fight`.
  - **Forwarding properties.** `CombatWindowState` turns the six names
    into properties that read and write the `Fight`, so the mixins, undo,
    the log code and the tests, about 2,800 references in all, didn't
    change.
  - **Not moved yet:**
    - The undo history, because `UndoPoint` is still in the UI (R17).
    - The turn column's prompts, which are what the window shows.
    - The logs, which come with the log code in 5.3's last area.
  - **The stub budget now counts stubs only** (a lone
    `raise NotImplementedError`), so the forwarding properties don't
    count. It stays 211.
  - **Tests:** `tests/combat/fight/test_fight.py` (new) checks a `Fight` without Qt and
    that the window's attributes are its. The full suite passes (12,064 +
    3) and pyright is clean.

- **R19 (step 5.3, damage's first slice, 2026-11-23).** The rules of
  damage on one combatant are now `combat/fight/damage.py`, as functions
  of combatant dicts:
  - `damage_type_modifier`: Immunity, Resistance and Vulnerability, with
    the outcome the log names.
  - `damage_after_defenses`: a save's half, then the defenses.
  - `take_damage`: Temporary Hit Points first, Hit Points no lower than a
    floor, the knockout, and both sides' statistics. It returns a
    `DamageTaken`.

  `DamageMixin` keeps what the window does with them: the log line and its
  value, Bloodied (which logs through the conditions code), the players'
  notes and the card.
  - **What remains a wrapper:** `_damage_type_modifier` stays as a
    one-line wrapper because tests call it. `_damage_after_defenses`
    is gone; its one caller calls the function.
  - **The way the rest of 5.3 goes**, worked out on this slice:
    1. Move the arithmetic and state changes into a function of combatants
       or of the `Fight`. Test it without Qt, with expected values from
       the rules.
    2. Keep logging, prompts and drawing in the mixin.
    3. Move the logging once the log code itself moves (5.3's last area).
  - **Tests:** `tests/combat/fight/test_damage.py` (8 tests without Qt).
    `damage_mixin.py` is 101 lines shorter. The full suite passes (12,075).

- **R20 (step 5.3, damage's second slice, 2026-11-23).** A combatant's
  health is now `combat/fight/health.py`:
  - `death_state`, with the `ALIVE` / `DYING` / `STABLE` / `DEAD` it
    returns (the same strings as before);
  - `regain_hit_points` (no more than the maximum, and someone at 0 comes
    to, with their saves reset) and `give_temp_hp` (they don't stack);
  - `revive`;
  - `fail_death_save`, `succeed_death_save` and `damage_at_zero_hp` (one
    failure, two from a Critical Hit, death from damage at least the Hit
    Point maximum, and Stable ended).

  `DamageMixin`'s `_heal_target`, `_revive`, `_damage_at_zero_hp`, the two
  death-save buttons and `_give_temp_hp` call them, and keep their log
  lines, conditions and cards. `CardsMixin._char_death_state` is a
  one-line wrapper, because tests call it 26 times.
  - **Tests:** `tests/combat/fight/test_health.py` (8 tests without Qt, expected
    values from the Rules Glossary). The mixins are 68 lines shorter. The
    full suite passes (12,083).

- **R21 (step 5.3, attack rolls' first slice, 2026-11-23).** The battle
  map's questions the rules ask are `Fight` methods:
  - `map_settings` (the painted map with kept walls);
  - `distance_ft`, `sees`, `map_cover` and `covered`;
  - `range_check`, `cover_warning` and `critical_against`.

  Each reads only the fight's state, and each answers "not known" before
  the map is in use (arena plan Decision 29). The window's
  `_attacker_distance_ft`, `_sees`, `_map_cover`, `_covered`,
  `_range_check`, `_cover_warning`, `_critical_against` and `_map_settings`
  are one-line wrappers. They have about 40 callers across the mixins and
  tests, which switch to `self.fight` as their own code moves.
  - **Tests:** 3 more in `tests/combat/fight/test_fight.py`: before the map is in use,
    distances once it is, and Paralyzed's Critical Hit within 5 feet. The
    full suite passes (12,086).

- **R22 (step 5.3, attack rolls' second slice, 2026-11-23).** An attack
  roll's check is `combat/fight/attacks.py`'s `check_attack(fight, target,
  roll, source, notes, ignores_cover)`. It returns an `AttackCheck`: the
  hit (None with no AC), the target as the roll read it, its AC and bonus,
  the Critical Hit, and the notes.
  - **`_resolve_attack_roll` keeps** noting the roll for the players
    (`note_attack_roll` needs `player_view`'s sight, and that module is
    Qt), the log line, using up one-roll badges, and its status text. It's
    9 lines shorter.
  - **Order:** the hit's notes and Critical Hit used to be worked out after
    the noting. They're worked out first now, which gives the same result:
    they read the target's conditions and distance, never what the noting
    writes.
  - **Tests:** `tests/combat/fight/test_attacks.py` (5 tests without Qt:
    equals-AC hits, naturals, no AC, Paralyzed within 5 feet, a miss's
    notes). The full suite passes (12,091).
  - **What's left of the attack path in the window** is how a hit is dealt
    (`_deal_typed_damage`) and its triggers (`_before_hit`,
    `_after_attack`). They go with the triggers' prompts, which ask the GM
    something and so need step 5.4's `Asker`.

- **R23 (step 5.3, conditions' first slice, 2026-11-23).** What gaining or
  losing a condition does to the combatant itself is
  `combat/fight/conditions.py`:
  - `gain_condition`: the grappler named, the condition added once, and
    both sides' statistics (not for a badge beside its conditions). It
    returns whether it's new.
  - `lose_condition`: the condition, its lasting effect, a Dash's movement
    and the grappler removed. It returns a `LostCondition` with the Hit
    Point maximum before, and the linked badges to follow up on.
  - **What stays in the mixin, and why:** the cascades a condition sets
    off (Concentration broken, a Wild Shape form left, grapples ended,
    Dodge lost, Prone after Unconscious, linked badges) each log through
    another mixin. So they stay in `_add_condition_to` and
    `_remove_condition_from` until the log moves. Those two are 28 lines
    shorter.
  - **Tests:** `tests/combat/fight/test_conditions.py` (6 tests without Qt). The
    full suite passes (12,097).
  - **Process note:** a commit run started before the previous one had
    reported found that one's commit unpushed and refused to push. Start
    the next commit run only after the last one has reported.

- **R24 (step 5.3, turns' first slice, 2026-11-23).** The turn order is
  `Fight`'s:
  - questions: `turn_span`, `current_turn_group`, `is_last_turn`,
    `is_first_turn`, `turn_is_dead` and `upcoming_turns(skip_dead)`;
  - moves: `pass_turn()` (True when it starts a round) and
    `step_back(skip_dead)` (True when it went back one).

  `initiative_units`, `unit_label` and the new `start_turn` (a turn's
  actions back, its movement on the map anew) are module functions of
  `fight.py`, and their importers (`player_view`, `turn_panel_mixin`, a
  test) moved with them.
  - **What `TurnsMixin` keeps:** its six queries are one-line wrappers.
    `_pass_turn` and `_step_turn_back` keep the round's log line, the
    round label, and what the turn passing sets off (durations, spells,
    saves, triggers, kept areas, monsters' turns).
  - **Tests:** 7 more in `tests/combat/fight/test_fight.py` (group turns, a new round,
    stepping back over dead turns, upcoming turns, a turn's start). The
    full suite passes (12,104).
- **R25 (step 5.3, casting's first slice, 2026-11-23).** Casting's rules
  are `combat/fight/spells.py`:
  - `spend_slot`: a Pact Magic slot when asked for, or when there's no
    spell slot of that level, plus the statistics. It returns a
    `SpentSlot`, or None when there's none to spend.
  - `count_spell_cast`.
  - `spell_recipients`: SELF lands on the caster, AREA on the targets even
    if there are none, anything else on the targets, and None when one is
    needed and none is picked.
  - `active_spell_record`, the timer kept on the caster.
  - `ticks_now` and `tick`: a spell counts down on the turn it was cast
    on, and by `SECONDS_PER_ROUND` rather than a bare 6.
  - **What `SpellsMixin` keeps:** the log lines, the badge, conditions and
    Concentration a cast gives, and the expiry loop. That loop ends a
    spell's effects as it goes, and that can change other combatants, so
    only the per-entry decisions moved. It's 17 lines shorter.
  - **Tests:** `tests/combat/fight/test_spells.py` (7 tests without Qt). The full
    suite passes (12,111).

- **R26 (step 5.3, summons' first slice, 2026-11-23).** Joining and
  leaving the fight are `Fight` methods, and the questions a fight asks of
  its summons are `combat/fight/summons.py`:
  - **`Fight`:** `place_in_turn_order` (before the first turn that rolled
    lower; a roll not known isn't compared), `place_as_in_turn_order`,
    `follow_owners_in_turn_order`, `move_in_turn_order` (Set
    initiative...) and `remove`. Each keeps whoever's turn it is.
    `INITIATIVE_KEY` moved to `fight.py` with them, and its importers with
    it.
  - **`summons.py`:** `summon_owner`, `owner_summons`, `summon_source`,
    `same_summons`, `room_for`, `already_summoned_options`, and
    `carry_summons_over` (the summons an earlier encounter left out, back
    as they were). `combat/Summons.py` stays where it is: it's the summons
    themselves, and the player log's replay and the tests use it too.
  - **What stays in the window:** the menus, the log lines, rolling a
    summon's initiative (a roll site, `test_roll_sites`), the initiative
    screen's rows, the selection, and ending what a leaving summon
    concentrates on (it logs). `_summon_owner`, `_owner_summons`,
    `_summon_source`, `_already_summoned_options` and `_carry_summons_over`
    are one-line wrappers, because tests and other mixins call them.
    `_same_summons`, `_room_for`, `_place_as_in_turn_order` and
    `_place_in_turn_order` are gone, and so is one stub (210).
  - **Order kept:** `_join_fight` still puts the followers in the turn
    order, then each summon with its own roll, then the followers among
    the characters, so the window's order is what it was.
  - **Tests:** `tests/combat/fight/test_summons.py` (6 tests without Qt, on
    Dessie's and Hanna's sheets) and 8 more in `tests/combat/fight/test_fight.py`.
    `summons_mixin.py` 679 → 520 lines, `turns_mixin.py` 770 → 736. The
    full suite passes (12,125).

- **R27 (step 5.3, Wild Shape, 2026-11-23).** Wild Shape's rules were
  already Qt-free: `combat/WildShape.py` holds the forms, taking one on,
  leaving it and what can be cast in it. So this slice is small:
  - `combat/fight/wild_shape.py`: `wild_shape_uses_left`, and
    `describe_form_badge` (the badge's statistics, in `WILD_SHAPE_COLOR`,
    which moved with it).
  - `combat/fight/conditions.py`: `incapacitates` (from
    `conditions_mixin.py`) and `incapacitated_by`, the condition that
    keeps one from the Bonus Action Wild Shape costs.
  - **What `WildShapeMixin` keeps:** the menu, and the order of what taking
    a form on does (a use, the Bonus Action, leaving the old form, the
    temporary Hit Points, the badge), because each of those logs.
    `_wild_shape_uses_left` is a one-line wrapper (a test calls it).
  - **Not merged:** `combat/lasting_effects/triggers.py` has its own copy of the
    incapacitating conditions. That file is the effects plan's, so it's
    left for step 9a's split of `triggers.py`.
  - **Tests:** `tests/combat/fight/test_wild_shape.py` (4 tests without Qt).
    `wild_shape_mixin.py` 192 → 178 lines. The full suite passes (12,129).

- **R28 (step 5.3, rests, 2026-11-23).** A long rest has no rules to move:
  it's a line in the player log, and the party is replayed from after it
  onto rested sheets. A short rest's are `combat/fight/rests.py`:
  - `regain_feature_uses` (with `SHORT_REST_CADENCES`, which moved with
    it, and the features that get only some uses back) and
    `regain_pact_slots`. Each returns what came back, one entry per use or
    slot, and `rest.py` logs one event for each, as before.
  - `heal_with_hit_dice`: none for the dead, else `health.py`'s
    `regain_hit_points`, which now takes `counted=False`. A short rest is
    outside any fight, and it never counted in the statistics. The
    short-rest window had its own copy of that arithmetic; now there's one.
  - **What stays in the window:** `RestsMixin` (the buttons, the question,
    the player log entry) and `rest.py`'s window, its heal boxes and the
    log lines.
  - **Order:** a downed player's Death Saving Throws are reset before the
    heal's log line now, not after it. The line doesn't read them.
  - **Tests:** `tests/combat/fight/test_rests.py` (6 tests without Qt). `rest.py`
    221 → 200 lines. The full suite passes (12,135).

- **R29 (step 5.3, the log's first slice, 2026-11-23).** What a log has to
  do with the fight is `combat/fight/log.py`:
  - `record_fight`: what an encounter log saves of a fight (the round, the
    turn order by name and whose turn it is, the map, the non-player
    combatants without their `"_"` keys, the players' fight state).
  - `take_combatants_from`: a log's combatants beside the players, older
    logs' keys upgraded, slots by level. `saved_map`,
    `saved_initiative_order` and `continue_fight` (a saved fight continued
    on the turn it stopped at). `slots_by_level` and `SLOT_POOLS` moved
    with them.
  - `replay_player_log` and `apply_replay_action`: the party's state
    replayed from the recorded actions. That needed one change: the
    replay's Bloodied went through `_apply_bloodied_condition` with no
    source, which never logs. That silent half is now `health.py`'s
    `resync_bloodied` (with `bloodied_change`), and
    `_apply_bloodied_condition` calls it when there's no source.
  - **What `LoggingMixin` keeps:** reading and writing the files, the
    party's journal entry, `_log_event` (it reads the views' timer, the
    undo point and the rest being taken), Undo, and the log windows.
    `_apply_replay_action` is a one-line wrapper (9 test uses).
    `_take_combatants_from` and its stub are gone (its two callers in
    `encounters_mixin.py` call the function), and so are
    `_saved_initiative_order` and `_replay_player_log`. 209 stubs.
  - **Why `_log_event` stays for now:** an event's line names whose turn
    it is and whether players may read it, which `Fight` could answer, but
    it also opens the undo point's list of lines and starts the views'
    timer. Moving it waits for step 6's refresh path, which takes the
    timer out, and for `undo.py`, which moves after step 6 too (R17).
  - **Tests:** `tests/combat/fight/test_log.py` (9 tests without Qt).
    `logging_mixin.py` 791 → 518 lines. The full suite passes (12,144).

- **R30 (step 5.4, the Asker's first question, 2026-11-23).** The fight
  asks the GM through an `Asker` (`combat/fight/asker.py`), a Protocol with
  one question so far: `go_ahead_anyway(char, doing, missing)`, "out of
  resources, go ahead anyway?".
  - **`combat/fight/resources.py`:** the checks moved there unchanged from
    `combat/ui/resources.py` (`action_lack`, `feature_uses_left`,
    `feature_lack`, `spell_slot_lack`, `monster_action_lack`,
    `legendary_resistance_lack`), plus `go_ahead_anyway(asker, char,
    doing, lacks)`, which asks only when something is missing. Their
    importers (four mixins, three tests) moved with them.
  - **The window's Asker** is `combat/ui/asker.py`'s
    `WindowAsker`, held as `CombatAppQt.asker`. It asks with the same
    `QMessageBox.question` as before, and a No says why on the status
    line, so the tests' `answer_out_of_resources` still answers it.
    `ResourcesMixin` keeps `_action_lack` (no action economy between
    encounters) and `_go_ahead_anyway`, now a one-line call through the
    Asker.
  - **Tests** answer with `ScriptedAsker`, which takes its answers from a
    list and keeps each question asked. `tests/combat/fight/test_resources.py`
    has 4 tests without Qt. The full suite passes (12,148).

- **R31 (step 5's review so far, 2026-11-23).** The `code-reviewer` checked
  R17-R30 (`git diff 1e01a850..36642fce`) and found no behaviour change in
  the moves. It checked the order arguments of R22, R26 and R28, and that
  no module under `combat/fight`, `combat/lasting_effects` or `combat/arena`
  imports Qt even indirectly. Its findings were all in tests, and are
  fixed:
  - `test_fight_log` asserted that Bloodied ends at 0 Hit Points, which is
    the open DI-007, not the rule ("half its Hit Points or fewer"). The
    test no longer asserts it, and says why.
  - `test_fight_attacks`' "a miss adds no notes of a hit" used a Prone
    target, which a hit gives no notes either, so it couldn't fail. It
    uses a Paralyzed one now.
  - `test_fight_conditions`' "the maximum before" lost Prone, which
    doesn't change the maximum. It loses an Aid badge (+5) now.
  - `test_roll_sites` keys files by their path in each scanned folder,
    and `resources.py` and `asker.py` are in two of them. A new test fails
    when a file with a roll site shares its path with another folder's.

  Two `combat-ui-explore` sweeps (`ashelm_church`, `time_loop_pr_square`)
  found nothing. A probe of summons, Set initiative, a drake vanishing,
  dismissing and Wild Shape, each with Undo and a reopen, found DI-113,
  which is older than step 5.

- **R32 (step 5.4, the Logger, 2026-11-23).** The rules left in the mixins
  (triggers, feature use, a condition's cascades) were each stuck on the
  same thing: they log as they go, and only the window could. So the core
  logs through a `Logger` now (Decision 4):
  - `combat/fight/logger.py`: the `Logger` Protocol (`log(text, *,
    note_turn, character, action, value, public)`, the arguments of
    `_log_event`) and `RecordingLogger`, which keeps each `LoggedLine`.
  - **The window's** is `combat/ui/logger.py`'s `WindowLogger`,
    held as `CombatAppQt.logger`. It calls `_log_event` itself, so each
    line gets whose turn it is, its Undo step and its public flag as
    before, in the same order.
  - **Its first users, spending a resource:** `use_action` and
    `count_feature_use` (`combat/fight/resources.py`) and `use_slot`
    (`combat/fight/spells.py`, `spend_slot` logged). `_add_action_use`
    keeps the phase check, the question, the Opportunity Attack buttons
    a spent Reaction takes away and the card; `_count_feature_use` is a
    one-line call; `_spend_slot` keeps its status line.
  - **Tests:** `tests/combat/fight/test_spending.py` (3 tests without Qt, one of
    them replaying the line it logged). The full suite passes (12,152).
  - **Next:** a hit's triggers. What they apply goes through the Use / Cast
    apply path (`_apply_row`, `_apply_effect_to_targets`), so that path
    moves first, with the Logger and the Asker.

- **R33 (step 5.4, what the players know, 2026-11-23).** The Qt-free half
  of `combat/ui/player_view.py` is `combat/fight/player_knowledge.py`,
  moved unchanged (each definition's AST matches): who players can perceive
  (`_can_be_seen`, `_seen`, `HIDDEN_STATES`, ...), `may_read_log_line`, and
  what the log has shown them of a monster (`note_health`,
  `note_damage_defense`, `note_condition_immunity`, `known_max_hp_text`,
  `known_defense_texts`). `player_view.py` keeps the rows and the window;
  its rows read those through imports (`_seen`, `_HEALTH_WORDS`, ...: the
  private names keep their `_`, as in step 9). The importers (four mixins,
  `arena_view.py`, four tests) moved with them.
  - **Why now:** the rules R22 left in the window note what an attack roll
    or a change of Hit Points showed the players, and that was Qt-module
    code. The rows can't follow yet: they use the More Info dialog's stat
    block helpers (`dialogs_mixin.py`), which step 9b moves.
  - **What's next, and why it's one slice.** Gaining or losing a condition
    sets off ending Concentration (`_end_concentration_spells`, with the
    spells' badges on others), leaving a Wild Shape form, standing up,
    Bloodied, Hit Points held to a lower maximum and healing, and each of
    those gains or loses conditions in turn. They call each other, so they
    move together: `_add_condition_to`, `_remove_condition_from`,
    `_take_dash`, `_stand_up`, `_keep_hit_points_in_maximum`,
    `_apply_bloodied_condition`, `_heal_target`, `_leave_wild_shape`,
    `_end_concentration_spells` and its helpers, `_forget_effect_on`. They
    also redraw cards and set the status line as they go, so the core
    reports those in section 2's `StepResult` (who changed, what to say),
    passed down the cascade and drawn once by the window at the end.
  - **Tests:** the existing ones. The full suite passes (12,152).
  - **Only one question, on purpose.** The trigger pop-up
    (`_ask_triggers`) and the initiative tie-break join the Protocol when
    the code that asks them moves into `combat/fight/`, so nothing is in
    it that no Qt-free code calls. The other yes/no questions (End
    Encounter, Long Rest, the Map Painter's unsaved map) confirm a click
    on the window rather than ask in the middle of a rule, so they stay
    dialogs.

- **R34 (step 5.4, conditions and their cascades, 2026-11-24).** Gaining
  and losing a condition, and everything it sets off, is
  `combat/fight/cascade.py`. It holds functions of a `Step`, which call each
  other as the methods did:
  - `add_condition` / `remove_condition`, `take_dash`, `stand_up` and
    `keep_hit_points_in_maximum`;
  - `apply_bloodied`, `heal_target` and `note_health_change`;
  - `leave_wild_shape` and `spend_action` (the phase check and
    `use_action`);
  - `end_concentration_spells`, `end_linked_effects`,
    `end_spell_effects`, `holder_of`, `relink`, `forget_effect_on` and
    `clear_concentration_if_unused`.

  The 16 window methods of those names are wrappers with the same
  signatures, `@undoable` where they were (Decision 2), and so is
  `_add_action_use`'s spending.
  - **The StepResult** (`combat/fight/step.py`). A `Step` is what an
    operation is given: the `Fight`, the `Logger`, the `Asker` and the
    `StepResult` it fills in. The result holds who changed (each once, by
    identity), the status texts in order, `save` (`_note_health`'s fight
    state), `views` (`_leave_wild_shape`'s `_refresh_views`) and `spent`
    (actions spent, for the Opportunity Attack buttons a spent Reaction
    takes away and the selected card).

    The window's `run_step` (`combat/ui/steps.py`) makes the
    Step, runs the function and draws the result once at the end. Section
    2's sketch had `status: str` and `prompts`; the cascade needed a list
    of statuses, and `save`, `views` and `spent`, and no prompts yet.
  - **Two things the cascade did partway through that aren't drawing:**
    - `_log_event` clears the status line. So a line logged through the
      Step clears the statuses said before it, and the status line ends as
      it did. Standing up with a Speed of 0 warns, then a later line can
      clear the warning.
    - `_leave_wild_shape`'s `_refresh_views` ran `_land_fallers`, which
      logs a fall. A knocked-out Druid aloft fell between "loses Wild
      Shape" and the grapple ending. Its rules are now
      `combat/fight/falling.py`'s `land_fallers`, called at that point, so
      the line stays where it was. `ArenaMixin._land_fallers` calls it too.
  - **Order arguments.**
    - Cards are redrawn at the end instead of partway through.
      `_rebuild_card` writes nothing into any combatant dict: a check
      around it over 1,762 UI tests compared every combatant before and
      after 3,739 rebuilds and found no change.
    - The fight state is saved at the end instead of right after the
      players' notes. Nothing reads the file in between, and every line
      logged in between saved the fight as it was then.
    - `_refresh_views` runs at the end of the wrapper instead of right
      after leaving the form. What runs after that point in the cascade
      (grapples ended, Dodge lost) makes nobody a new faller, and the rest
      of `_refresh_views` only draws. Between encounters it also empties
      `_hit_prompts`, which nothing in the cascade reads.
    - Undo: an inner `@undoable` call used to open a step of its own when
      a non-`@undoable` method ran with none open. Now the core calls the
      core. No GM operation reaches the cascade that way. A probe over
      2,074 UI tests found only tests calling `_remove_from_fight`
      directly, and a static walk of the window's callers found only the
      silent Bloodied resync (no source), which never had a step.
  - **Checked against the code before it:** a scratch script drove 15
    cascades through the window, on both the old code and the new:
    knock-out with Concentration, Wild Shape, a grapple and a fall;
    Prone after Unconscious; standing up; healing at 0; taking the form's
    badge off; leaving with the Bonus Action used; Dash; Aid ending;
    Concentration ended; a spell that ends with its conditions; Bloodied.
    It dumped the log events, the status, every combatant's data, the
    Undo history and the hit prompts after each cascade and after undoing
    everything. The two dumps are identical.
  - **Patched methods:** no test patches a moved method. The only patch
    near the cascade is `_ask_concentration_save`, which damage calls,
    not the cascade.
  - **What stays in the window:** drawing what the result says,
    `_give_badge_modifiers` (it rolls a badge's modifiers, part of the Use
    / Cast apply path), `_start_concentration`, `_tick_active_spells`,
    `_remove_active_spell` and `_assume_wild_shape`. Those log too, and
    move with the apply path and the turns. `_add_action_use` keeps the
    selection, its question and its own phase check. The phase-aware
    `_action_lack` is `combat/fight/resources.py`'s `counted_action_lack`,
    shared by `ResourcesMixin` and the cascade.
  - **Tests:** `tests/combat/fight/test_conditions_cascade.py` (13 tests without
    Qt, expected values from the Rules Glossary and the Druid's Wild
    Shape text). Each guarded line was broken once and its test failed
    (16 breaks). The full suite passes (12,165). `./typecheck.sh Combat`
    reports 0 errors.
    - A `combat-ui-explore` probe on `time_loop_pr_square` covered
      Maggie's Entangle ended by a knock-out, healing her at 0, Wild Shape
      lost to damage, and Hanna's drake grappling and Stunned, each with
      `undo_roundtrip` and `replay_matches`. It found DI-113 (known),
      DI-114 and DI-115, all the same on the code before this slice.
    - An `ashelm_church` sweep found nothing.
  - **Lines:** `conditions_mixin.py` 1,636 → 1,457, `damage_mixin.py`
    1,000 → 952, `spells_mixin.py` 446 → 374, `wild_shape_mixin.py` 178 →
    149, `arena_mixin.py` 2,108 → 2,086. New: `cascade.py` 498, `step.py`
    78, `falling.py` 46, `steps.py` 60.
  - **Review:** the `code-reviewer` found no behaviour change. It checked
    each body against HEAD, the drawing moved to the end, an AST walk of
    every window entry point for Undo, the patched methods, and that no
    module under `combat/fight` imports Qt. Its one note: `_take_dash`,
    `_stand_up`, `_relink` and `_forget_effect_on` have no callers left.
    They stay as wrappers for now (Decision 2), and a later cleanup can
    drop them with their stub.
  - **Next:** the Use / Cast apply path (`_apply_row`,
    `_apply_effect_to_targets`, `_give_badge_modifiers`), then a hit's
    triggers (R32), on the same `Step`.
- **R35 (step 10: 10.0, 10a and 10c's renames, 2026-11-24).** Built with
  Q8, Q9 and Q12's suggestions (none answered yet); Q10 and Q11 weren't
  needed.
  - **10.0, the rule:** three ratchets in `tests/codebase/test_combat_ui_structure.py`,
    each an allowlist that fails on a new entry and on a listed one that's
    clean now. *Loose files:* everything directly in `combat/` besides
    `KEPT_IN_COMBAT` (`Definitions.py`, `CHEATSHEET.md`, the two the
    "Done when" keeps, so the allowlist itself can reach empty).
    *Name clashes:* modules under `combat/` named alike ignoring case and
    `_`, besides `__init__.py` and the files every folder of a kind has by
    design: `campaign.py` and `encounters.py` in a campaign folder, and,
    not in the plan, `monsters.py` and `monsters_homebrew.py` in a
    generated `Monsters/CR_*/` (27 and 10 of them). Those are matched with
    their case, so the campaigns' `Campaign.py` counted as a clash until
    10c lowercased them. An entry lists the clash's modules, so one that
    gains or loses a module fails too. *Tools:* the plan's "nothing outside
    `Tools/` imports `combat.tools`" would have listed the tests of
    hand-run scripts forever (`test_encounter_loading` tests
    `prepare_encounters`, `test_player_log_stats` the statistics report,
    and `balance-monster`'s `check_monster.py` reuses `monster_score`). So
    the rule is that `Tools/` holds no runtime code: only `tests/` and the
    skills' scripts import `combat.tools`, and never a module that other
    code imports. That listed exactly `monster_effect_text`'s importers.
    Each check failed on a planted violation (a loose file, a
    `Fight/definitions.py`, a `Fight/` module importing
    `prepare_encounters`, which also flagged `test_encounter_loading`).
  - **10a:** deleted `combat/player_logs/main_party.json` (nothing reads
    `combat/player_logs/`: the code only ever opens a campaign's own) and
    the three `migrate_monster_*.py` (Q9; `monster_enum_format.py`'s
    docstring named one). Moved `rules.txt` to
    `SourceTexts/RulesDefinitions/rules_definitions.txt`: `SourceTexts/`
    holds only PascalCase folders of snake_case `.txt` files, and
    `RulesGlossary/` is the `rules-glossary` skill's generated tree.
    `FEATURE_GAPS.md` is `Notes/backlog/combat-feature-gaps.md`, unchanged.
    `Tools/monster_effect_text.py` is `Fight/monster_effect_text.py`, its
    importers repointed (`monster_actions.py`, `monster_enum_format.py`,
    8 test files, path text in `MonsterAbilities.py`). Out of `Tools/`,
    `test_text_readers` scans it, so it joined that test's `AUTHORING`
    like `MonsterStatText.py` and `MonsterAbilityText.py`: it reads text
    where content is written and once as an old log loads, never in a
    fight.
  - **10c:** `CombatUIQt/asker.py` → `window_asker.py`,
    `CombatUIQt/resources.py` → `resources_mixin.py`, each campaign's
    `Campaign.py` → `campaign.py` and Curse of the Lich's `Players.py` →
    `players.py` (two `git mv`s each, through a temporary name).
    `ENCOUNTERS.md` has no "add a campaign" section; its file table's
    `Campaign.py` row is the one place it named the file.
  - **Not in the plan:** `CombatUIQt/logger.py` and `Fight/logger.py`
    clash too (R32 made them after step 10 was written). It's on the
    allowlist, and the layout table now has a row for it:
    `window_logger.py`, like `window_asker.py`.
  - **Counts:** loose files in `combat/` besides the two kept 18 → 16;
    name clashes 6 → 3 (`logger`, and `summons` and `wildshape`, which
    10b's merges take); runtime importers of `combat.tools` 9 → 0.
  - **Left for step 8** (prose): `HOWTO.md` (`Campaign.py` in "add a
    campaign", the `combat.tools.monster_effect_text` and
    `migrate_monster_*` command rows), `campaigns/CHEATSHEET.md`
    (`Campaign.py` twice), the `combat-simulator` agent
    (`Campaign.py` twice), `monster-stat-blocks/monster-abilities.md`
    (`python -m combat.tools.monster_effect_text`), and `Notes/`'s
    `explicit-attributes-plan.md` and `discovered-issues.md` (the old
    `Tools/monster_effect_text.py` path).
- **R36 (step 11 added, 2026-11-24).** The user asked for more clean-up
  after step 10's first run. A survey of `combat/` outside `Monsters/` and
  `Tools/` checked the things steps 1 to 10 don't. Its tools were
  pyflakes, a whole-repo name search for each function's callers, an AST
  comparison of function bodies, and counts of broad `except`s, imports
  inside functions, `print`s and TODOs. What it found is step 11 and
  Q13-Q15. It found one bug outside the plan's scope, DI-116 (a script's
  template that git ignores). Not taken up: imports inside functions (9,
  five of them `CharacterContent`'s spell factory or converter, the rest
  `rest`, `triggers`, `monster_effect_text` and `sys`; not checked one by
  one, and `test_layering` already rules out hiding a cycle with
  `TYPE_CHECKING`), TODOs (none), and duplicated code (one pair of 25+
  node bodies, 11c).
- **R37 (step 12 added, 2026-11-24).** The user asked for still more
  file, folder and name clean-up, to follow everything else in the plan.
  A survey of every module's name against its docstring and contents, of
  names shared across `combat/`, `model/` and `tests/` (folding case,
  `_` and a plural `s`), and of the words the UI, code and prose use for
  one thing found what step 12 lists, and Q16-Q19. Not taken up:
  `Arena/arena.py` inside `Arena/` (a package's main class in a module of
  its name is common and clear); `Effects/sight.py` beside
  `Arena/senses.py` (the small shared vocabulary `Arena/` and `Effects/`
  both import; moving it would make the two packages import each other
  more, not less); `Tools/`' subfolders (nine scripts, and their paths are
  in CLAUDE.md, the skills and the permissions); `combat/definitions.py`'s
  case (it mirrors `core/definitions.py`, 53 importers); and the
  `__init__.py` that `combat/`, `Tools/` and `Campaigns/` lack, like every
  top-level package in the repo.
- **R38 (step 10c's last rename, 2026-11-24).** `CombatUIQt/logger.py` is
  `CombatUIQt/window_logger.py` (`git mv`), named for its `WindowLogger`
  like `window_asker.py`. Its one importer (`app.py`) and the three
  comments that named it (`state.py`, `Fight/logger.py`'s docstring,
  `test_roll_sites`' example of two folders sharing a path, which now
  cites R31's `resources.py`) moved with it. `"logger"` is off
  `NAME_CLASHES`, which holds only 10b's `summons` and `wildshape` now
  (6 → 2). No skill, agent or other plan named the file. The
  verification list passes (1,536) and `./typecheck.sh Combat` is clean.
- **R39 (step 9.0, the file-size ratchet, 2026-11-24).** Built with Q6's
  suggestion (1,000 lines; not answered yet). `tests/codebase/test_combat_ui_structure.py`
  has `MAX_FILE_LINES` and `LONG_FILES`, each entry a cap and what happens
  to it, with the long-function rule's three checks (no new one, none
  grows, none listed that's under the limit now) and a fourth that every
  entry says why. It counts the `.py` modules `_combat_files()` counts
  (`Monsters/` and `Tools/` skipped), not the campaigns' JSON logs and
  maps or `monsters_raw.json`, which are data. A planted 1,001-line module
  failed it. Today's nine, measured that day (9a's and 9b's tables had
  older numbers):
  - **To split:** `arena_mixin.py` 2,086, `conditions_mixin.py` 1,457 and
    `turn_panel_mixin.py` 1,190 (9b, after step 7);
    `Fight/effect_options.py` 2,072, `Effects/triggers.py` 1,143 and
    `Effects/modifiers.py` 1,120 (9a); `use_cast/dialog.py` 1,908 and
    `dialogs_mixin.py` 1,380 (9b's early moves: the text helpers and the
    More Info panel; `UseCastDialog` itself stays whole, R12).
  - **Kept whole:** `arena_view.py` 1,005, not in step 9's tables:
    `ArenaView` (685 lines) and the token rows and terrain drawing it
    uses, one job. `state.py` (969, deleted by step 7) and
    `damage_mixin.py` (952) are under the limit.
- **R40 (step 11a, dead code, 2026-11-24).** Each function's callers were
  searched again over the whole repo (`git grep -w`, skills and tests
  included) and each import checked with pyflakes, and the plan's list
  held. Deleted: `get_players_group` (`run_build_groups.py` uses its
  `_not_obmar` sibling), `ConditionsMixin._take_dash` and `_stand_up`,
  `SpellsMixin._relink` and `TurnsMixin._is_last_turn` (`Fight`'s
  `is_last_turn` stays: `pass_turn` uses it). **One more than the plan
  listed:** `SpellsMixin._forget_effect_on`, which R34's review named with
  `_take_dash`, `_stand_up` and `_relink`. 11a left it out because it had
  a `CombatWindowState` stub, but nothing called the stub either, so both
  went (`MAX_WINDOW_STATE_STUBS` 209 → 208). The `cascade` functions the
  wrappers called stay: the cascade calls them itself. Their imports in
  the two mixins went with the wrappers.
  - **Imports:** `first_number` from `player_view.py`, `TRAIT_MOVEMENT`
    and its `noqa` from `Arena/arena.py`, and `conditions_mixin.py`'s
    first `FEATURE` and `SPELL` (from `Effects/active_effects`, line 22).
    The second pair (from `Fight/saves`) is the binding the module used,
    since it came later, so nothing that reads them changed.
  - **The ratchet:** `test_no_unused_imports`, an AST check over
    `_combat_files()`: an imported name the module never reads (string
    annotations count, leniently any string that parses), or a name
    imported twice at module level (imports inside functions, like
    `monster_effect_text`'s two `import sys`, are each their own scope).
    `__init__.py`s are skipped, since a package's imports are its API.
    There's no allowlist: it found exactly pyflakes' four before the
    deletions and none after, and failed on a planted unused import and
    a planted repeat. `conditions_mixin.py`'s `LONG_FILES` cap is 1,445
    (was 1,457).
  - **Tests:** the verification list with the cascade, fight and arena
    tests passes (1,865), and `./typecheck.sh Combat` is clean.
- **R41 (step 11c, one d20 roller, 2026-11-24).** `TurnPanelMixin._roll_d20_for_attack`
  is gone, and `_roll_action` (a monster's attack button) calls
  `Fight/saves.py`'s `_roll_d20`, imported with its `_` as step 9 keeps
  private names. Checked first: the two bodies are the same statements
  (two `random.randint(1, 20)`, then max, min or the first by the mode),
  and every test that fixes the dice patches `random.randint` itself
  (81 of them), which both read, so no patch now misses. None patched
  either roller. `test_roll_sites` lost the helper from `ROLLERS` and its
  own `randint` entry, and `_roll_action`'s entry names `_roll_d20` now.
  `turn_panel_mixin.py` keeps `import random` for the initiative tie-break.
  DI-034 (fixed) names the old roller as where its bug was, and stays as
  written. The verification list with `test_roll_sites` and the attack
  tests passes (1,557), and `./typecheck.sh Combat` is clean.
  `turn_panel_mixin.py`'s `LONG_FILES` cap is 1,184 (was 1,190).
- **R42 (step 11e, `print` to `logging`, 2026-11-24).** The four `print`s
  are `logging.getLogger(__name__)` calls, with the same text:
  `encounters_mixin.py`'s "Set up ..." and "Restarted ..." and
  `logging_mixin.py`'s "Not logged ..." at INFO, "Undid: ..." at DEBUG.
  - **Not in the plan: the terminal.** Nothing in the repo set up
    `logging`, and an unconfigured logger drops INFO and DEBUG, so the GM
    would have stopped seeing these lines. `run_combat_simulator.py` now
    gives the `Combat` logger a stdout handler with the bare message, at
    every level, not passed on to the root logger. So the terminal shows
    exactly what the `print`s showed, on the same stream, while a test
    (which never runs the launcher) reads them with `caplog`.
  - **Checked:** no test, skill or harness read these lines from stdout.
    The only `print`s left in `combat/` outside `Monsters/` and `Tools/`
    are `monster_effect_text.py`'s command line (`main()`, which only its
    `__main__` block calls); `EncounterDifficulty.py`'s are in its
    `__main__` block. The verification list with `test_encounter_loading`
    and `test_log_files` passes (1,585), `./typecheck.sh Combat` is clean,
    and `run_combat_simulator.py --help` runs.
- **R43 (step 11b, code only the tests call, 2026-11-24).** All 14 still
  had no caller outside `tests/` (`git grep -w` over `combat/`, the
  launcher and the skills' scripts). Decided:
  - **Kept, test hooks on a view (9):** `arena_view.py`'s `area_color`,
    `aiming_area`, `area_shown`, `hover_text`, `reach_shown` and
    `cell_center`, and `map_painter.py`'s `block_shown`, `set_object` and
    `pick_choice`. Each reads what the view shows or drives it as a click
    does. Two docstrings changed: `aiming_area`'s says "tests" now, and
    `set_object`'s "(tests, and a preset)" lost the preset, since presets
    fill the tab through `_preset_picked`.
  - **Gone, their tests on the real path (4):**
    - `Arena/speeds.py`'s `speeds_text`: the speed bar builds its rows
      from `speeds` and `hovers` itself, and
      `test_combat_ui_arena_speeds` reads them from the widget, "(hover)"
      included. `test_arena_speeds`' line for it went; the line above
      already asserts `speeds` and `hovers`.
    - `Effects/modifiers.py`'s `resists_all_damage`: what reads a
      Petrified creature's Resistance (`player_knowledge.py`'s
      `note_damage_defense`) asks `resists(char, damage_type)`, which
      `test_combat_modifiers` asserts on the next line.
    - `Fight/saves.py`'s `roll_attack`: the Use / Cast dialog rolls with
      `roll_planned_attack`, which with a bare `RollPlan(mode)` (no
      bonuses, no notes) gives the same roll. Its two tests in
      `test_combat_ui_custom_effect` call that now, and `test_roll_sites`
      lost its `ROLLERS` and `ROLL_SITES` entries. (12a's row for
      `roll_attack` has nothing to move now.)
    - `WildShapeMixin._wild_shape_uses_left`: a one-line wrapper of
      `Fight/wild_shape.py`'s `wild_shape_uses_left`, which the mixin
      itself calls. `test_combat_ui_wild_shape` calls that.
  - **Kept for now, with a reason (1):** `SpellsMixin._apply_cast_spell`.
    The window never calls it (the Use / Cast dialog casts through
    `_apply_effect_to_targets`), but it is how about 30 tests in 13 files
    cast a spell to test what it does (Bless's modifiers, Shield of
    Faith's AC, Concentration, Undo of a cast). Moving them is the bulk
    test migration Q4 rules out, and step 5.4's next slice rebuilds the
    Use / Cast apply path anyway. That slice decides it: either the tests
    cast through the dialog's path, or `_apply_cast_spell` becomes a call
    into the same core function. Its docstring says so.
  - `modifiers.py`'s `LONG_FILES` cap is 1,112 (was 1,120). The
    verification list with `test_roll_sites`, `test_arena_speeds`,
    `test_combat_modifiers`, `test_fight_wild_shape` and
    `test_text_readers` passes (1,736), and `./typecheck.sh Combat` is
    clean.
- **R44 (step 5.4, the Use / Cast apply path's pieces, 2026-11-24).** The
  apply path (`_apply_row` → `_apply_custom_effect` →
  `_apply_effect_to_targets`) reaches about 30 window methods, and most of
  what's still window-side: damage and dropping to 0 (`_deal_damage`,
  `_damage_at_zero_hp`, a summon vanishing), the attack roll's resolution
  and what answers it (`_resolve_attack_roll`, `_before_hit` with its
  trigger pop-up), pushes (`_relocate`, 111 lines), Legendary Resistance
  and the reroll of a failed save. That's more than one reviewable commit,
  so this slice moves the pieces that call each other and nothing outside
  them, as R34 did, and leaves `_apply_effect_to_targets` calling them:
  - **`combat/fight/effects_given.py`** (what an effect gives each target):
    `add_custom_condition`, `give_effect_conditions`,
    `give_effect_condition`, `give_pick_badge`, `track_repeat_save`,
    `describe_effect_condition`, `picked_feature`, `give_badge_modifiers`,
    `regain_feature_uses`, `set_shield`, `with_hit_extras`,
    `hold_concentration`, `hold_with_area`, `link_concentration_on`
    (`_link_concentration`; `active_effects` has a `link_concentration`),
    `area_where` and `log_area_kept` (from `ArenaMixin`), and
    `LONGEST_CONCENTRATION`.
  - **`combat/fight/badge_text.py`** (what a badge's card shows):
    `spell_badge_description` and `spell_badge_color` (from
    `spells_mixin.py`), `FEATURE_BADGE_COLOR`, `feature_uses_text` and
    `feature_condition_tooltip` (from `FeaturesMixin`). The importers
    (`cards_mixin.py`, `spells_mixin.py`, `features_mixin.py`,
    `test_linked_badges`) moved with them.
  - **What using the pick spends:** `effect_lacks`, `use_pick` and
    `spend_monster_action` in `resources.py`; `log_spell_cast` (the cast
    counted and logged) and `spell_called` in `spells.py`;
    `can_cast_or_say` in `wild_shape.py`; `start_concentration` in
    `cascade.py`, beside the concentration it ends.
  - **The window** keeps a wrapper of the same name for each one something
    calls (the rest of the window, or a test: Decision 2), 19 in all, with
    `@undoable` where it was (`_add_custom_condition`). Six that only the
    moved code called went instead: `_link_concentration`,
    `_give_pick_badge`, `_track_repeat_save`, `_describe_effect_condition`,
    `_picked_feature` and `_feature_uses_text`. `source` (the selected
    card, else whose turn it is) is the wrappers' to work out, since the
    core doesn't know the selection; every moved method worked it out the
    same way, and nothing in between changes the selection.
  - **`StepResult.save_begun`:** `_add_custom_condition` saved through
    `_save_fight_state`, which writes only once the log has round events,
    while R34's `save` writes always. So a second flag, and `show_step`
    calls `_save_fight_state` for it.
  - **`spell_called`** is `_spell_named`'s exact-name lookup with one
    module-level cache instead of one per window, as `effect_options`'
    (case-insensitive) `_spell_named` already has. `SpellFactory` builds
    fresh spell objects on each call, so windows now share theirs. No
    test or code changes a spell object, and the one test that patches
    `SpellFactory` never opens a window. `_spell_named` calls it.
  - **Order arguments**, as R34's: cards are redrawn, statuses said and
    the fight state saved at the end of each wrapper call instead of
    partway through it. A status that a later line logged cleared is
    dropped (the `Step` clears it, as `_log_event` cleared the status
    line), and every line logged in between saved the fight as it was
    then. One difference the probe can't see, as it compares log lines
    and statuses, not the file: what changed after `_add_custom_condition`'s
    save with no line logged after it (the effect's origin notes on the
    record, its repeat save, a badge modifier that leaves the Hit Point
    maximum alone) reached the file only with the next line logged. Now
    it's saved at the end of the call. The Use / Cast path saves again at
    its end anyway, so its file is as before; a monster action button's
    rider (`DamageMixin._deal_typed_damage`) doesn't, so a fight reopened
    right after one, before any other line, now has that rider's repeat
    save and origin, where it didn't. Keeping the old timing would mean
    snapshotting the fight partway through a Step. Found by the review.
  - **Undo:** with the core calling the core, `_add_custom_condition` and
    `_add_condition_to` no longer open a step of their own when one of the
    moved methods ran with none open. A probe over 2,190 window tests,
    recording each call of a moved method made in a fight with no step
    open, found only tests calling `_add_custom_condition` (still
    `@undoable`), `_give_effect_condition`, `_give_badge_modifiers` and
    `_start_concentration` directly. None of those tests undoes the call,
    and no GM operation reaches them that way.
  - **Checked against the code before it:** the 67 test files that open a
    window ran on HEAD and on the change with `random` seeded per test, and
    a pytest plugin recorded every `_log_event` and `_show_status` call:
    2,190 passed both times, with identical lines and statuses in every
    test (not even a status that a later line cleared differs). Each moved
    body was compared with its HEAD version after the substitutions above:
    what's left is `source` passed in, the core `add_condition` in place of
    the `_add_condition_to` wrapper, `holder_of` in place of
    `_held_by_effect`, and the by-name lookup inlined.
  - **Tests:** `tests/combat/fight/test_effects_given.py`, 7 tests without Qt
    (Immunity, a condition landing, Aid's +5, Concentration holding what it
    gave and ending on a new one, a Druid's spells in a Beast form, no
    action economy between encounters). `test_roll_sites`' two entries
    follow their functions. The Qt-free `test_fight*` with the structure,
    layering, roll-site and text-reader tests pass (187), and
    `./typecheck.sh Combat` is clean. `combat-ui-explore` sweeps of `ashelm_church`
    and `time_loop_pr_square` (23 Use / Cast applies between them) found
    nothing.
  - **Review:** the `code-reviewer` found no other behaviour change. It
    checked each substitution, that nothing in between changes the
    selection, an AST walk of every window entry point for Undo (each
    chain stops at an `@undoable` method), `spell_called` against the old
    lookup for all 662 spells, the deleted wrappers' callers, and that no
    `combat/fight` module loads Qt. Its other note, a docstring in
    `effect_options.py` naming `_feature_uses_text`, is fixed.
  - **Lines:** `conditions_mixin.py` 1,445 → 1,035, `arena_mixin.py`
    2,086 → 2,072, `turn_panel_mixin.py` 1,184 → 1,168 (their
    `LONG_FILES` caps follow), `spells_mixin.py` 366 → 308,
    `features_mixin.py` 224 → 148. New: `effects_given.py` 548,
    `badge_text.py` 123.
  - **Not done here, and the order of what's left:** the effects plan's
    file references name these as `ConditionsMixin` methods, all still
    true of the wrappers except in its Revisions, which are history; it
    had uncommitted edits by someone else, so it's untouched. Next:
    Temporary Hit Points (`_give_temp_hp`, with `health.py`) and damage
    (`_deal_damage` and what it sets off), then the attack roll's
    resolution and pushes, then `_apply_effect_to_targets` itself. The
    triggers come last: what they apply goes through that function (R32),
    and their pop-up joins the `Asker` with them (R33).
- **R45 (step 5.4, damage, 2026-11-24).** Damage and the triggers are one
  cycle: `_deal_damage` fires the hit's triggers, `_drops_to_instead` asks
  them before any damage is dealt (Relentless Endurance), and a trigger
  applies its row through the Use / Cast apply path, which deals damage. So
  the cycle is cut at its two ends, and everything between moves:
  - **`combat/fight/damage.py`:** `deal_damage` (the hit, falling
    Unconscious, Concentration ending at 0, a summon vanishing),
    `damage_target` (one damage type, logged, Bloodied) and
    `take_damage_at_zero_hp` (failed Death Saving Throws, death, and the
    summons that drop with the dead). It returns a `DamageDealt`: the
    damage taken, whether a Concentration save is owed, and the outcomes
    the hit triggers (`DamageOutcome`, `KnockoutOutcome`,
    `BloodiedOutcome`).
  - **The window's `_deal_damage`** works out, before calling it, the
    target's death state and what it drops to instead of 0 (which asks
    the triggers), and after it, in the old order, draws the result, asks
    the Concentration save, fires each outcome and adds its notes to the
    status line. Those were the last things the old method did. The save
    is asked only without a knockout and a summon vanishes only with one,
    so the two never both happen. Whether the hit left the target Bloodied
    (`BloodiedOutcome`) was judged after the save, which, rolled for a
    monster and lost, can take off a badge's Hit Point maximum and Bloodied
    with it, so it's `damage.py`'s `bloodied_outcomes`, which the window
    calls after the save (the review found this; no content reaches it
    today, as only Aid and Heroes' Feast raise a maximum and neither is
    Concentration). `_ask_concentration_save` stays the
    window's, as `test_combat_damage_rules` patches it on the window.
  - **`combat/fight/summons.py`:** `remove_from_fight` (what it
    concentrated on ends, then it leaves the fight), `vanish_at_zero_hp`
    and `summons_die_with`, with `_ability_name`. `vanish_at_zero_hp` lands
    whoever can't stay aloft at the point where the window's
    `_refresh_views` used to, as R34's `leave_wild_shape` does, so a fall
    line stays where it was. What the window did to its own screens is
    `SummonsMixin._forget_removed` (the initiative row, the selection and
    the targets), which `show_step` runs for each of the `StepResult`'s new
    `removed`, before its new `all_cards` (`_rebuild_cards`) and `turn`
    (`_refresh_turn`).
  - **`effects_given.py`'s `grant_temp_hp`:** `_give_temp_hp`, beside what
    else an effect gives (`health.py` can't hold it: `fight.py` imports
    `health.py`, so a `Step` there would be an import cycle).
  - **The window** keeps `_deal_damage`, `_give_temp_hp`,
    `_remove_from_fight` and `_summons_die_with` as wrappers.
    `_damage_target`, `_damage_at_zero_hp` and `_vanish_at_zero_hp` went:
    only the moved code called them, and no test. `_vanish_at_zero_hp`'s
    `CombatWindowState` stub went with it, and `_forget_removed` has one,
    so the count stays 208.
  - **Order arguments**, as R34's and R44's: the cards, the save and the
    views are drawn at the end of each wrapper instead of partway. After a
    summon vanishes, the core reads nothing the window would have changed
    (the selection, the targets); `_forget_removed` runs before anything
    after the wrapper does. Between `_note_health`'s old save and the end
    of `deal_damage`, every change logs a line, which saves.
  - **Undo:** the probe over 2,190 window tests found only tests calling
    `_deal_damage` and `_remove_from_fight` directly with no step open,
    and none of them undoes.
  - **Checked against the code before it** as in R44: 2,190 window tests on
    HEAD and on the change, `random` seeded per test, every `_log_event`
    and `_show_status` recorded: identical in every test. Each moved
    body's diff with its HEAD version, after the substitutions, is what's
    listed above and nothing else.
  - **Tests:** `tests/combat/fight/test_damage_dealt.py`, 6 tests without Qt (a
    Concentration save owed, a knockout ending Concentration and what it
    triggers, failed Death Saving Throws at 0 Hit Points and two on a
    Critical Hit, a drake vanishing, Temporary Hit Points not stacking, a
    hit leaving the target Bloodied).
    `combat-ui-explore` sweeps of `ashelm_church` and
    `time_loop_pr_square` found nothing.
  - **Review:** the `code-reviewer` found no other behaviour change. It
    checked each body and the wrappers it bypasses, the order of what's
    drawn after a vanish (a probe of a selected drake vanishing and of an
    owner dying with one gave the same selection, targets, cards, status
    and saved file hash on HEAD and on the change), the saved file, an AST
    walk of every caller for Undo, and that no `combat/fight` module loads
    Qt. Three docstrings that named the deleted methods
    (`summons_mixin.py`, `Fight/log.py`, `Fight/stats.py`) are fixed.
  - **Lines:** `damage_mixin.py` 952 → 786, `summons_mixin.py` 520 → 466;
    `Fight/damage.py` 127 → 343, `Fight/summons.py` 196 → 285.
  - **Next:** the attack roll's resolution and what answers it
    (`_resolve_attack_roll`, `_before_attack_roll`, `_before_hit`, with
    the trigger pop-up joining the `Asker`), pushes (`_push_targets`,
    `_relocate`), then `_apply_effect_to_targets` itself, which then lets
    the triggers' rows apply through the core.
- **R46 (step 5.4, moves and pushes, 2026-12-13).** A creature's own walk,
  a teleport, a push or pull from the Use / Cast dialog, a Grappled
  creature dragged along and a grapple pulled past its range are
  `combat/fight/moves.py`, functions of a `Step` as R34's:
  - **Moved from `ArenaMixin`:** `move_combatant` (`_move_combatant`'s
    body), `relocate`, `drag`, `end_stretched_grapples`, `push_targets` and
    `opportunity_attack_reminders`, with the pure helpers only they use
    (`move_line`, `forced_move_line`, `hazards_under`, `_has_trait`,
    `_dashes_text`). `_and` is `utils/wording.py`'s `and_list`, which says
    the same. `MoveKind` moved unchanged from `arena_view.py`, which
    imports it from there; the three tests that import it from
    `arena_view` still do. `test_combat_ui_arena`'s import of `move_line`
    and the Map Painter skill's index entry for `hazards_under` follow it
    (the coordinator widened the scope by exactly these).
  - **The window** keeps `_move_combatant` (`@undoable`, the arena view's
    and many tests' entry) and `_push_targets` (`ConditionsMixin`'s apply
    path and `test_combat_ui_arena_pushes`) as wrappers. `_relocate`,
    `_drag`, `_end_stretched_grapples` and `_opportunity_attack_reminders`
    went: only the moved code called them, and no test. `_area_entered`
    stays the window's, as `_move_area` calls it too.
  - **`StepResult.prompts`:** the turn-column buttons a move came to, in
    order, each an `OpportunityAttack` (or Reactive Strike) or an
    `AreaEntered` (who, which area, `ENTERS` or `MOVED_ONTO`; a new frozen
    record in `step.py`). One ordered list, not two, because a walk that
    drags someone comes to the dragged creature's areas, then the walker's
    Opportunity Attacks, then the walker's areas, and the buttons show in
    that order. `show_step` adds them after the cards and before the
    status, as the old methods did partway: an Opportunity Attack unless
    the same attacker, mover and kind has a button already (compared by
    identity, as the old `id()` keys were), then `_refresh_turn_prompts`
    once; an area's through `_area_entered`, which reads the buttons added
    before it. This is section 2's `prompts`, the first operation that
    needed it.
  - **Stubs:** `show_step` calls `_area_entered`, so it has a
    `CombatWindowState` stub now; `_log_area_kept`'s went, as only
    `ArenaMixin` itself calls it. The count stays 207.
  - **Condition removal:** `end_stretched_grapples` calls `cascade.py`'s
    `remove_condition` where the window's `@undoable`
    `_remove_condition_from` ran its own `run_step`, so Grappled coming off
    is drawn with the rest of the move at the end.
  - **Order arguments**, as R34's, R44's and R45's:
    - Cards are redrawn (the Grappled creature's, from `remove_condition`)
      at the end of the wrapper instead of partway; `_rebuild_card` writes
      nothing into a combatant (R34).
    - The turn-column buttons are added at the end of the wrapper instead
      of as each was found. Nothing in the core reads `_hit_prompts` or
      `_turn_prompts`, and `_refresh_turn_prompts` only draws. Within the
      wrapper they're added in the order found, so `_area_entered`'s check
      for an area button already there sees the Opportunity Attacks before
      it, as it did. Old code redrew the turn column once per batch of
      Opportunity Attacks, even one with nothing new; now once.
    - `_area_entered` reads the fight at the end of the move instead of
      the moment the area was entered. What runs in between is the rest
      of the move, the drag and the grapples ending, which kill nobody,
      change no phase and end no kept area: a spell entry ends with its
      conditions (`forget_effect_on`) only when `ends_with_conditions`,
      which `hold_concentration` never sets on an entry with an area, and
      `clear_concentration_if_unused` then ends only Concentrating.
    - The status line: `_move_combatant`'s joined lines are `say`'d after
      every line is logged, so they're the status, as before. A status
      Grappled coming off could say (none does: no Hit Point maximum,
      Prone or Wild Shape form goes with Grappled) would be cleared by the
      grapple's line right after it, as `_log_event` cleared it.
    - `_refresh_views` runs at the end of the wrapper, as it did
      (`StepResult.views`), after the status.
  - **Undo:** `_move_combatant` stays `@undoable`, and `_push_targets` runs
    inside the Apply's undo step (`_apply_effect_to_targets`). The core
    calling the core `remove_condition` opens no step of its own, as in
    R34: no GM operation reaches the grapple ending without one open.
  - **Checked against the code before it:** the recorded-behaviour check
    of R44 over the 83 window test files (2,476 tests, every `_log_event`
    and `_show_status` call, `random` seeded per test), recorded on HEAD
    6d3b9b7d and on the change: 2,475 passed and 1 xfailed both times, 0
    tests differ of 7,001 calls. Each moved body differs from its HEAD
    version only by the substitutions above: `step.fight` for the window's
    `characters`, `arena_settings`, `_map_settings()` and
    `_current_turn_group()`, `step.log` for `_log_event`, the buttons put
    in the result, and `and_list`.
  - **Tests:** `tests/combat/fight/test_moves.py`, 5 tests without Qt, expected
    values from the Rules Glossary (Grappled's Movable, Grappling's range)
    and the Push mastery: a push stopped by the map's edge, a Huge creature
    too big for a push, a walk dragging a Grappled creature at double cost,
    a grapple ending past its range after a teleport, and a kept area
    walked into. The Qt-free `test_fight*`, layering and structure tests
    pass (172), and `./typecheck.sh Combat` is clean.
  - **Lines:** `arena_mixin.py` 2,072 → 1,660 (its `LONG_FILES` cap
    follows), `arena_view.py` 1,005 → 992 (off `LONG_FILES`),
    `steps.py` 69 → 105, `Fight/step.py` 88 → 107. New: `moves.py` 451.
  - **Not done here:** `Notes/done/combat-arena-plan.md` still names
    `_relocate`, `_opportunity_attack_reminders` and
    `_end_stretched_grapples` as `ArenaMixin`'s; it's another plan's, so
    untouched.
  - **Checked against the code before it** by the main session, as R44's:
    the 83 window test files on HEAD and on the change, `random` seeded per
    test, every `_log_event` and `_show_status` call recorded (2,476 tests,
    7,001 calls): identical in every test.
  - **Review:** the `code-reviewer` found no behaviour change. It compared
    each moved body with HEAD's by AST (only the substitutions above),
    checked that `_area_entered` reading the fight at the end of the move
    sees nothing the rest of the move changes, the de-duplication against
    the old `id()` keys, an AST walk for Undo, the saved file, and that no
    core module loads Qt. Its four small findings are fixed: the three tests
    that imported `MoveKind` from `arena_view.py` import it from
    `moves.py`; `combat/arena/pushes.py`'s docstring and the map-painter
    index point at `relocate`; a split string literal and a plan reference
    in `moves.py`'s docstring are gone. It found DI-159 (a creature dragged
    into a kept area is logged as entering it twice), which HEAD's
    `_relocate` has too, and logged it.
  - **Next:** `_apply_effect_to_targets` itself, with what's left of the
    attack roll's resolution (`_before_attack_roll`, `_before_hit`, the
    trigger pop-up joining the `Asker`; `resolve_attack_roll` and
    `settle_answered_hit` are in `attacks.py` already), then the triggers.
- **R47 (review of the open steps, 2026-12-23).** Checked against the code
  after the folder-structure, naming-convention and test-layout plans
  (2026-12-19/20), which renamed this plan's folders: `Fight/` is
  `combat/fight/`, `CombatUIQt/` is `combat/ui/`, `Effects/` is
  `combat/lasting_effects/`, `Tools/` is `tools/`, `model/content/`'s combat
  modules are `combat_effects/`. The old names in the steps above stand for
  those. Steps 6, 7, 8 and 9 still apply: 29 `refresh` functions in
  `combat/ui`, 19 `*Mixin(CombatWindowState)` classes, and six modules over
  1,000 lines (`use_cast/dialog.py` 1,836, `arena_mixin.py` 1,657,
  `dialogs_mixin.py` 1,370, `combat_effect.py` 1,274, `turn_panel_mixin.py`
  1,149, `modifiers.py` 1,024). Step 10 is done: 10d, the UI's
  subfolders, belongs with step 7 and 9b, which decide what those
  folders hold. Step 12: every module 12a names still exists, as do the
  Use / Cast names (`_show_custom_condition_dialog`, 202 uses; the two
  `test_custom_*` files) and `combat_logs/`, so 12a, 12c, 12d and 12g stand.
  12b's package rename is done (Q17); the `summon_spec.py` target and
  Q18's `encounter_logs/` follow the snake_case convention instead of
  PascalCase; Q19 is settled; 12f's scraper moved to `tools/monsters/`
  in the meantime and keeps its row.
- **R48 (Decision 2 revised, 2026-12-23).** Keeping 215 delegates on
  `CombatAppQt` only so tests keep their names puts test scaffolding in
  production code, which step 11 removes everywhere else ("code only tests
  call"). A test driver (a `CombatAppQt` subclass in `tests/_combat_ui.py`
  holding the delegates) keeps every test use working, and it is a common,
  well-known pattern. Step 7's "Done when" (about 500 lines in `app.py`)
  gets easier, not harder.
- **R49 (step 5.4, the Use / Cast apply path, 2026-12-24).** The first
  step of [combat-simulation-plan.md](combat-simulation-plan.md) (its R2).
  `ConditionsMixin._apply_effect_to_targets` (224 lines) and the window
  methods it called that hold fight logic are Qt-free:
  - **`combat/fight/apply.py`:** `apply_effect(step, effect, targets, *,
    source, caster, saved_targets, hooks) -> EffectApplied | None`, split
    into `_apply_to_target`, `_give_hit_points`, `_roll_attack`,
    `_hit_damage` and `_after_targets`; and `hold_area` with `LONGEST_AREA`
    (from `ArenaMixin._hold_area`). `EffectApplied` is what the window
    draws at the end: each roll's outcome, the attack lines, the push
    lines, and whether a monster's action was used. None: nothing was
    applied.
  - **`combat/fight/paying.py`:** `pay_for_effect` (`_pay_for_effect`)
    and `spend_slot_or_say` (`SpellsMixin._spend_slot`'s body).
  - **`combat/fight/effect_saves.py`:** `save_against_effect`
    (`_roll_effect_save`), `save_damage` (`_save_damage`, now returning a
    `DamageAfterSave` record), and `use_legendary_resistance`
    (`TurnPanelMixin._use_legendary_resistance`'s body).
  - **`combat/fight/apply_hooks.py`:** `ApplyHooks`, a Protocol for what
    still needs the window in the middle of an apply: `summon_from_spell`,
    `before_attack_roll`, `before_hit` (returning a `HitAnswer`),
    `after_attack`, `reroll_failed_save` and `deal_damage`. These aren't
    Asker questions yet: each asks and then applies rows through the
    window's own apply path (`_apply_row`), so they move with the triggers.
    The window's are `combat/ui/window_apply_hooks.py`'s
    `WindowApplyHooks`, which calls the window's methods of those names.
  - **Drawing order:** each hook first shows what the step has collected
    (`Step.take_result`, new), as the old wrappers drew at their own end.
    So the window's methods read the status line, the cards and the turn
    column as they were at that point, and between two hooks the cards,
    statuses and saves are drawn at the next hook instead of after each
    call, as R34 and R44 argued. The end of the Apply (`_show_applied`)
    is drawn in the old order: ½ Saved cleared, the targets' cards, the
    save, the summary, the views, then the status line.
  - **The window** keeps `_apply_effect_to_targets` (19 lines: a Step,
    `apply_effect`, `show_step`, `_show_applied`), `_roll_effect_save`
    (`test_player_server` calls it), `_spend_slot` and
    `_use_legendary_resistance` as wrappers. `_pay_for_effect`,
    `_save_damage`, `_with_hit_extras`, `_set_shield`,
    `_regain_feature_uses`, `_use_pick`, `_hold_concentration`,
    `_hold_with_area`, `ArenaMixin._hold_area` and `_log_area_kept` went:
    only the moved code called them, and no test.
  - **Stubs:** `_start_concentration`, `_resolve_attack_roll`,
    `_push_targets`, `_use_legendary_resistance` and `_hold_area` went
    (only their own mixin calls them now), `_reroll_failed_save` came
    (`WindowApplyHooks` calls it): 207 → 203.
  - **Undo:** the core now calls the core where the window called the
    `@undoable` `_cast_spell_slot_level`, `_add_action_use`,
    `_remove_condition_from` and `_use_legendary_resistance`. The apply
    runs only inside `_apply_custom_effect`'s undo step, so nothing opens
    a step of its own. `test_player_server` calls `_roll_effect_save`
    directly, with no Legendary Resistance to use.
  - **Tests that reached into a moved method:** `test_grapples` and
    `test_pushes` patched the window's `_roll_effect_save` to force a
    save's outcome; they patch `combat.fight.apply.save_against_effect`
    now. `test_roll_sites`' two entries follow their functions
    (`apply.py`'s `_roll_attack`, `effect_saves.py`'s
    `save_against_effect`).
  - **Checked against the code before it:** the recorded-behaviour check
    of R44 over `tests/combat` (4,040 tests, every `_log_event` and
    `_show_status` call, `random` seeded per test), on HEAD 0c11a7f4 and on
    the change: the same tests pass and fail (`test_more_info`'s two,
    DI-195), and 0 tests differ of 5,827 calls but a temp path.
  - **Tests:** `tests/combat/fight/test_apply.py`, 14 tests without Qt,
    expected values from the Rules Glossary (an attack roll equal to the
    AC hits, a natural 20 and 1, a save equal to the DC halves Fireball,
    a failed save's condition, ½ Saved, Legendary Resistance, healing, a
    dead target, a second Action asked about). `./typecheck.sh combat` is
    clean, and `combat-ui-explore` sweeps of `ashelm_church` and
    `time_loop_pr_square` (23 Use / Cast pickers between them) found
    nothing.
  - **Lines:** `conditions_mixin.py` 979 → 651, `arena_mixin.py` 1,657 →
    1,617, `turn_panel_mixin.py` 1,149 → 1,136 (their `LONG_FILES` caps
    follow; `_apply_effect_to_targets` comes off `LONG_FUNCTIONS`),
    `spells_mixin.py` 329 → 322, `state.py` 981 → 961. New: `apply.py`
    413, `effect_saves.py` 107, `paying.py` 63, `apply_hooks.py` 65,
    `window_apply_hooks.py` 60.
  - **Not done here:** `effects_given.py`'s docstring still says the
    effect's damage and rolls are the window's, and `hold_area` belongs
    beside `hold_concentration` there; `texts.py`'s `ignores_cover` and
    the core's `pick is not None and pick.ignores_cover` say the same.
    Those files were outside this slice.
  - **Next:** `_deal_damage` into the core (its `_before_damage`,
    `_drops_to_instead`, `_damage_saves` and the Concentration save), then
    the triggers (`_resolve_attack_triggers`, `_answer_firings`,
    `_use_trigger`, `_before_hit`, `_before_attack_roll`,
    `_reroll_failed_save`), whose pop-up becomes an Asker question, and a
    trigger's row applies through `apply_effect`. Then `ApplyHooks` is
    down to the summon.

- **R50 (step 5.4, damage out of the window, 2026-12-24).** The second
  slice of [combat-simulation-plan.md](combat-simulation-plan.md)'s step 1
  (its R4). `DamageMixin._deal_damage` (52 lines) and what it called that
  holds fight logic are Qt-free:
  - **`combat/fight/damage.py`:** `deal_hit(step, target, parts, source, *,
    check_resistance, halved, critical, hooks, settings) -> int`, with
    `answer_coming_damage` (`_before_damage`) and `drops_to_instead`
    (`_drops_to_instead`, which now calls `drop_firings` itself, so
    `TurnPanelMixin._drop_firings` went). `DamageSettings` holds the four
    Settings that change a hit (`ask_triggers`, `ask_concentration_saves`,
    `monsters_roll_concentration`, `monsters_roll_turn_dice`);
    `window_apply_hooks.py`'s `damage_settings` makes one from the window's.
  - **`combat/fight/concentration_saves.py` (new):**
    `ask_concentration_save` (`_ask_concentration_save`),
    `roll_concentration` and `settle_concentration`. The card's buttons
    still call the window's `_roll_concentration` and
    `_settle_concentration`, now `@undoable` `run_step` wrappers.
  - **`combat/fight/repeat_saves.py`:** `repeat_saves_on_damage`
    (`_damage_saves`).
  - **`combat/fight/step.py`:** a status entry is a `StatusLine` (what
    `say` said, a bare `str` before) or `StatusNotes`, notes added to the
    end of the status line as it stands (the window's `_add_status_notes`,
    which went), and `StepResult.prompts` takes a
    `HitFiring`, a trigger offered as a turn-column button when
    `ask_triggers` is off (it was added to `_hit_prompts` directly).
    `show_step` draws both.
  - **`ApplyHooks`:** `deal_damage` went, as `apply_effect` calls `deal_hit`
    (it takes `settings` too). `use_trigger` and `answer_firings` came: the
    window's `_use_trigger` (a row used by itself) and `_answer_firings`
    (the pop-up), which apply rows through the window's `_apply_row`, so
    they move with the triggers in slice 3.
  - **Review follow-ups (R49):** `ConditionsMixin._roll_effect_save` and
    `ArenaMixin._push_targets` went; `test_player_server` rolls the save
    through `save_against_effect` and `test_pushes` runs `push_targets`.
    `test_apply.py` covers the hook contract: `before_hit` answering a miss
    (no damage, one miss with 0 dealt) or a reduction (Deflect Attacks' 3
    off 7), `after_attack` once per attack with the damage dealt (7, and 3
    for a creature with Resistance), and the Concentration save's DC (10 for
    7 damage, 15 for 30).
  - **Tests that reached into a moved method:** four called
    `_ask_concentration_save` with the monster setting on; they call the
    card's `_roll_concentration` now. `test_combat_damage_rules` patched the
    window's `_ask_concentration_save`; it patches
    `combat.fight.damage.ask_concentration_save`. `test_roll_sites`' entry
    follows `roll_concentration`.
  - **Checked against the code before it:** the recorded-behaviour check
    over `tests/combat` (every `_log_event` and `_show_status` call,
    `random` seeded per test) on HEAD 4428ddb5 and the change: the same
    tests pass and fail (`test_more_info`'s two, DI-195), and 0 of 7,218
    calls differ once `_log_event`'s defaults are bound (the core's Logger
    passes `note_turn`, `public`, `action` and `value` out loud).
  - **Lines:** `_deal_damage` 52 → 28, and with the seven methods it
    called 245 → 45; `damage_mixin.py` 915 → 699, `conditions_mixin.py`
    651 → 640, `arena_mixin.py` 1,617 → 1,608, `turn_panel_mixin.py` 1,136
    → 1,126 (their `LONG_FILES` caps follow), `state.py` 961 → 957, stubs
    203 → 202 (`_drop_firings`). `damage.py` 391 → 608, new
    `concentration_saves.py` 88.
  - **Drawing order:** a hit's result is drawn at the apply's next hook or
    its end, not straight after the damage as `_deal_damage`'s own Step
    was. So when a hit sets off no hook (no source, or no damage taken),
    what it leaves (`leaving_on_own_turn`'s `_advance_turn`, `removed`,
    `prompts`) is drawn after the later targets of the same apply. The
    recorded-behaviour check reaches no such path; nothing found it
    wrong.
  - **Review (code-reviewer):** the moved code matches the old in its
    order, its AUTO/ASK handling and its status line. Fixed here: the
    status entries' two shapes (`StatusLine`), a "still" in `damage.py`'s
    docstring, and two tests left setting `monsters_roll_concentration`
    for a call that ignores it.
  - **Not done here (follow-ups):**
    - No Qt-free test drives `deal_hit`'s `use_trigger` /
      `answer_firings` contract (a row used by itself, one asked, `elif
      asks and not used`, `ask_triggers` off putting the `HitFiring` in
      `prompts`): only the window's tests do (`test_before_damage_triggers`,
      `test_hit_point_triggers`). Slice 3 should add them with scripted
      hooks, e.g. Relentless Endurance's "drop to 1 Hit Point instead".
    - The "notes added to the status line" join is still written out in
      `conditions_mixin.py` and `turn_panel_mixin.py`'s trigger methods;
      they become `add_to_status` as slice 3 moves them.
    - `combat/lasting_effects/damage_firings.py`'s docstring still says
      the window asks its firings (`DamageMixin._deal_damage`); that file
      was outside this slice.
  - **Next:** the triggers (slice 3): `_use_trigger`, `_answer_firings`,
    `_before_hit`, `_before_attack_roll`, `_reroll_failed_save` and
    `_resolve_attack_triggers` become core logic, the pop-up one Asker
    question, and `ApplyHooks` is down to the summon (slice 4).

- **R51 (step 5.4, the triggers' answers out of the window, 2026-12-24).**
  The first part of [combat-simulation-plan.md](combat-simulation-plan.md)'s
  step 1, slice 3 (its R5). What the creatures answer an attack roll, a hit
  or a failed save with is Qt-free, and the trigger pop-up is an Asker
  question:
  - **`combat/fight/trigger_answers.py` (new):** `use_trigger`
    (`TurnPanelMixin._use_trigger`), `answer_firings` (`_answer_firings`),
    `others_near` (`_others_near`), `applies_nothing` (the module's
    `_applies_nothing`), `before_attack_roll`, `before_hit` (returns a
    `HitAnswer`) and `reroll_failed_save`
    (`ConditionsMixin._reroll_failed_save`). `apply_effect`, `deal_hit`
    and `save_against_effect` call them; `save_against_effect` takes `ask`
    (the setting `ask_triggers`).
  - **`Asker.answer_triggers(firings) -> TriggerChoice`:** the pop-up. The
    window's `WindowAsker` answers through `_ask_triggers`, which the tests
    still replace. `ScriptedAsker` uses the rows named in `trigger_uses`,
    each with what was rolled for it at the table (None: rolled here), and
    declines the rest.
  - **`Fight.trigger_uses`:** the once-per-turn rows used
    (`TurnPanelMixin._trigger_uses`), with `triggers_used_this_turn` and
    `note_trigger_used`. Still not undone: undo copies the round and turn,
    not the Fight.
  - **`Step.shows` / `show_so_far()`:** who shows a StepResult partway, and
    what the status line says then (`steps.py`'s `window_step`: show_step,
    then the label). The core calls it before the GM is asked (the cards
    are drawn behind the pop-up, as the hooks' `_show_so_far` drew them)
    and where the window read its label to put it back after the triggers'
    log lines cleared it. With no window it hands nothing over and returns
    the line the step has said since it last logged (`said_line`), so the
    line put back is the same either way. `step.py`'s `status_with` is
    that join, once.
  - **`ApplyHooks`:** `before_attack_roll`, `before_hit`,
    `reroll_failed_save`, `use_trigger` and `answer_firings` went.
    `apply_row` (the window's `_apply_row`, its own Apply) and
    `edit_trigger` (the Use / Cast dialog for a firing) came. Left:
    `summon_from_spell`, `after_attack`, `apply_row`, `edit_trigger`.
  - **The window** keeps `_use_trigger`, `_answer_firings`,
    `_before_attack_roll` and `_before_hit` as wrappers (a window Step,
    `WindowApplyHooks`, `show_step`): its own outcome resolving, the
    attack-roll button and the Damage field call them. Those 200 lines of
    eight methods are 41 of four. Stubs 202 → 200 (four went,
    `_ask_triggers` and `_edit_trigger` came). `turn_panel_mixin.py` 1,126
    → 987 lines, so it comes off `LONG_FILES`; `conditions_mixin.py` 640 →
    595, `state.py` 957 → 946. New: `trigger_answers.py` 267.
  - **Tests:** `test_apply.py`'s hooks apply a row the way a headless caller
    would (`picked_effect`, then `apply_effect`). Its hit-answer tests now
    run real rows through the real path: Clover's Shield turns a 20 against
    AC 18 into a miss (+5, "including against the triggering attack"),
    Kivi's Deflect Attacks takes the 12 rolled at the table (1d10 + 8) off
    20, and a declined Shield leaves the hit. The test imports no Qt.
    A new test checks the windowless status line. `test_player_server`'s save helper
    passes `ask`. `test_roll_sites`' entry follows `reroll_failed_save`.
  - **Checked against the code before it:** the recorded-behaviour check
    over `tests/combat` on HEAD 6f353731 and the change: the same tests
    pass and fail (`test_more_info`'s two, DI-195), and 0 of 7,218 calls
    differ.
  - **Review (code-reviewer):** the move matches the old code. Fixed here:
    the windowless status line (it was "" and lost the line said before),
    `test_apply` loading Qt through `tests._ogre_fight` for one string, a
    Deflect Attacks total 1d10 + 8 can't roll, plan and issue ids in the
    new docstrings, and `ScriptedAsker`'s one switch for every firing.
  - **Left of slice 3:** collecting what an Apply's outcomes trigger and
    asking about it once (`_one_trigger_prompt`, `_after_attack`,
    `_apply_auto_firings_now`, `_hit_firings`, `_badge_trigger_row`,
    `_resolve_attack_triggers`, with the window state `_attack_outcomes` and
    `_auto_fired`), and `apply_row` itself: a core function picking a row
    (`picked_effect`, `effect_lacks`, a row's note, a row that goes on its
    user) and applying it with `apply_effect`, with the window's
    `_show_applied` as what the window draws of it. Then `after_attack` and
    `apply_row` leave `ApplyHooks`. `edit_trigger` stays a hook (it opens a
    dialog), as does the summon (slice 4).
- **R52 (step 5.4, what an Apply's outcomes trigger and a row's apply out of
  the window, 2026-12-24).** The rest of
  [combat-simulation-plan.md](combat-simulation-plan.md)'s step 1, slice 3
  (its R6):
  - **`combat/fight/outcome_triggers.py` (new):** `collect_outcomes`
    (`TurnPanelMixin._one_trigger_prompt`), `after_attack`
    (`_after_attack`, with `_apply_auto_firings_now`),
    `resolve_outcome_triggers` (`_resolve_attack_triggers`), `hit_firings`
    (`_hit_firings`, with `_badge_trigger_row`) and `firing_key`. With
    the setting ask_triggers off, what's offered later goes in
    `StepResult.prompts`, as a hit's damage answers already did.
    `apply_effect` and `deal_hit` call `after_attack` themselves, and it
    shows what the step has so far first, as the hook did.
  - **The collection:** `step.py`'s `OutcomeCollector` (the outcomes
    collected and the AUTO rows applied as they came), which the Step
    carries (`Step.collector`). The window runs one operation as several
    Steps, so it keeps one (`_outcome_collector`, made in `app.py`) and
    `window_step` gives it to each. It replaces the window state
    `_attack_outcomes` and `_auto_fired`. A headless caller gets a fresh one
    per Step.
  - **`apply.py`'s `apply_row`:** picks the row (`picked_effect`, with
    `last_save`, the window's `_custom_save`), checks what its owner is out
    of (`effect_lacks`), carries the row's note, sends a row that goes on
    its user to its user, and applies it with `apply_effect` inside
    `collect_outcomes`. It returns a `RowApplied` (None: not applied).
    `show_applied` leaves the end of an Apply in the StepResult (the
    targets' cards, `save_begun`, the views, the attack and push line), and
    the turn column's result line is `applied_summary`, shown through the
    new `StepResult.summary`. The window's own Apply uses `show_applied`
    too, so `_show_applied`, `_show_effect_summary` and `_effect_lacks`
    went. Its `_apply_row` is a wrapper (a window Step, the core function,
    `show_step`), now `@undoable` itself, since it used to get its undo
    point from `_apply_custom_effect`.
  - **`ApplyHooks.after_attack` went; `apply_row` stays, as a deliberate
    seam.** Using a row applies an effect, and that can trigger rows again:
    `apply.py` → `trigger_answers.py` / `damage.py` / `effect_saves.py` →
    `use_trigger` → a row → `apply_effect`. The modules that use a row sit
    below `apply.py`, and the guidelines rule out a function-level import
    or `TYPE_CHECKING` to break the cycle, so the caller's hooks are where
    the recursion goes back up: the window's hook calls `_apply_row`, and
    the test hooks call `apply_row` directly. A hook now holds no rule. Left
    in `ApplyHooks`: `summon_from_spell` (slice 4), `apply_row` (the seam)
    and `edit_trigger` (the dialog).
  - **`Step.say_now`:** `trigger_answers.py`'s private `_say_now`, now
    shared with `outcome_triggers.py`.
  - **The window:** `_one_trigger_prompt`, `_after_attack` and
    `_resolve_attack_triggers` stay as wrappers (their callers:
    `ConditionsMixin`'s Apply paths, the Damage and Attack roll fields, a
    monster's action button, rolling Initiative). The six methods' 138
    lines are 29 for three. `conditions_mixin.py`'s `_apply_row`,
    `_apply_effect_to_targets`, `_show_applied`, `_effect_lacks` and
    `_show_effect_summary` were 100 lines, now 54 for two.
    `turn_panel_mixin.py` 987 → 859, `conditions_mixin.py` 595 → 544,
    `state.py` 946 → 946, `apply.py` 429 → 561, `step.py` 180 → 209. New:
    `outcome_triggers.py` 199. Stubs stay at 200 (none went: every
    wrapper still has a caller in another mixin).
  - **Tests:** `test_apply.py`'s hooks call the core `apply_row`, and its
    `_apply` collects the outcomes the way the window's Apply does. New:
    Ymira's Maul hitting two creatures in one Apply asks once, with Topple
    offered for both; Thum's two Shortsword attacks in one operation have
    the first's Vex on the Orc before the second roll, which uses it up,
    and only Sneak Attack is asked, once; Osric's Second Wind through
    `apply_row` with the Orc targeted heals Osric by 1d10 + 4, not the Orc,
    and a second use the same turn isn't applied (one Bonus Action a
    turn). The file imports no Qt. `test_speeds.py`: a hit that knocks a
    flying Eagle Prone and pushes it ends the status line on the attack's
    line, after the fall's.
  - **Checked against the code before it:** the recorded-behaviour check
    over `tests/combat` on HEAD 8cfcf2ff and the change. The same tests
    pass and fail (`test_more_info`'s two, DI-195), and 0 of 13,949 calls in
    4,061 tests differ, before and after the review's fix (the four new
    tests run only on the change). The
    probe must merge the controller's and the xdist workers' files per
    test, not `dict.update` them: the controller's outcome-only entries
    overwrite the workers' calls and every test looks the same. The
    `combat-ui-explore` sweeps of `ashelm_church` and `time_loop_pr_square`
    report 0 problems.
  - **Review (code-reviewer):** the reviewer judged the move right and the
    `apply_row` seam sound (the only other way out of the cycle is
    returning the rows to use as data to `apply.py`, which is a redesign).
    Fixed here:
    - An Apply that pushes or uses a monster's action said its attack line
      before `_refresh_views` landed a falling flyer, so the fall's line
      ended up on the status line. At HEAD it was the other way round.
      `show_applied` now shows the step so far once it sets `views`. No
      test had a flyer knocked Prone or pushed, so the recorded check
      couldn't see it; `test_speeds.py` has that test now.
    - "Goes on its user" was written twice. It's now `apply.py`'s
      `goes_on_its_user`, which the window's `_apply_custom_effect` calls
      too.
    - `trigger_answers.py`'s private `_is_dead` and a copy of it are now
      `health.py`'s `is_dead`.
    - The by-name lookup is `Fight.character_named`.
    - `test_apply`'s `_apply` added outcomes an outer collection already
      held.

    Follow-ups:
    - Every caller of `apply_effect` must wrap it in `collect_outcomes`
      itself, or each hit is asked about at once. The window and the tests
      do; the simulator will have to.
    - The three `apply_row` hooks (the window's, the tests', the
      simulator's) have the same body. A core `RowUser` holding
      `last_save` and `settings` would keep them from drifting.
    - `repeat_saves.py:122` could use `Fight.character_named`.
    - A once-per-turn row (Sneak Attack) is offered once per collection,
      for the first creature hit, so the GM can't pick the second one in
      the pop-up. This was already the case before the move (DI-200).
  - **Left of step 1:** slice 4, a spell's summon
    (`SummonsMixin._summon_from_spell`).
- **R53 (step 5.4, a spell's summon out of the window, 2026-12-24).**
  [combat-simulation-plan.md](combat-simulation-plan.md)'s step 1, slice 4
  (its R7), the last of step 1:
  - **`combat/fight/summons.py`:** `summon_from_spell`
    (`SummonsMixin._summon_from_spell`, with `_pick_spell_summon`'s rule:
    the only pick there is, else the GM's), `bring_in` (`_bring_in`, with
    `_join_fight`), `_roll_into_turn_order` (`TurnsMixin`'s) and `Joined`
    (the new summons and their rolls, with the summon line's names and
    initiative text: the mixin's `_names` and `_rolled`). One that's
    replaced or won't be back leaves with `remove_from_fight`, and what that
    leaves is shown at once (`_leave`), as the window's per-removal
    `run_step` did: passing a summon's own turn comes before the new one
    joins. Before the fight, one that rolls its own initiative goes in the
    new `StepResult.initiative_rows`, which `show_step` adds to the
    initiative screen (with `_check_start_button`).
  - **The question:** `Asker.pick_summon(picks)`, asked only when a spell
    has more than one spec or choice. `SummonPick` (spec, choice, label)
    and `summon_label` (the mixin's `_summon_label`) are
    `summoning.py`'s. `WindowAsker` answers with the menu at the mouse that
    was `_pick_spell_summon`, which tests replace through `QMenu.exec`;
    `ScriptedAsker` picks `summon_pick` by label and keeps `asked_summons`.
    None: the status line says "No summon: nothing picked for ...", said
    now (`Step.say_now`) as the window said it.
  - **`apply_effect`** calls `summon_from_spell` once the cast is paid
    for, with `step.show_so_far()` before it (where the hook drew) and
    after it (the views it brings up to date can log a falling flyer,
    which would clear a line said later). `ApplyHooks.summon_from_spell`
    went, from the window's hooks and `test_apply.py`'s too. `ApplyHooks`
    now holds `apply_row` (the seam, R52) and `edit_trigger` (the dialog).
  - **The window:** `SpellsMixin._apply_cast_spell` runs
    `summon_from_spell` with `run_step`. `_summon` runs `bring_in` and the
    summon line (`log_summoned`, which `summon_from_spell` uses too) with
    `run_step` (62 → 52 lines), and `_add_already_summoned` runs `bring_in`
    and logs its own line, as before. The five methods that went (`_summon_from_spell` 37 lines,
    `_pick_spell_summon` 22, `_bring_in` 29, `_join_fight` 29,
    `_roll_into_turn_order` 7) and the three helpers (15) are 139 lines;
    `WindowAsker.pick_summon` is 10. `summons_mixin.py` 551 → 396,
    `turns_mixin.py` 716 → 708, `state.py` 946 → 940, `apply.py` 569 →
    576, `summons.py` 322 → 495, `summoning.py` 625 → 648, `step.py` 209
    → 213. Stubs 200 → 198 (`_summon_from_spell`, `_roll_into_turn_order`).
    `test_roll_sites.py`'s initiative roll entries name `summons.py`.
  - **Tests:** `tests/combat/fight/test_spell_summons.py` (new, no Qt):
    Rowan casts Giant Insect headless, the `ScriptedAsker` picking the
    Wasp; at a level 5 slot it has AC 16 and 40 Hit Points, at level 4 AC
    15 and 30 (the spell's stat block: AC 11 + the spell's level, 30 + 10
    for each level above 4); its turn is the next after Rowan's, with no
    initiative of its own, and it's still Rowan's turn; nothing picked
    brings nothing in, and the level 5 slot stays spent.
  - **Checked against the code before it:** the recorded-behaviour check
    over `tests/combat` on HEAD 9a4e141f and the change: the same tests
    pass and fail (`test_more_info`'s two, DI-195), and 0 of 13,969 calls
    in 4,065 tests differ, before and after the review's fixes. The
    `combat-ui-explore` sweeps of `ashelm_church` and
    `time_loop_pr_square` report 0 problems.
  - **Review (code-reviewer):** it found the order kept (`_leave` shows
    each removal as the per-removal `run_step` did; before the fight, the
    spell path's initiative rows now come after its log line, which
    nothing reads) and the layers clean. Fixed here:
    - `.claude/skills/run-apps/screenshot.py` imported the mixin's
      `_summon_label`; it imports `summoning.py`'s `summon_label` now.
    - The "X summons Y" line was written in the core and in `_summon`;
      both use `log_summoned` now.
    - A choice in parentheses is `utils/wording.py`'s `name_with_note`.
    - The two `pick_summon`s are plain loops, not `next(...)`.

    Follow-ups:
    - A summon spell's creature stays when its spell ends (Concentration
      broken, duration over): nothing reads `SummonLifetime.DURATION`.
      This was already the case before the move (DI-201).
    - No Qt-free test yet covers `bring_in` replacing one that's out, or
      `initiative_rows` before the fight; the window's tests reach both.
- **R54 (step 5.4, R52's follow-ups: one body for using a row, 2026-12-24).**
  - The `apply_row` hook had the same body in the window
    (`ConditionsMixin._apply_row`) and in `test_apply.py`'s
    `_NothingAnswers`, and a simulator would have needed a third. It is
    now `combat/fight/row_user.py`'s `RowUser` (step, settings,
    last_save): `use_row` holds the body (apply.py's `apply_row` with
    `hooks=self`), `apply_row` (the hook) calls it, and `edit_trigger` is
    left abstract for its owner. It's a module of its own, above
    `apply.py`, because `apply.py` is near the 600-line cap and
    `apply_hooks.py` is below it.
  - Why `use_row` and `apply_row` are two methods: the window makes each
    row it uses an undo step of its own, and a probe showed that matters.
    A row used during `_start_combat` (Initiative triggers), which isn't
    `@undoable`, is undoable only through `_apply_row`'s own
    `@undoable`. So `WindowApplyHooks` (now a `RowUser`) overrides
    `apply_row`: it draws so far and goes through `_apply_row`, which
    calls `use_row` on a fresh window step, as before. The fresh step
    shares the window's `OutcomeCollector`, so nothing else changes.
  - `test_apply.py`'s `_NothingAnswers` is a `RowUser` with the window's
    default settings and keeps `rows_used` by extending `apply_row`.
  - `repeat_saves.py`'s `escalate` finds the caster with
    `Fight.character_named`.
  - Checked: recorded calls over `tests/combat` against HEAD: 4,069
    tests, 13,977 calls, 0 differ. `tests/combat` (only the two DI-195
    failures), `tests/codebase`, pyright on `combat`, and both
    `combat-ui-explore` sweeps (0 problems) pass.

    Follow-ups:
    - `ConditionsMixin._apply_row` is called only by `WindowApplyHooks`
      and by tests (12 window-test calls); it stays as the window's undo
      step for a row.
- **R55 (step 5.4, turn passing's duration ticks out of the window,
  2026-12-24).** The simulation plan's R8 surveys turn passing and slices
  it in 7; this is slice 1.
  - What runs out as a turn passes is `combat/fight/durations.py`'s:
    - `tick_feature_timers` was `FeaturesMixin._tick_active_features`;
    - `tick_effect_durations` was `ConditionsMixin._tick_effect_durations`;
    - `tick_spell_timers` was `SpellsMixin._tick_active_spells`.
  - `TurnsMixin._pass_turn` runs each with `run_step` (26 → 28 lines).
    The three window methods (84 lines) and their `CombatWindowState`
    stubs went (`MAX_WINDOW_STATE_STUBS` 198 → 195). `test_lasting.py`
    runs `tick_spell_timers` through `run_step` instead of calling the
    window method.
  - The old ticks ended each effect and spell with a `run_step` of its
    own, drawn at once. So the core calls `step.show_so_far()` after each
    `remove_condition` and `end_spell_effects`, and a test checks that
    order (`test_each_ending_is_shown_before_the_next_is_logged`).
    `clear_concentration_if_unused` logs through the Step.
  - The feature timer's 6 is `SECONDS_PER_ROUND`.
  - Checked: recorded calls over `tests/combat` against HEAD: 4,069
    tests, 13,977 calls, 0 differ; only the new `test_durations.py` tests
    are on one side. `tests/combat` (only the two DI-195 failures),
    `tests/codebase`, pyright on `combat`, and both `combat-ui-explore`
    sweeps (0 problems) pass.

    Follow-ups:
    - A summon spell's creature stays when the spell's timer runs out
      (DI-201); `tick_spell_timers` is where it would end.
    - `CombatWindowState._end_spell_effects` has had no cross-mixin
      caller since before this slice; it can go with the next stub cut.
- **R56 (step 5.4, turn passing's end-of-turn saves out of the window,
  2026-12-24).** The simulation plan's R8, slice 2.
  - `ConditionsMixin._end_of_turn_saves` (31 lines) is
    `combat/fight/repeat_saves.py`'s `end_of_turn_saves(step, char, *,
    monsters_roll, escalating=False)`: the setting
    `monsters_roll_turn_dice` comes in as `monsters_roll` (as
    `repeat_saves_on_damage` takes it), the round and turn come from the
    `Fight`, and the window's `_char_death_state(char) == "dead"` is
    `health.py`'s `is_dead`.
  - What it notes for the turn column is `StepResult.turn_notes`;
    `show_step` adds them to `_turn_start_notes`, so they land where
    they did: after `_start_monster_turn`'s, before `_turn_triggers`'.
  - `TurnsMixin._pass_turn` runs it twice with `run_step` (28 → 35
    lines, Black's line breaks).
  - The window rolled each save in a `run_step` of its own, drawn at
    once, so the core calls `step.show_so_far()` after each roll. A test
    checks that order (`test_each_save_is_shown_before_the_next_is_logged`).
  - Both stubs went: `_end_of_turn_saves`, and R55's
    `_end_spell_effects` (`MAX_WINDOW_STATE_STUBS` 195 → 193).
  - New Qt-free tests: `tests/combat/fight/test_end_of_turn_saves.py`.
  - Checked: recorded calls over `tests/combat` against HEAD: 4,074 /
    4,084 tests, 13,987 calls, 0 differ; only the new tests are on one
    side. `tests/combat` (only the two DI-195 failures),
    `tests/codebase`, pyright on `combat`, and both `combat-ui-explore`
    sweeps (0 problems) pass. The `code-reviewer` found nothing in the
    move. Its one pointer, phase 8's table row for a monster's repeat
    save, now names `end_of_turn_saves`.
- **R57 (step 5.4, turn passing's monster turn start out of the window,
  2026-12-24).** The simulation plan's R8, slice 3.
  - `TurnPanelMixin._start_monster_turn` (32 lines) and
    `_recharge_roll` (9) are `combat/fight/turn_start.py`'s
    `start_monster_turn(step, char, *, monsters_roll)` (37) and
    `_recharge_roll` (10). The setting `monsters_roll_turn_dice`
    comes in as `monsters_roll`, as in R56. The round, the turn and
    the turn group come from the `Fight`. The d6 is `Die.D6`.
  - The window's dead check in `_pass_turn`
    (`_char_death_state(...) != "dead"`) moved inside, as `health.py`'s
    `is_dead`, the way `end_of_turn_saves` has it.
  - Its lines are `StepResult.turn_notes`, and a recharge is logged
    through `step.log`. `TurnsMixin._pass_turn` runs it with
    `run_step` for each member of the new turn group (35 → 34
    lines), so its notes land where they did: before
    `end_of_turn_saves`'.
  - `test_roll_sites.py`'s two entries now name `turn_start.py`. Phase
    8's table row and `settings.py`'s comment name
    `start_monster_turn`.
  - The `_start_monster_turn` stub went (`MAX_WINDOW_STATE_STUBS` 193
    → 192).
  - New Qt-free tests: `tests/combat/fight/test_monster_turn_start.py`.
  - Checked: recorded calls over `tests/combat` against HEAD: 4,084 /
    4,096 tests, 14,007 calls, 0 differ; only the 12 new tests are on
    one side. `tests/combat` (only the two DI-195 failures),
    `tests/codebase`, pyright on `combat` and the new tests, and both
    `combat-ui-explore` sweeps (0 problems) pass. The `code-reviewer`
    found nothing in the move. It pointed at the simulation plan's
    design line naming `_recharge_roll`, which now names
    `turn_start.py`.
- **R58 (step 5.4, turn passing's turn triggers out of the window,
  2026-12-24).** The simulation plan's R8, slice 4.
  - `TurnPanelMixin._turn_triggers` (15 lines),
    `_give_trigger_hit_points` (34) and `ArenaMixin._kept_area_answers`
    (15) are `combat/fight/turn_triggers.py`'s `turn_triggers(step, turn,
    kind, *, monsters_roll)` (24), `_give_hit_points` (36) and
    `_kept_area_answers` (15). The setting `monsters_roll_turn_dice`
    comes in as `monsters_roll`, as in R56. The window's finders
    (`_find_character_by_name`, `_arena_char`) are `Fight.character_named`,
    its map setting `fight.arena_settings`, its dead check `is_dead`.
  - Healing and Temporary Hit Points are `heal_target` and
    `grant_temp_hp` on the same Step; each is followed by
    `step.show_so_far()`, where the window drew it with its own
    `run_step`.
  - The GM's buttons are the new `StepResult.turn_prompts`, which
    `show_step` adds to `_turn_start_prompts` (the kept areas'
    reminders still add theirs there directly, until slice 5). Its
    lines are `StepResult.turn_notes`. `TurnsMixin._pass_turn` runs it
    with `run_step` for the ended turn (AtTurnEnd), then the new one
    (AtTurnStart), in the old order (34 → 40 lines).
  - `test_roll_sites.py`'s entry now names `turn_triggers.py`'s
    `_give_hit_points`; phase 8's table row names `turn_triggers`.
    `test_table_rolls.py` patches `turn_triggers.trigger_option`.
  - The `_turn_triggers` and `_kept_area_answers` stubs went
    (`MAX_WINDOW_STATE_STUBS` 192 → 190); `arena_mixin.py`'s cap
    1608 → 1592.
  - New Qt-free tests: `tests/combat/fight/test_turn_triggers.py`.
  - Checked: recorded calls over `tests/combat` against HEAD: 4,096 /
    4,096 tests, 14,031 calls, 0 differ, none on one side only (the new
    tests came after the recording). `tests/combat` and `tests/codebase`
    (only the two DI-195 failures), pyright on `combat` and the new tests,
    and both `combat-ui-explore` sweeps (0 problems) pass. The
    `code-reviewer` found nothing in the move; its two test points (the
    triggers read off the spells, a docstring's wording) are done.
- **R59 (step 5.4, turn passing's kept areas' reminders out of the
  window, 2026-12-24).** The simulation plan's R8, slice 5.
  - `ArenaMixin._remind_lasting_areas` (52 lines) and
    `_offer_area_prompt` (31) are `combat/fight/area_reminders.py`'s
    `remind_lasting_areas(step, turn, ended, *, offered)` (58) and
    `area_prompt(fight, key, char, when, offered, *, beside)` (28). The
    window's `self.phase`, `_map_settings()` and dead check are
    `fight.phase`, `fight.map_settings()` and `is_dead`; its GM-only
    `_log_event` lines are `step.log(..., public=False)`.
  - `area_prompt` returns the button or None instead of appending to a
    list it's given. `_area_entered` stays window code and calls it
    with `(*prompts, *self._turn_prompts)` as `offered` (17 → 23 lines).
  - The duplicate check ("only once per turn") must see what the old
    one saw: `_turn_start_prompts`, which holds this Next's turn
    triggers and the AreaPrompts of earlier passes of `_advance_turn`'s
    skip-dead loop. A core Step only sees its own `turn_prompts`, so
    `_pass_turn` passes `offered=self._turn_start_prompts`, and the
    check reads `(*offered, *step.result.turn_prompts)`. Slice 6, with
    the loop in the core, collects them there instead.
  - Prompts go to `StepResult.turn_prompts`, widened to
    `list[Firing | AreaPrompt]`; hazard notes to `turn_notes`.
    `_pass_turn` runs it last with `run_step`, after the turn triggers,
    so the notes and prompts stay in the old order (40 → 46 lines).
  - The `_remind_lasting_areas` stub went (`MAX_WINDOW_STATE_STUBS`
    190 → 189; `_offer_area_prompt` had none); `arena_mixin.py`'s cap
    1592 → 1510. `map_tool.py` indexes the two core functions; the map
    painter's hazard test runs `remind_lasting_areas` with `run_step`.
  - New Qt-free tests: `tests/combat/fight/test_area_reminders.py`.
  - Checked: recorded calls over `tests/combat` against HEAD: 4,108 /
    4,117 tests, 14,055 calls, 0 differ; only the new tests on one side.
    `tests/combat` and `tests/codebase` (only the two DI-195 failures),
    pyright on `combat` and the new tests, and both `combat-ui-explore`
    sweeps (0 problems) pass. The `code-reviewer` found nothing in the
    move; of its two test points, `area_prompt`'s own dead and phase
    checks are tested now. The other, one call's duplicate check, only
    fires for a lone creature ending one turn and starting the next, and
    there the check is wrong for an area acting at both (Hunger of
    Hadar): DI-202, kept as it was in this move.
- **R60 (step 5.4, passing the turn itself out of the window,
  2026-12-25).** The simulation plan's R8, slice 6.
  - `TurnsMixin._pass_turn` (46 lines), `_log_turn_start` (11),
    `_turn_is_dead` (3) and `_advance_turn`'s skip-dead loop are
    `combat/fight/turn_passing.py`'s `pass_turn(step, *, monsters_roll,
    offered=())` (53), `log_turn_start(step, *, back=False)` (12) and
    `next_turn(step, *, monsters_roll, skip_dead)` (19). `_advance_turn`
    keeps `@undoable`, the round label, `_refresh_turn`,
    `_on_turn_changed` and the log write, and runs `next_turn` with
    `run_step` (23 → 21 lines); `turns_mixin.py` 738 → 663 lines. The
    turn's lines need whose turn it is: `Fight.current_turn_name` (7) is
    new, and the window's `_current_turn_name` calls it (6 → 3).
  - Each of the window's `run_step` calls is a `step.show_so_far()` after
    its part, so what each part shows stays where it was: a status line a
    cascade says is shown before the next part's log clears it, a save's
    StatusNotes join the line as it stands then, and
    `_rebuild_card(new_active)` is `step.result.change(char)` shown with
    that creature's turn start, before the next one's. Whose turn it is
    is read again at each part, as the window read it.
  - `offered` stays an argument of `remind_lasting_areas`, which the
    window no longer gives. Decided: the Step's `turn_prompts` can't be
    the collection, since a part's `show_so_far` (the duration ticks',
    the saves', the triggers') hands it over midway. So
    `remind_lasting_areas` returns the buttons it offered, and
    `next_turn` gathers them across passes; the check reads what it read
    before. That collection, and the check's `(*offered, *prompts)`, is
    where a fix for DI-202 (a turn's end and the next one's start, one
    Next apart) would go.
  - The round label is set on every Next instead of only on a new round:
    it shows the fight's round either way.
  - `_start_combat` and `_step_turn_back` log the turn's line with
    `run_step(self, log_turn_start, ...)`. The tests that passed one turn
    with `ui._pass_turn()` (`test_summons.py`, `test_arena_ui.py`) run
    `pass_turn` with `run_step`.
  - No `CombatWindowState` stubs went (the three methods had none;
    `MAX_WINDOW_STATE_STUBS` stays 189), and `turns_mixin.py` has no
    `LONG_FILES` cap.
  - New Qt-free tests: `tests/combat/fight/test_turn_passing.py`.
  - Checked: recorded calls over `tests/combat` against HEAD: 4,118 /
    4,130 tests, 14,075 calls, 0 differ; only the new tests on one side.
    `tests/combat` and `tests/codebase` (only the two DI-195 failures),
    pyright on `combat` and the changed tests, and both `combat-ui-explore`
    sweeps (0 problems) pass. The `code-reviewer` found the move right.
    Its one point, that nothing held the ended turn's triggers before the
    starting turn's, is a test now (Spirit Guardians, then Ensnaring
    Strike), which fails with the two swapped. The collection of `offered`
    across passes only matters in DI-202's case, so the probe holds it
    rather than a test that would pin that bug.
- **R61 (step 5.4, rolling Initiative and starting the fight out of the
  window, 2026-12-25).** The simulation plan's R8, slice 7, the last.
  - `TurnsMixin._start_combat` (74 lines → 30) keeps reading the Initiative
    screen (the HP entered for summons, each row's total, 0 for one that
    isn't a number), then runs `combat/fight/initiative.py`'s
    `start_fight(step, rolled, *, ask_ties)` (26) with `run_step`, then
    `_switch_to_combat()`, then the Initiative triggers. `start_fight`
    keeps each total (`INITIATIVE_KEY`), orders the turns
    (`turn_order`, 31), puts players' summons after their owners, sets
    the turn order, turn 0 and `Phase.COMBAT`, and logs the first turn's
    line; it returns False when the GM goes back from the tie-break, and
    the window stays on the Initiative screen. `_initiative_row_units`
    (9 → 3) calls `rolling_turns` (11), which the tests and
    `explore.py` keep reaching through the window.
  - The tie-break is a new `Asker` question, `order_ties(ties)`:
    `fight.py`'s `InitiativeTie` (a total and its units, in the screen's
    order) in, the same ties reordered out, or None to go back. The values
    sit in `fight.py`, beside `initiative_units` and `unit_label`, because
    `asker.py` needs them and `initiative.py` imports `step.py`, which
    imports `asker.py`. `_show_tie_break_dialog` (64) is
    `WindowAsker.order_ties` (59); `ScriptedAsker` answers from
    `tie_order` (labels first, in that order) or `ties_go_back`, and keeps
    `asked_ties`. Nothing is shown before the question: nothing is pending
    then.
  - Decided: rolling belongs in the core, since a simulator rolls
    everyone's Initiative itself. `fight.py`'s `roll_initiative(char)`
    (a d20 plus `initiative_modifier`) is the one roll: the row's Roll,
    `_roll_initiative` (5 → 5) and `summons.py`'s `_roll_into_turn_order`
    call it. `test_roll_sites.py` lists it as a helper and its callers by
    it; `test_initiative_groups.py`'s patch of
    `combat.ui.turns_mixin.random.randint` names `combat.fight.fight`'s
    `random` now, as `turns_mixin.py` no longer imports it.
  - What rolling Initiative triggers stays after the screen switch:
    `initiative_outcomes(fight)` (5) gives the outcomes, and the window
    hands them to `_resolve_attack_triggers` as before. `start_fight`
    doesn't take them on, since the pop-up must come over the combat
    screen, which only the window can switch to.
  - Undo: `_start_combat` isn't `@undoable` and records nothing; unchanged.
  - `turns_mixin.py` 663 → 542 lines, `window_asker.py` 49 → 121. No
    `CombatWindowState` stubs went (`MAX_WINDOW_STATE_STUBS` stays 189),
    and no changed file has a `LONG_FILES` cap.
  - New Qt-free tests: `tests/combat/fight/test_starting_the_fight.py`.
  - Checked: recorded calls over `tests/combat` against HEAD: 4,131 /
    4,143 tests, 14,101 calls, 0 differ; only the new tests on one side.
    `tests/combat` and `tests/codebase` (only the two DI-195 failures),
    pyright on `combat` and the changed tests, and both `combat-ui-explore`
    sweeps (0 problems) pass. The `code-reviewer` found the move right and
    no bugs. From its points: the Dexterity test has a higher total with a
    lower Dexterity, and `ScriptedAsker.asked_ties` keeps one list per
    question, so the tests fail with the sort key's parts swapped or with
    each tie asked on its own (checked on mutants); the Go Back test pins
    the kept totals; `turn_order` and `ScriptedAsker` read as plain loops
    and a sort.
- **R62 (step 5.4, Death Saving Throws out of the window, 2026-12-25).** The
  simulation plan's R16 (its step 3, slice 2a).
  - The card's four buttons (`_apply_failed_death_save`, its Nat 1, Nat 20
    and Save siblings, and `_after_failed_death_save`: 84 lines) are now
    four one-line `@undoable` methods and `_death_save(char, result)` (7),
    which selects the card and runs `combat/fight/death_saves.py`'s
    `apply_death_save(step, char, result)` with `run_step`.
    `apply_death_save` counts the result (`health.py`), logs the same lines
    with the same `Action` values the replay reads, gives a 20's 1 Hit
    Point (`cascade.py`'s `heal_target`), and on the third failure calls
    `end_with_death`: Concentration (`remove_condition`) and
    `summons_die_with`. `take_damage_at_zero_hp` (`damage.py`) calls
    `end_with_death` too, for the same two steps it wrote out. Instant
    Death still ends them its own way (CS-072).
  - New in the core: `DeathSaveResult` (two failures, failure, success,
    regain 1 Hit Point), `death_save_result(d20)` (the 2024 bands; DC 10
    as `DEATH_SAVE_DC`, since `rules/` wasn't in scope) and
    `roll_death_save(step, char)`, which rolls the d20 for a fight with no
    GM. `test_roll_sites.py` lists it, its way to the table the four
    buttons.
  - The redraw is `step.result.change(char)`, shown by `show_step`: the same
    card the old `_refresh_selected_card` and `_rebuild_card` redrew.
  - Undo: unchanged, the four buttons stay `@undoable`.
  - `SummonsMixin._summons_die_with` lost its last caller and went, with
    its `CombatWindowState` stub (`MAX_WINDOW_STATE_STUBS` 189 → 188).
    `damage_mixin.py` 698 → 635 lines.
  - New Qt-free tests: `tests/combat/fight/test_death_saves.py`.
  - Checked: recorded calls over `tests/combat` against HEAD: 4,159 /
    4,174 tests, 14,157 calls, 0 differ; only the 15 new tests on one side.
    `tests/combat` and `tests/codebase` (only the two DI-195 failures),
    pyright on `combat` and the new tests, and both `combat-ui-explore`
    sweeps (0 problems) pass. The `code-reviewer` found the move right and
    no bugs; its two wording points were fixed, and its one risk (Instant
    Death) logged as CS-072.

## Discovered issues

- DI-112: pyright error in `tests/codebase/test_roll_sites.py:135`, which was
  already there (found in step 3c).
- DI-113: a Wild Shape badge's source and caster aren't saved until the
  next logged event, so a fight reopened right after a Wild Shape has
  them as None. It's older than step 5 (the order of `_assume_wild_shape`
  is unchanged since 1e01a850). Found by a `combat-ui-explore` probe in
  step 5's review.
- DI-114: a grappler that leaves the fight (a summon vanishing at 0 HP)
  leaves its target Grappled. Found by step 5.4's cascade probe (R34),
  older than step 5.
- DI-115: a reopened fight gives a creature healed from 0 its conditions
  in another order (Bloodied before Prone). Found by the same probe, older
  than step 5.
- DI-116: `generate_monster_cr_distributions.py` reads a template that
  `.gitignore`'s `*.html` keeps out of git, so a fresh clone can't run it.
  Found by step 11's survey (R36).

## Verification (every step)

- `./run_tests.sh -q tests/test_combat_ui_* tests/combat/fight/picker/test_picker_rows.py
  tests/codebase/test_layering.py tests/codebase/test_combat_ui_structure.py` plus the core
  tests of the area the step moved (`test_active_effects.py`,
  `test_arena_*`, `test_*_triggers.py`, ...).
- At the end of each step (not each commit), the full suite runs once:
  `./run_tests.sh -q`. The list above missed `tests/codebase/test_text_readers.py`,
  which tracks every regex by file. Moving a `re.compile` constant breaks
  it, and it was broken from 3a until step 3's review (R14).
- `./typecheck.sh Combat` is clean.
- Widget dumps (`tests/snapshots/combat_ui_*.json`) unchanged. If one
  changes, read the diff and say why before regenerating.
- Steps 3, 5 and 7: a `combat-ui-explore` sweep reports nothing new, and the
  window is opened once with the `run-apps` skill's screenshot.
- `./format.sh` only on the files the step changed (it reformats the whole
  repo otherwise).
- Step 9's splits: each moved function's AST matches the old one, and no
  test's `monkeypatch` of a moved name now patches a module that no longer
  looks it up.
- Step 10's moves: the same, plus `git grep` for the old module path finds
  nothing outside `Notes/` and the prose step 8 updates, and the commands
  in step 10's "Done when" still run.
- Step 12's renames: as step 10's, except that `git grep` for the old name
  must find nothing outside `Notes/`' Revisions, since step 8's prose pass
  has already run.
