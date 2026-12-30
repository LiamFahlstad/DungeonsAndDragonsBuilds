# Plan: simulate encounters to balance them

Goal: run an encounter of a campaign thousands of times without the window
and say how it goes: how often the party wins, how often it's wiped out,
how often a character dies, how many rounds it takes and how often
characters drop to 0 Hit Points. Then the GM can try variants (fewer
players, one monster fewer, more Hit Points) and pick the one that fits.

It started from a throwaway Monte Carlo of the Krampus fight in "A
Christmas Guest" (2026-12-24). That script hand-copied every number and
rule, which is what this plan avoids: the simulator plays the fight
through the combat engine, so it knows what the engine knows and nothing
else.

## How to use this document

Each step has a row in Status. Update it as the step starts and ends, and
record what changed against the plan in Revisions, and choices in
Decisions. It's a living document, like the other combat plans.

## Status

| Step | What | State |
|---|---|---|
| 1 | The Use / Cast apply path Qt-free (refactor plan step 5.4's next item) | **Done** 2026-12-24 (R2, R4, R5, R6, R7): `combat/fight/apply.py`'s `apply_effect` applies an effect without the window, its damage with `damage.py`'s `deal_hit` (the Concentration save in `concentration_saves.py`), the answers to an attack roll, a hit or a failed save with `trigger_answers.py` (the pop-up is `Asker.answer_triggers`), what its outcomes trigger with `outcome_triggers.py`, a triggered row with `apply_row`, and a spell's summon with `summons.py`'s `summon_from_spell` (the GM's pick is `Asker.pick_summon`) |
| 2 | Turn passing Qt-free: durations, end-of-turn saves, turn triggers, recharges, Initiative | **Done** 2026-12-25 (R8): sliced in 7, all done: the duration ticks are `combat/fight/durations.py`, the end-of-turn saves `repeat_saves.py`'s `end_of_turn_saves` (R9), a monster's turn start `turn_start.py`'s `start_monster_turn` (R10), the turn triggers `turn_triggers.py`'s `turn_triggers` (R11), the kept areas' turn reminders `area_reminders.py`'s `remind_lasting_areas` (R12), passing the turn itself `turn_passing.py`'s `next_turn` (R13), rolling Initiative and starting the fight `initiative.py`'s `start_fight`, its tie-break the `Asker`'s `order_ties` (R14) |
| 3 | The simulator's skeleton and its command | **Done** 2026-12-26 (R15): sliced in 5, all done; slice 1, the setup (`combat/simulation/setup.py`), done 2026-12-25; slice 2, one turn through the core: Death Saving Throws in the core (`combat/fight/death_saves.py`, R16) and the turn (`combat/simulation/turn.py`, R17), done 2026-12-25; slice 3, the first tactic: an attack roll's hit chance with a natural 1 and 20 (`rules/odds.py`, R18) and `combat/simulation/tactics.py`'s `HealThenWeakest` (R19), done 2026-12-25; slice 4, the runner: a move for each creature of a turn (R20) and a player's Concentration save rolled in the core (R21), and `combat/simulation/runner.py`'s `run_batch` and `Report` (R22), done 2026-12-25; slice 5, the command (`tools/simulate_encounter.py`, R23), done 2026-12-26 |
| 4 | Tactics beyond one Action: Bonus Actions, riders, healing, targets | **Done 2026-12-30** (R24): sliced in 5; slice 1, which offered trigger is used (`turn.py`'s `accepts_trigger` and its three `*_TRIGGER_POLICY` texts), done 2026-12-26; before slice 2, the core gives a spell row's slots (R25), melee or ranged on an attack (R26) and whether a creature concentrates (R27); the spending rule counts a spell's slots and skips a concentration spell while its owner concentrates (R28); slice 2, one Bonus Action a turn on a lasting row on its user (`tactics.py`'s `BONUS_ACTION_POLICY`), done 2026-12-28, after the core made a row's counted uses public (R29); batches ten times faster, fights in parallel (R30); slice 3, a damaging Bonus Action after the Action (`DAMAGING_BONUS_ACTION_POLICY`), done 2026-12-29, after the core let a row name the conditions its user must have (R31), and a fight counts the potions used up in it (R32); slice 4, a Bonus Action that heals the dying, then its user (`HEAL_DYING_BONUS_POLICY`, `SELF_HEALING_POLICY`), done 2026-12-30, after the core let a creature spend one slot a turn on spells (R33); slice 5, each side's target policy (`targets.py`'s `TargetPolicy`: weakest, random, threat, hold) and the Resistance potion for what the enemies deal, done 2026-12-30 (R34); monsters finish off the dying, and the defaults are the hardest on the party (R35). Rows aimed at another creature (Hunter's Mark, Bless) wait until a rule needs them |
| 5 | Multiattack as data | **Done 2026-12-30** (R36): `MonsterAbility.attacks` (`AttackSet`), read from the text where stat blocks are written, played by `tactics.py`'s `MULTIATTACK_POLICY`. The window's Multiattack button doesn't use them yet |
| 6 | Where creatures stand (no map, or the encounter's map) | Not started (Q1) |
| 7 | An encounter's own rules (the Krampus darkness phase) | Not started (Q2) |
| 8 | Variants side by side, a skill for balancing with it | Not started |

## Design

The simulator is a second user of `combat/fight/`, beside the window. A GM
picks a row in the Use / Cast picker and the window applies it; the
simulator's tactics pick a row and the same Qt-free code applies it. It
adds only what a GM brings: who does what, and the dice.

What the engine already offers, Qt-free:

- combatants from a character sheet or a stat block
  (`new_combatant.py`), the fight and its turn order (`fight.py`);
- everything a combatant can use, as picker rows (`picker/effect_options.py`),
  monsters' actions included (`monster_actions.py`, `picker/monster_rows.py`);
- a row picked as the effect the dialog applies (`picked.py`'s
  `picked_effect`), and paying for it (`resources.py`'s `use_pick`);
- attack rolls with what conditions and badges do to them
  (`lasting_effects/roll_plans.py`, `attacks.py`), a hit's extra damage
  (`lasting_effects/hits.py`), saves (`saves.py`), damage and what it sets
  off (`damage.py`), health and Death Saving Throws (`health.py`),
  conditions (`cascade.py`);
- a `Step` with a `Logger` and an `Asker`, so the fight can run with a
  silent log and an automatic answerer.

What still lives only in the window, and must move first:

- **Applying an effect to its targets** (`ConditionsMixin._apply_effect_to_targets`,
  223 lines): the costs, then per target the attack roll or save, the
  damage, the conditions, what a hit sets off. Step 1.
- **Passing a turn** (`TurnsMixin._pass_turn`): durations ticking down,
  end-of-turn saves, turn triggers, recharges at a monster's turn start
  (now `combat/fight/turn_start.py`'s), and rolling Initiative. Step 2.

Copying those into the simulator would put the same rules in two places,
and the two would drift. So both move into `combat/fight/` and the window
calls them from there, as the refactor plan's step 5.4 meant to do anyway.

### Layout

- `combat/simulation/`: a layer of its own above `combat/fight/`
  (`tests/codebase/test_layering.py`): setting a fight up from an encounter,
  the tactics, a turn, the runs and their report.
- `tools/simulate_encounter.py`: the command. Only it knows the campaigns
  (`campaigns/` sits above `combat/`), so it finds the encounter and hands
  the simulator an `EncounterSpec` and the party's builders.

```
python -m tools.simulate_encounter --campaign a_christmas_guest \
    --encounter a_christmas_guest_krampus --runs 2000 --seed 1 \
    [--leave-out "PC 5"] [--count "Coal Crow=1"]
```

## Steps

### Step 1: the apply path Qt-free

Move `_apply_effect_to_targets` and the window methods it calls into
`combat/fight/` (a module such as `apply.py`), returning what the window
draws in its `StepResult`. The window's version becomes a call to it, and
then refreshes its views. Questions in the middle (a trigger's pop-up, a
hit's "use Shield?") go through the `Asker`. This is the refactor plan's
5.4: follow its procedure and verification, and record it in both plans.
Behaviour stays as it is: the combat UI tests and the `combat-ui-explore`
sweep pass unchanged.

### Step 2: turn passing Qt-free

The same for `_pass_turn`'s work: `combat/fight/` passes a turn (its
round, the timers, the saves, the triggers, the kept areas' reminders, a
monster's recharges) and rolls Initiative, and the window logs and draws
what it hands back.

### Step 3: the skeleton

- **Setup:** the party's builders (all, or all but those left out) and the
  encounter's monsters (with counts changed), as fresh combatant dicts for
  every run. Characters are built once.
- **A turn:** its actions back; Death Saving Throws for one dying; otherwise
  the tactic picks a row and its targets, and step 1's apply uses it.
- **Tactics (first version):** a dying ally and a healing row: heal them.
  Otherwise the row with the most expected damage against the enemy with
  the fewest Hit Points. Expected damage comes from the row's numbers and
  the target's AC or save, through `rules/odds.py`.
- **The Asker** answers for the tactics: never "go ahead anyway" when
  something has run out, and a trigger as the tactic says.
- **The report:** per variant, wins, wipe-outs, runs where a character
  died, rounds, drops to 0, and what wasn't simulated: each combatant's
  rows the tactics never could use, and the encounter's description, as
  the GM runs that by hand.

Tests: a fight with a fixed seed ends the same way twice; a monster that
can't miss a party that can't hit always wins; a dying character makes
Death Saving Throws and is healed when an ally can.

### Step 4: tactics beyond one Action

Bonus Actions (Healing Word, Rage, Hunter's Mark, Hex), riders that are
badges or hit extras (Sneak Attack, Hunter's Mark), when to spend slots,
and a choice of target policy (the weakest, at random, the biggest threat),
each named in the report.

### Step 5: Multiattack as data

`Multiattack.attacks_text` is free text ("two Rend attacks"), and the
simulator never reads text. Give `Multiattack` the attacks it makes as
fields (name and count), and convert the stat blocks
(`monster-ability-converter`). The window's Multiattack button can use the
same fields.

### Step 6: where creatures stand

See Q1.

### Step 7: an encounter's own rules

See Q2.

### Step 8: variants side by side

One command runs a list of variants (party sizes, monster counts, Hit
Points) and prints one table. A skill says how to balance an encounter
with it, next to `balance-monster`, which scores one stat block.

## Decisions

- **D1: the engine plays the fight.** The simulator never holds a rule of
  its own. When it needs one that lives only in the window, the rule moves
  to `combat/fight/` first (steps 1 and 2).
- **D2: no text read for rules.** What a row does comes from its fields.
  What has only text (a freeform ability, a GM-run phase) isn't
  simulated, and the report says so.
- **D3: reproducible runs.** The engine rolls with the `random` module, so
  `--seed` seeds it: before each fight, with a seed of its own made from
  `--seed` and the fight's number (`runner.py`'s `run_seed`, R30), so a
  batch plays the same in one process or shared among several. A tactic's
  random pick (a target, R34) isn't a die, but uses the same seeded
  `random`.
- **D4: tactics are simple, explicit and named.** No search or learning:
  plain rules a reader can check, each named in the report.

## Open questions

- **Q1: positions.** Without a map, every creature reaches every other one,
  and an area catches one target. Is a front line and a back line enough,
  or should the fight be placed on the encounter's map (`combat/arena/`),
  with tactics that move?
- **Q2: an encounter's own rules.** The Krampus fight's darkness phase (half
  damage and Disadvantage until three lights are lit) is in its
  description only. Should rules like that become data on the
  `EncounterSpec` (phases, with conditions and how they end), or stay with
  the GM and outside the simulation?

## Revisions

- **R1 (2026-12-24).** Plan written after the Krampus Monte Carlo. Steps 1
  and 2 come first because the clean simulator and the refactor plan need
  the same moves.
- **R2 (step 1, first slice, 2026-12-24).** The refactor plan's R49 has the
  details. `apply_effect(step, effect, targets, *, source, caster,
  saved_targets, hooks) -> EffectApplied | None` in `combat/fight/apply.py`
  pays for the effect (`paying.py`), rolls each target's attack or save
  (`effect_saves.py`), and gives its conditions, holds and push. What still
  needs the window goes through `ApplyHooks` (`apply_hooks.py`): the
  triggers before an attack roll, before a hit, after an attack and after a
  failed save, a spell's summon, and `deal_damage`, which is the window's
  `_deal_damage` with its damage triggers and its Concentration save. So a
  simulator could call `apply_effect` today with hooks of its own (as
  `tests/combat/fight/test_apply.py` does), but its `deal_damage` would
  have to call `damage.py`'s `deal_damage` and roll the Concentration save
  itself, which is a rule in two places (D1). Next, in order:
  1. `_deal_damage` into the core (`damage.py` beside `deal_damage`):
     `_before_damage`, `_drops_to_instead`, `_damage_saves` and the
     Concentration save, with only the trigger pop-ups left as hooks. Then
     `ApplyHooks.deal_damage` goes.
  2. The triggers (`TurnPanelMixin`'s `_resolve_attack_triggers`,
     `_answer_firings`, `_use_trigger`, `_before_hit`, `_before_attack_roll`,
     `ConditionsMixin._reroll_failed_save`): which rows fire is the core's,
     and the pop-up becomes one Asker question (`answer_triggers(firings) ->
     TriggerChoice`). A trigger's row applies through `apply_effect`
     itself. Then the other hooks go, but the summon.
  3. A spell's summon (`SummonsMixin._summon_from_spell`): which spec is
     an Asker question, bringing it in a core function.
  4. Follow-ups from the review (2026-12-24): the window's
     `ConditionsMixin._roll_effect_save` and `ArenaMixin._push_targets`
     are left with only tests calling them (`test_player_server.py`,
     `test_pushes.py`): point those tests at `save_against_effect` and
     `push_targets` and delete the wrappers. And `test_apply.py` should
     cover the hook contract a headless caller relies on: `before_hit`
     answering a miss or a `reduction`, and `after_attack` called once per
     attack with the damage dealt.
- **R3 (step 1, review fixes, 2026-12-24).** `ignores_cover` moved from
  `combat/ui/use_cast/texts.py` to `combat/fight/saves.py`, and the core
  calls it instead of writing the rule out twice. `ApplyHooks.deal_damage`
  names its flag `halved` (it was `saved`, which it doesn't mean) and takes
  its flags by keyword.
- **R4 (step 1, second slice, 2026-12-24).** Damage is the core's (the
  refactor plan's R50 has the details). `combat/fight/damage.py`'s
  `deal_hit(step, target, parts, source, *, check_resistance, halved,
  critical, hooks, settings) -> int` is all of one hit: what the target
  answers it with first (`answer_coming_damage`), what it drops to instead
  of 0 (`drops_to_instead`), the damage (`deal_damage`), the Concentration
  save (`combat/fight/concentration_saves.py`), the saves it repeats as it
  takes damage (`repeat_saves.py`'s `repeat_saves_on_damage`) and what it
  triggers. `apply_effect` calls it itself, so `ApplyHooks.deal_damage`
  went; the trigger pop-ups are two new hooks, `use_trigger` and
  `answer_firings`, which slice 3 makes core logic and one Asker question.
  The GM's Settings that change it come in as `DamageSettings` (passed to
  `apply_effect` and `deal_hit`), which a simulator fills in itself
  (monsters roll their own saves). The R2 follow-ups (item 4) are done:
  `_roll_effect_save` and `_push_targets` went, and `test_apply.py` covers
  `before_hit`'s miss and reduction, `after_attack` once per attack with
  the damage dealt, and the Concentration save's DC. Left of step 1: slice
  3 (the triggers) and slice 4 (a spell's summon).
- **R5 (step 1, slice 3's first part, 2026-12-24).** The refactor plan's
  R51 has the details. What the creatures answer an attack roll (Warding
  Flare), a hit (Shield, Deflect Attacks), damage (Stone's Endurance) or a
  failed save (Indomitable) with is `combat/fight/trigger_answers.py`'s,
  and the trigger pop-up is an Asker question, `answer_triggers(firings) ->
  TriggerChoice`. A simulator answers it with an Asker of its own
  (`ScriptedAsker(trigger_uses=...)` uses the rows it names) and gives
  `ApplyHooks.apply_row` as `test_apply.py` does: `picked_effect`, then
  `apply_effect`. Left of slice 3: collecting an Apply's outcomes and
  asking about what they trigger once (`TurnPanelMixin._one_trigger_prompt`
  and `_resolve_attack_triggers`), and `apply_row` as a core function, so
  `after_attack` and `apply_row` leave `ApplyHooks`.
- **R6 (step 1, slice 3's rest, 2026-12-24).** The refactor plan's R52 has
  the details. What an Apply's outcomes trigger is
  `combat/fight/outcome_triggers.py`'s: `collect_outcomes` collects them
  and asks once at its end, `after_attack` applies the AUTO rows as each
  outcome comes, and `resolve_outcome_triggers` does both for a list. The
  collection is `step.py`'s `OutcomeCollector`, carried by the Step.
  `apply.py`'s `apply_row` uses a triggered row as the Use / Cast dialog
  would. `ApplyHooks.after_attack` went, but `apply_row` stays as the hook
  through which a row's use goes back up to `apply.py`. That isn't a rule in
  the hook: the modules that use a row are below `apply.py`, and a cycle
  isn't broken with a function-level import. So a simulator's hooks call
  `apply_row(step, ..., last_save={}, hooks=self, settings=...)`, as
  `test_apply.py`'s `_NothingAnswers` does, and give the summon (slice 4)
  and `edit_trigger`, which a simulator never gets (its Asker edits
  nothing). Left of step 1: slice 4.
- **R7 (step 1, slice 4: a spell's summon, 2026-12-24).** The refactor
  plan's R53 has the details. `combat/fight/summons.py`'s
  `summon_from_spell` brings a summon spell's creature in once the cast is
  paid for, and `apply_effect` calls it itself, so `ApplyHooks` holds only
  `apply_row` (the seam, R6) and `edit_trigger` (the dialog). Which form
  or spec it makes is `Asker.pick_summon`; a simulator's Asker answers it
  (a `ScriptedAsker` takes `summon_pick`, a form's label such as "Summon
  Giant Insect (Wasp)"). `bring_in` puts the creatures in the turn order
  and on the map, and rolls the initiative of one that rolls its own.
  What's left for the window to do is in the StepResult: `all_cards`,
  `turn`, `views`, `removed`, `leaving_on_own_turn` (a replaced summon on
  its own turn) and the new `initiative_rows`. A simulator handles
  `leaving_on_own_turn` as the window does: pass that turn, then
  `Fight.remove`. **Step 1 is done:** the Use / Cast apply path runs
  without the window. Next: step 2, turn passing.
- **R8 (step 2 surveyed and sliced; slice 1, the duration ticks, 2026-12-24).**
  The refactor plan's R55 has slice 1's details. What `_pass_turn` and
  rolling Initiative do, piece by piece (lines in the window at the
  survey; what of it was Qt-free already; what it asks; what it draws):
  - `FeaturesMixin._tick_active_features` (20), `ConditionsMixin.
    _tick_effect_durations` (25), `SpellsMixin._tick_active_spells` (39):
    their rules were core already (`active_effects.tick`, `spells.py`'s
    `ticks_now` and `tick`, `cascade.py`'s `remove_condition`,
    `end_spell_effects` and `clear_concentration_if_unused`). They ask
    nothing and redraw cards.
  - `ConditionsMixin._end_of_turn_saves` (30): `repeat_saves.py`'s
    `roll_repeat`, `reminder` and `escalates` are core. It asks nothing
    itself. It writes the window's `_turn_start_notes`, reads the setting
    `monsters_roll_turn_dice` (`DamageSettings` has it) and keeps the roll
    of a turn passed again in `_repeat_rolls`.
  - `TurnPanelMixin._start_monster_turn` (32) and `_recharge_roll` (9):
    Legendary Actions back and Recharge rolls, a d6 kept per turn in
    `_recharge_rolls`. It asks nothing, logs a recharge, writes
    `_turn_start_notes`, and `test_roll_sites.py` names both.
  - `TurnPanelMixin._turn_triggers` (15), `_give_trigger_hit_points` (34)
    and `ArenaMixin._kept_area_answers` (15): `turn_firings` and
    `trigger_option` are core, and so are healing (`heal_target`) and
    Temporary Hit Points (`grant_temp_hp`). They ask nothing and write
    `_turn_start_prompts` (buttons) and `_turn_start_notes`.
  - `ArenaMixin._remind_lasting_areas` (52) and `_offer_area_prompt`
    (31): the map's questions are `combat/arena/` (Qt-free). They log
    GM-only lines and write prompts and notes. A map painter test and
    `.claude/skills/map-painter/map_tool.py` name it.
  - `TurnsMixin._pass_turn` (26) and `_advance_turn` (23): `Fight.
    pass_turn`, `start_turn` and `turn_is_dead` are core. The round line,
    the skip-dead loop and the turn's first line are window code; the round
    label, `_on_turn_changed` (22) and `_take_turn_reminders` (20) are
    the window's own and stay.
  - Initiative: `_roll_initiative` (5) writes its roll into an input field.
    `_start_combat` (74) reads the initiative screen, asks the tie-break
    dialog (`_show_tie_break_dialog`, 64: a new `Asker` question), places
    summons after their owners, logs, and answers Initiative triggers.

  The slices, in order:
  1. The duration ticks: `combat/fight/durations.py`. **Done.**
  2. End-of-turn saves: `repeat_saves.py`'s `end_of_turn_saves`.
     `StepResult` gets `turn_notes` (what starting the turn did, for the
     turn column) in place of `_turn_start_notes`.
  3. A monster's turn start: Legendary Actions and Recharge rolls, with
     `test_roll_sites.py`'s entries.
  4. Turn triggers (`AtTurnStart` / `AtTurnEnd`) with the Hit Points they
     give and the kept areas that answer them. `StepResult` gets
     `turn_prompts` in place of `_turn_start_prompts`.
  5. The kept areas' turn reminders (`_remind_lasting_areas`, which the
     map_tool script names).
  6. `pass_turn` itself: one core function in `_pass_turn`'s order, plus
     `_advance_turn`'s skip-dead loop and the turn's first line. The window
     keeps the round label, `_on_turn_changed` and the log write.
  7. Initiative: rolling it and starting the fight, with the tie-break as
     an `Asker` question.

  Follow-up for slice 1's code: a summon spell's creature stays when the
  spell's timer runs out (DI-201); `tick_spell_timers` is where it ends.
  Left of step 2: slices 2-7.
- **R9 (step 2, slice 2: the end-of-turn saves, 2026-12-24).** The
  refactor plan's R56 has the details. `repeat_saves.py`'s
  `end_of_turn_saves` makes them; `StepResult.turn_notes` carries the
  turn column's lines, which a simulator can read or drop. It takes
  the setting as `monsters_roll`: a simulator passes True, so every
  save is rolled. Left of step 2: slices 3-7.
- **R10 (step 2, slice 3: a monster's turn start, 2026-12-24).** The
  refactor plan's R57 has the details. `combat/fight/turn_start.py`'s
  `start_monster_turn(step, char, *, monsters_roll)` gives back
  Legendary Action uses and rolls each spent Recharge action, a d6
  kept in `_recharge_rolls`. Its lines go in
  `StepResult.turn_notes`, like slice 2's. A simulator passes
  `monsters_roll=True`, so every recharge is rolled. Left of step 2:
  slices 4-7.
- **R11 (step 2, slice 4: the turn triggers, 2026-12-24).** The
  refactor plan's R58 has the details. `combat/fight/turn_triggers.py`'s
  `turn_triggers(step, turn, kind, *, monsters_roll)` answers the
  AtTurnStart and AtTurnEnd triggers of the badges in the fight: Hit
  Points with nothing to decide (Heroism's) are given and noted in
  `StepResult.turn_notes`; any other trigger is a button for the GM in
  the new `StepResult.turn_prompts`, unless a kept area on the map
  answers it. A simulator passes `monsters_roll=True`, so a monster's
  dice are rolled; a player's dice and a `when` (Spirit Guardians) are
  prompts it has to answer or drop. Left of step 2: slices 5-7.
- **R12 (step 2, slice 5: the kept areas' turn reminders, 2026-12-24).**
  The refactor plan's R59 has the details.
  `combat/fight/area_reminders.py`'s `remind_lasting_areas(step, turn,
  ended, *, offered)` gives whoever starts or ends its turn in a kept
  area (or by a wall's damaging side) a GM-only log line, and an
  AreaPrompt in `StepResult.turn_prompts` when the area acts then; a
  hazard as a turn starts is a line in `turn_notes`. `offered` is what
  this Next has offered already, so an area acts on a creature once per
  turn. A simulator answers or drops these AreaPrompts as it does the
  turn triggers' Firings: where a creature is, it knows, but the area's
  save is the GM's button. Left of step 2: slices 6-7.
- **R13 (step 2, slice 6: passing the turn itself, 2026-12-25).** The
  refactor plan's R60 has the details. `combat/fight/turn_passing.py`'s
  `next_turn(step, *, monsters_roll, skip_dead)` is the GM's Next:
  `pass_turn` once (its round line and every part of slices 1-5, in the
  window's order), again while everyone whose turn it is is dead with
  `skip_dead` (a GM-only line each), then the turn's first line
  (`log_turn_start`). The window keeps the round label, the turn column,
  the log write and the undo step. A simulator calls
  `next_turn(step, monsters_roll=True, skip_dead=True)` on its own Step
  and reads or drops the StepResult's `turn_notes` and `turn_prompts`.
  Left of step 2: slice 7.
- **R14 (step 2, slice 7: rolling Initiative and starting the fight,
  2026-12-25).** The refactor plan's R61 has the details.
  `combat/fight/initiative.py`'s `start_fight(step, rolled, *, ask_ties)`
  is the Start Combat button's work: each turn's total kept, the turn
  order (`turn_order`: highest first, a tie ordered by the GM through the
  new `Asker.order_ties`, or by Dexterity modifier with the setting off),
  players' summons after their owners, the first turn and its line. It
  returns False when the GM goes back from the tie-break. Who rolls is
  `rolling_turns`, the roll `fight.py`'s `roll_initiative`, and what
  rolling triggers `initiative_outcomes`, which the caller hands to
  `resolve_outcome_triggers` once its screen is up. The window keeps the
  input fields, the HP entered for summons, the screen switch and the
  dialog (now `WindowAsker.order_ties`). A simulator rolls
  `roll_initiative(unit[0])` for each of `rolling_turns(fight)`, calls
  `start_fight` on its own Step with an Asker that answers `order_ties`
  (or `ask_ties=False`), then resolves `initiative_outcomes`. Step 2 is
  done.
- **R15 (step 3 surveyed and sliced; slice 1, the setup, 2026-12-25).**
  What each part needs from the core (lines at the survey):
  - Setup: `new_combatant.py`'s `combatant_from_character` (147) and
    `combatant_from_stat_block` (86); the sides' marks, `party_allies.py`'s
    `mark` and `mark_encounter_ally` (56, 66), which `lasting_effects/
    sides.py`'s `on_party_side` reads; who takes part, `config.py`'s
    `split_taking_part` and `resolve_players`. All Qt-free: no gap. A new
    dict per run from characters built once is cheap (about 2 ms for
    Krampus's five players and three monsters), and safe but for one
    table: a character without spellcasting hands out its sheet's own
    slot table (CS-069), so each run's is copied with `replay.py`'s
    `slots_by_level`, as the window's log does. A combatant at max HP 0 when the
    fight starts (a summon its spell gives HP) is in no campaign today
    (all three checked). The window asks the GM for its HP
    (`TurnsMixin._start_combat`, `turns_mixin.py:437`), a number the
    simulator has nowhere to read (D2). The rule "max HP 0 is not set
    yet" is written out three times (CS-068).
  - Starting the fight: `initiative.py`'s `rolling_turns`, `start_fight`
    and `initiative_outcomes`, `fight.py`'s `roll_initiative`. No gap.
  - A turn: the actions back, `fight.py`'s `start_turn` (103); passing
    it, `turn_passing.py`'s `next_turn`; a row, through `effect_options`
    (`picker/effect_options.py:56`), `picked.py`'s `picked_effect` (98)
    and `apply.py`'s `apply_effect` (108) inside `collect_outcomes`.
    **Gap: Death Saving Throws** are only the card's four buttons
    (`DamageMixin._apply_failed_death_save` and its Nat 1, Nat 20 and
    success siblings, `damage_mixin.py:584-666`). The counts are core
    (`health.py`'s `fail_death_save`, `succeed_death_save`); the log
    lines, a 20's 1 Hit Point, and what dying ends (Concentration,
    `summons_die_with`) are the window's. They move into `combat/fight/`
    first, as a function that takes the d20, and the four buttons call
    it.
  - Tactics: `rules/odds.py` has `probability_of_success(dc, die,
    condition, bonus)` and `calculate_average_damage`; a row's numbers
    are its `EffectOption` and `CustomEffect` fields. No gap expected.
    Slice 3 checks `probability_of_success` for an attack roll: its
    `<= 1` case gives 1.0, where a natural 1 always misses.
  - The report: each combatant's `stats` (`stats.py`) and `death_state`.
    No gap expected.

  The slices, in order:
  1. Setup: `combat/simulation/setup.py`. **Done.**
  2. One turn through the core: the Death Saving Throws move above (its
     own commit, with the recorded-calls probe and both sweeps), then a
     turn: the actions back, a dying one's Death Saving Throw, a given
     row applied with its targets, the Asker's answers,
     `StepResult.leaving_on_own_turn`, and the `turn_prompts` dropped
     and counted.
  3. The first tactics, with expected damage from `rules/odds.py`: heal a
     dying ally when a row can, else the most expected damage on the enemy
     with the fewest Hit Points.
  4. The runner and its report: `random` seeded once (D3), each fight to
     its end (one side all down, or a round limit), and what wasn't
     simulated. It refuses a combatant at max HP 0, once CS-068 gives
     that rule one home it can call.
  5. The command, `tools/simulate_encounter.py`.

  Slice 1: a `Lineup` (who is left out, by part of a name as an
  encounter's `players` names them; the monster lines' counts, by line
  name, 0 leaving one out); `set_up(encounter, party, characters,
  lineup)`, which raises `UnknownPlayer` or `ValueError` for a lineup
  that names no one or no line; and `fresh_combatants(setup)`, a run's
  new combatants in the window's order (players, the party's allies, the
  encounter's allies, its monsters), marked for their side, their
  `stats` new. `simulation` is a layer between `fight` and `combat`
  (`test_layering.py`), and `combat/simulation` is in
  `test_combat_ui_structure.py`'s Qt-free folders. Tests:
  `tests/combat/simulation/test_setup.py`. Left of step 3: slices 2-5.

  Checked: `tests/combat` + `tests/codebase` pass but for DI-195's two
  `test_more_info` cases (4201 passed); pyright 0 errors on `combat` and
  `tests/combat/simulation`; importing `combat.simulation` loads no
  PyQt6; `code-reviewer` on the slice's diff: its leak (the slot table)
  fixed and tested, its core-side findings logged (CS-069 to CS-071).
  No window code moved, so no probe or sweep.
- **R16 (step 3, slice 2a: Death Saving Throws into the core,
  2026-12-25).** The refactor plan's R62 has the details.
  `combat/fight/death_saves.py`: `death_save_result(d20)` maps the d20 by
  the 2024 rule (1 two failures, 2-9 a failure, 10-19 a success, 20 one Hit
  Point regained: the Player's Handbook's "Damage and Healing", which the
  Rules Glossary's Death Saving Throw entry points to; the glossary itself
  has no bands); `apply_death_save(step, char, result)` does what the
  card's four buttons did (counted, logged as before, a 20's Hit Point,
  and on the third failure `end_with_death`: Concentration and the
  summons); `roll_death_save(step, char)` rolls the d20 for the simulator,
  which then rolls nothing itself. The buttons call `apply_death_save`.
  Tests: `tests/combat/fight/test_death_saves.py`. Left of step 3: slice
  2b, then 3-5.

  Checked: recorded calls over `tests/combat` against HEAD, 0 differ;
  both sweeps 0 problems; `tests/combat` + `tests/codebase` pass but for
  DI-195's two (4218 passed); pyright 0 errors on `combat` and the new
  tests; `code-reviewer`: no bugs, two wording fixes made, one risk logged
  (CS-072: Instant Death ends summons and Concentration by hand).
- **R17 (step 3, slice 2b: one turn through the core, 2026-12-25).**
  `combat/simulation/turn.py`. A `SimulatedFight` is a Step (a new
  `Fight` of the run's combatants, a `RecordingLogger`, a
  `SimulationAsker`), its `SimulationHooks` and `not_simulated`.
  - The Asker's named policies, as texts for the report: `OUT_OF_POLICY`
    (`go_ahead_anyway` always no, each refusal counted by what it was),
    `TRIGGER_POLICY` (`answer_triggers` declines every firing, counted by
    row: Frenzy, Shield, Uncanny Dodge stay unused until slice 3 says
    when to use them), `SUMMON_POLICY` (`pick_summon` takes the first),
    `TIES_POLICY` (`start_fight(..., ask_ties=False)`: the core's
    Dexterity order, then the listed one; `order_ties` is never asked).
  - `SimulationHooks` is a `RowUser` with the simulator's
    `DamageSettings` (`SETTINGS`: every question asked, the monsters'
    dice rolled here); its `edit_trigger` raises, as nothing opens the
    dialog.
  - `start`: `roll_initiative(unit[0])` for each of `rolling_turns`,
    `start_fight`, then `initiative_outcomes` to `resolve_outcome_triggers`.
  - `take_turn(sim, choose)`: each dying creature in the turn makes its
    Death Saving Throw (`roll_death_save`), then `choose` (a `Choice`, what
    slice 3's tactics are) gives a `RowUse` (user, picker row, targets) or
    None, used if its user is up (so a 20 lets it act), then `pass_turn`
    (`next_turn(step, monsters_roll=True, skip_dead=True)`), unless the
    turn passed already: its creature left on it.
    No `start_turn` call of its own: `next_turn` gives each new turn's
    actions back, and the first turn's are a new combatant's.
  - `use_row`: `picked_effect`, then `apply_effect` inside
    `collect_outcomes`, as the window's Apply, on its user alone for a row
    that goes on its user (`goes_on_its_user`: Second Wind).
  - `settle`, after each of those: `leaving_on_own_turn` passes that turn,
    then `Fight.remove`, as `show_step`, and says so; `prompts` and
    `turn_prompts` are dropped and counted by their type. The rest of
    `show_step` only shows, but for `views` (`_refresh_views` lands
    fallers), which changes nothing without the map's altitudes (Q1).
    `removed` is for slice 3's tactics too, not to target who's gone.
  - Found: the core never rolls a player's Concentration save (only a
    monster's, `concentration_saves.py`); it's owed on the card (DI-203).
    Slice 4 counts the owed ones as not simulated, or the core gains a
    setting for it first.
  - A smoke run of the slice-1 test setup showed the basic stat blocks
    (`Pirate`, `Tiger`, `Priest`) have no attack rows, only Standard
    Actions and spells: slice 3's tactics have nothing to choose for them
    (D2).
  Tests: `tests/combat/simulation/test_turn.py`. Left of step 3: slices
  3-5.

  Checked: `tests/combat` + `tests/codebase` pass but for DI-195's two;
  pyright 0 errors on `combat/simulation` and `tests/combat/simulation`;
  importing `combat.simulation` loads no PyQt6; a smoke run of the slice-1
  setup (3 fights, 60 turns) ran clean. `code-reviewer` found two bugs,
  both fixed and each pinned by a test that fails with it put back: a
  creature leaving on its own turn had the next one's turn passed too
  (`settle` passed it, then `take_turn` again), and a row that goes on its
  user went on the targets. Its test points too: the tie test now ties
  (it failed with the Dexterity tie-break taken out), and the sharing
  test walks two played fights' dicts for shared containers.
- **R18 (step 3, slice 3a: an attack roll's chance to hit, 2026-12-25).**
  `rules/odds.py`'s `probability_of_success` has no natural 1 or 20 (it
  gives 1.0 when only a 1 would miss), which is right for a saving throw
  (the 2024 rules give a save none) but not an attack roll. Beside it:
  `attack_hit_chance(armor_class, bonus, condition)`, clamped to 1/20-19/20
  (a 1 always misses, the Player's Handbook's "Rolling a 1"; a 20 always
  hits, the Rules Glossary's Critical Hit), and
  `critical_hit_chance(condition)`, a 20's chance (39/400 with Advantage).
  The Advantage and Disadvantage formula is one private `_with_condition`
  that `probability_of_success` now calls too, its results unchanged.
  `probability_of_success` itself is left: the sheets' weapon table and the
  window's to-hit table use it, and should move to `attack_hit_chance`
  (DI-205, its own commit with the snapshots). Tests:
  `tests/rules/test_odds.py`.

  Checked: `tests/rules` pass (617, then with slice 3's run); pyright 0
  errors on both files; the golden snapshots unchanged (`test_build_snapshots`,
  319 passed; `snapshot_diff.py`: all 159 builds match); the hit tests fail
  with the clamp taken out (4 of them); `code-reviewer`: no findings in the
  diff, the old tables' missing rule logged (DI-205).
- **R19 (step 3, slice 3b: the first tactic, 2026-12-25).**
  `combat/simulation/tactics.py`'s `HealThenWeakest`, a `Choice` with a
  `name`, its `policies` (`ACTIONS_ONLY_POLICY`, `HEAL_DYING_POLICY`,
  `DAMAGE_POLICY`, `AREA_POLICY`) and `skipped`, a `Counter` of the rows it
  couldn't judge.
  - The creature acting is the first of the turn's group that is up and not
    Incapacitated (`conditions.py`'s `incapacitated_by`) with something to
    do.
  - Its rows (`usable_actions`): its picker rows (`effect_options(actor,
    all_spells=())`, so the All spells list isn't built) that take an Action
    and roll damage or healing, not `is_unavailable`, not going on their
    user, and lacking nothing they spend, as `resources.py`'s `effect_lacks`
    says, asked with a `CustomEffect` of the row's costs alone (slot level,
    action, pick; `picked_effect` would roll the damage). A spell's row
    takes its lowest open slot, so a spent one lacks.
  - A dying ally on the actor's side, the one with the most failed Death
    Saving Throws, gets the row that heals the most on average.
  - Otherwise the enemy with the fewest Hit Points (up, on the other side,
    in `fight.characters`) gets the row with the most expected damage:
    `rolls_at(slot_level)`'s `Dice` averages times `instances_at`; an attack
    by `attack_hit_chance` against `attack_rolls.py`'s `armor_in_use` (no AC:
    a hit, as the core deals it) plus a 20's extra dice
    (`Dice.critical`); a save by `probability_of_success` against
    `saves.py`'s `save_modifier`, half on a success for `half_on_save`. Ties
    go to the first listed. Nothing above 0: None.
  - A damage row with no attack bonus or DC, or a damage type left to choose
    (Divine Spark's harm), is skipped and counted in `skipped` by name: the
    dialog would keep its last numbers or ask, and `picked_effect` refuses
    the second. A spent row (`is_unavailable`) isn't counted: it's out, like
    a spent slot.
  - One target, the chosen creature (Q1); an area catches only it
    (`AREA_POLICY`).
  - Not foreseen, as `DAMAGE_POLICY` says: Advantage and Disadvantage,
    Resistance, Immunity and Vulnerability (the core counts them as it
    applies). Half damage is taken as half the average, not rounded down.
    Toll the Dead's "(hurt target)" row is judged as any other, so a
    Cleric picks it on an unhurt target too.
  - Found:
    - A monster's picker rows carry no `action_cost`, and neither the core
      nor the window spends a monster's Action, Bonus Action or Reaction
      (DI-204). `takes_an_action` reads the stat block's `actions` list to
      tell an Action; once the rows carry their section's cost, it is
      `action_cost` alone and the core spends it.
    - The basic stat blocks (`Pirate`, `Tiger`, `Priest` in
      `combat/encounters/basic_stat_blocks.py`) have no attack rows: this
      tactic has nothing to choose for them (D2). Turning them into data is
      outside the simulator. Over all 569 stat blocks, 23 have no damage
      Action the tactic can use.
    - Flameskull's Magic Missile row is a save with no DC (DI-206), so it's
      skipped.
    - `take_turn` gives a turn one `RowUse`: an initiative group of three
      Goblins makes one attack a turn. Slice 4 asks `choose` once for each
      member (a `Choice` that takes the actor).
    - The same-side test is written in four places (CS-073).
  Tests: `tests/combat/simulation/test_tactics.py`. Left of step 3: slices
  4 and 5.

  Checked: `tests/combat` + `tests/codebase` + `tests/rules` pass but for
  DI-195's two (4854 passed); pyright 0 errors on `combat` and
  `tests/combat/simulation`; importing `combat.simulation.tactics` loads no
  PyQt6; each of the tactic's rules (hit chance, half on a save, fewest Hit
  Points, only the living, heal first, most failures, what a row lacks, the
  skip count, Incapacitated, no AC) fails a test when broken.
  `code-reviewer` found two bugs, both fixed and each pinned by a test that
  fails with it put back: an Incapacitated creature still acted, and an
  attack on a target with no AC was scored as dealing nothing where the
  core deals it. Its other findings: the costs-only `CustomEffect` now
  names `picked_effect` as what it must match, `death_saves_fail` is read
  without a default, and DI-205, DI-206 and CS-073 logged.
- **R20 (step 3, slice 4a: one move for each creature of a turn,
  2026-12-25).** A `Choice` takes the creature it chooses for:
  `Callable[[SimulatedFight, dict], RowUse | None]`. `take_turn` makes the
  turn's Death Saving Throws, then asks `choose` once for each creature of
  the turn's group that is up, in turn order, using and settling each answer
  before the next is asked, and stops when the turn passed already (one of
  them left on it). A group of three Goblins now makes three attacks. A
  creature that left the turn order partway through its group's turn isn't
  asked, and an answer with another creature as its user is a ValueError.
  `HealThenWeakest.__call__(sim, actor)` is what its `choose_for` was, with
  its Incapacitated check first (in the tactic, so a second tactic must
  repeat it; it moves to `take_turn` if one ever leaves it out). Tests:
  `test_turn.py`: the group test (two Goblins' Scimitars, 8 each at the
  highest face), a dying character without a 20 doesn't act, one gone
  mid-turn doesn't act, an answer for another is refused.
  - Found: HEAD's builds' spell swap (`d6e46ba8`) left the combat golden
    files stale, 10 failing (DI-209).
  Left of step 3: the rest of slice 4 and slice 5.

  Checked: `tests/combat` + `tests/codebase`: 4228 passed, 12 failed, DI-195's
  two and DI-209's ten, none importing `combat.simulation`; pyright 0
  errors on `combat` and `tests/combat/simulation`; each new rule (every
  member asked, only the living, only those still in the order, the user
  is the actor) fails its test when broken. `code-reviewer`: the last three
  rules were its findings, now fixed and tested; its Incapacitated-placement
  note kept as above.
- **R21 (step 3, slice 4b: a player's Concentration save rolled in the core,
  2026-12-25).** DI-203: `concentration_saves.py`'s
  `ask_concentration_save` left every player's save owed on the card, so a
  simulated player never lost Concentration. `DamageSettings` gains
  `players_roll_concentration` (default off: the window doesn't pass it, so
  its behaviour is unchanged), and `ask_concentration_save` rolls a
  player's save (`roll_concentration`, as a monster's) when it's on.
  `turn.py`'s `SETTINGS` turns it on, so nothing is owed in a simulated
  fight. A party ally isn't a player and stays on
  `monsters_roll_concentration`. Tests: `test_apply.py` (a 9 loses, a 10
  keeps, against DC 10 for 7 damage; an ally's is still owed),
  `test_turn.py` (a hit concentrating player owes nothing), and
  `test_roll_sites.py`'s note on the roll site. The field's default, which
  the window relies on, is CS-074: the window should pass it once
  `combat/ui/` is in scope. Left of step 3: slice 4c (the runner) and
  slice 5.

  Checked: `tests/combat` + `tests/codebase`: 4234 passed, 12 failed (DI-195's
  two, DI-209's ten, as before); pyright 0 errors on `combat` and the
  changed tests; the player roll, the simulator's setting and the ally's
  path each fail a test when broken. `code-reviewer`: no bugs; its test gap
  (the ally) added, its default note logged (CS-074); its probe of a real
  build (Clover, War Caster) rolled the save with Advantage and owed
  nothing.
- **R22 (step 3, slice 4c: the runner and its report, 2026-12-25).**
  `combat/simulation/runner.py`.
  - `run_batch(setup, runs=, seed=, round_limit=ROUND_LIMIT)` seeds
    `random` once, then plays each run: `play_fight(fresh_combatants(setup),
    round_limit)`, which is `new_fight`, `start`, then `take_turn` with a
    new `HealThenWeakest` until the fight ends. A tactic per run, so every
    count is summed the same way. A run of 0 runs or 0 rounds is a
    ValueError.
  - The end (`Outcome`): checked after `start` and after every turn. A side
    is down when none of its creatures (in `fight.characters`, by
    `on_party_side`) is `ALIVE`; the party's side down is the monsters' win
    even if both are. `ROUND_LIMIT` (20) played: `TIMED_OUT`, neither. A
    fight's `rounds` is the round of its last turn (the pass after a
    round's last turn already counts the next).
  - `Report`, a value for slice 5 to print: `outcomes` (`party_wins`,
    `monster_wins`, `timed_out`, `runs`), `wipe_outs` (every player
    character dead; dying or stable isn't), `deaths` (the runs each player
    character died in, every one a key, so its keys say who the player
    characters are), `drops_to_0` (the core's `times_downed`, by
    combatant, the run's own combatants only: a summon made mid-fight isn't
    counted), `rounds` (`mean_rounds`, `rounds_spread`, the standard
    deviation), `tactic` and `policies` (`turn.py`'s new `ASKER_POLICIES`,
    then the tactic's).
  - `NotSimulated`, summed over runs, each by name: `declined` (the
    Asker's), `refused` (the Asker's), `skipped` (the tactic's), `prompts`
    (the core's GM prompts, by type name), and once, from the setup,
    `nothing_to_use`: the combatants with no damaging Action the tactic can
    use (`tactics.py`'s new `has_damage_action`). Concentration is no
    longer owed (R21), so there is nothing to count for it.
  - Max HP 0 (a summon whose Hit Points the spell sets) isn't refused: the
    rule has no single home to call yet (CS-068), and no campaign lists
    such a combatant. Once it has one, `run_batch` refuses it at setup.
  - Speed: 100 runs of slice 1's test setup (Thum, Ymira and a Priest
    against two Pirates and a Tiger, with an allied Priest) took 77.5 s,
    0.78 s a run, about 9 rounds a fight. Under a profiler, `effect_options`
    is 97% of the time (52.3 of 53.9 s), mostly called from inside the
    core, not from the tactic's `usable_actions` (9.9 s). That is the
    thing to make faster before batches of thousands; not done here.
  - Seen in that batch: the party won all 100 (the two Priests, two Pirates
    and the Tiger have nothing the tactic can use, as R19 found), and the Asker
    declined Sneak Attack 553 times, Topple and Frenzy 363 each:
    TRIGGER_POLICY costs the Rogue and the Barbarian most of their damage,
    the first thing step 4's tactics should answer.
  Tests: `tests/combat/simulation/test_runner.py` (each outcome, rounds by
  hand, the limit, both sides down, sums, wipe-outs, the seed, what a batch
  reports) and `test_tactics.py`'s `has_damage_action`. Left of step 3:
  slice 5, the command.

  Checked: `tests/combat` + `tests/codebase`: 4245 passed, 12 failed (DI-195's
  two, DI-209's ten, as before), then `tests/combat/simulation` again after
  the review's fixes (53 passed); pyright 0 errors on `combat` and
  `tests/combat/simulation`; importing `combat.simulation.runner` loads no
  PyQt6; 12 mutants (dying as up, rounds after the pass, the limit, both
  sides down, wipe-outs, deaths, drops, skipped and declined sums, the
  seed, `nothing_to_use`, the policies) and `has_damage_action`'s each fail
  a test. `code-reviewer`: no bugs; its three gaps fixed (both sides down
  tested, `deaths` keyed by every player character, a `run_batch` test of
  the policies, `nothing_to_use` and the declined sums). Its own probe: 144
  builds against a Goblin give the same `nothing_to_use` at setup as after
  `start`, names are unique in all 19 campaign encounters, and the same seed
  gives byte-identical reports under two `PYTHONHASHSEED`s.

- **R23 (step 3, slice 5: the command, 2026-12-26).**
  `tools/simulate_encounter.py`, run as `python -m tools.simulate_encounter`.
  - Arguments: the encounter's id (positional), `--leave-out NAME` and
    `--count LINE=N` (both repeatable, making the `Lineup`), `--runs`
    (100), `--seed` (1, so a bare run repeats) and `--round-limit`
    (`ROUND_LIMIT`). No `--party`: an encounter id belongs to one campaign
    (`campaigns.SCENARIO_CAMPAIGNS`), and a campaign has one party. A
    malformed `--count` (no `=`, no name, no whole number) or a `--runs` /
    `--round-limit` below 1 is refused by argparse, a line counted twice by
    `lineup_from` (`parser.error`);
    `set_up`'s `UnknownPlayer` and `ValueError` become `parser.error`,
    exit 2 with no traceback. Only `set_up` is wrapped, so a ValueError
    from inside a fight still shows as the bug it is.
  - `report_lines(report, encounter=, seed=)`, pure, prints in order: the
    header (encounter, runs, seed, tactic, each policy), the outcomes as
    counts and percentages of the runs (wipe-outs too), the rounds' mean
    and standard deviation, each player character (deaths, their
    percentage, drops to 0) then the other combatants' drops in fight
    order, each `NotSimulated` counter highest first (a tie by name), and
    `nothing_to_use`. Words instead of `±`: a Windows pipe writes cp1252.
  - `run_batch` takes `on_run`, called after each fight with the number
    played; the command prints a progress line to stderr every 10.
  - `HOWTO.md` lists it beside `prepare_encounters`.
  - Speed: 100 runs of `time_loop_pr_drunk_oxe` (four players, Mira and the
    Cat against Bo, Crock and a Tiger) took 133 s, 1.3 s a fight at about
    4.4 rounds, partly beside a pyright run. `effect_options` (R22) stays
    the thing to make faster before batches of thousands.
  - Seen in that batch: the party won all 100; Ensnaring Strike and
    Longbow: Slow declined 223 times each (TRIGGER_POLICY again); Mira
    (Child) has nothing the tactic can use and dropped to 0 123 times in 100
    fights (healed while dying, then dropped again), and the Cat dropped in
    every fight. A party ally's death isn't reported, only its drops:
    `deaths` holds the player characters alone (R22).
  Tests: `tests/tools/test_simulate_encounter.py` (the report's lines from a
  hand-built `Report`, worked out by hand; the arguments as a `Lineup`; the
  refusals; one run of the command) and `test_runner.py`'s `on_run`.
  - Not refused yet: a lineup that leaves one side empty (every line counted
    0, or everyone left out) plays as a 100% win in 0 rounds. That is
    `set_up`'s to refuse (DI-210).

  Checked: `tests/combat` + `tests/codebase` + `tests/tools`: 4267 passed, 12
  failed (DI-195's two, DI-209's ten, as before), then `tests/tools` and
  `test_runner.py` again after the review's fixes; pyright 0 errors on
  `combat`, the script and `tests/tools`; importing the script loads no
  PyQt6; `test_layering`, `test_test_layout` and `test_discovery_sites`
  pass; 16 mutants (the sort, the percentage, PCs at 0 dropped, PCs listed
  as others, the spread, the count, a double count, a count with no name, 0
  runs, set_up's ValueError and UnknownPlayer uncaught, str() for args[0],
  `nothing_to_use`, the policies, `on_run` never called or off by one) each
  fail a test. `code-reviewer`: no bugs; its gaps fixed (the UnknownPlayer
  path tested, `on_run` tested in the runner's own tests) or logged
  (DI-210, the empty side), its nits taken.

- **R24 (step 4, slice 1: which offered trigger is used, 2026-12-26).**
  Step 4 sliced, as R15 sliced step 3:
  1. Triggers: which one the core offers is used (this slice).
  2. Bonus Actions: one a turn beside the Action (Healing Word, Rage,
     Hunter's Mark, Hex), and how it shares the Bonus Action with a
     trigger that takes one.
  3. Riders that need what the tactic did: Rage active, Reckless Attack,
     Flurry of Blows (Frenzy, Open Hand Technique), each a field the core
     can check.
  4. Healing beyond the dying, and the triggers that keep their owner up
     (Relentless Endurance, Uncanny Metabolism).
  5. Targets: a choice of target policy (the weakest, at random, the
     biggest threat).

  `combat/simulation/turn.py`'s `accepts_trigger(firing)`, from the
  firing's fields alone (D2), behind three policy texts in
  `ASKER_POLICIES` (TRIGGER_POLICY is gone):
  - FREE_TRIGGER_POLICY: a row on its owner's own attack roll
    (`OWN_ATTACK_EVENTS`: HIT, MISS, HIT_OR_MISS) that spends nothing
    (`row.costs` False) is used on the enemy attacked (`on_party_side`
    differs), if it puts something on a creature (the core's
    `applies_nothing` is False), takes no Reaction, is aimed at that
    target (`TriggerAim.TARGET`), and the core had no condition it
    couldn't check (`firing.why` empty; its text isn't read).
  - SPENDING_TRIGGER_POLICY: the same for a row with counted uses
    (`row.uses`) while at least half are left (1 of 2 yes, 1 of 3 no).
    Under either, a Bonus Action the row takes is spent with it (nothing
    else uses one yet; slice 2 decides between them).
  - DECLINED_TRIGGER_POLICY: everything else, counted in `declined` as
    before. Among them a spell's row (Ensnaring Strike): it spends a slot,
    but `TriggerRow.uses` is None for a spell, so there is nothing to judge
    "half left" by. And every row that answers another creature's action
    (HIT_BY, TAKES_DAMAGE, ATTACKS...): a monster's row has no
    `action_cost` (DI-204), so its Shield (2/Day) would be taken with no
    Reaction spent.
  - `SimulationAsker.accepted` counts what was accepted, by row;
    `Report.triggers_accepted` sums it; the command prints it as
    "Used: Triggers accepted". Accepted, not used: the core can still
    refuse one (OUT_OF_POLICY, a Bonus Action already spent), which lands
    in `refused` too.
  - The first version took a condition the core couldn't check as met
    (Sneak Attack's ally within 5 feet). `code-reviewer` found what that
    does: it also takes Frenzy with no Rage, all three Open Hand
    Technique options on one hit with no Flurry of Blows, a Gore's Prone
    with no charge, Colossus Slayer on an unhurt target. Those gates are
    declined now; slice 3 gives the ones the simulator can meet fields.
    Open Hand Technique's three rows are alternatives the core doesn't
    mark as such: once its gate can pass, the policy needs "one of them".

  Speed and effect, 100 runs each, seed 1:
  - `time_loop_pr_drunk_oxe`: 108 s (R23: 133 s, beside pyright). The
    same as R23 in every count: 100 party wins, 4.4 rounds (standard
    deviation 0.8), Thomas dropped to 0 16 times, Mira 123. Longbow: Slow
    is used 223 times (declined 223 in R23) and changes nothing: there's
    no map, so Speed doesn't count yet (step 6). Ensnaring Strike is
    still declined 223 times (a spell slot).
  - `goblin_warband_ambush` (Obmar, Edmund, Clover, Gabriel, Thum, Kivi
    and Greypaw against 3 Goblin Bosses, 2 Hexers, 6 Warriors, 2 Worgs),
    before (TRIGGER_POLICY) and after: 956 s and 933 s, about 9.5 s a
    fight (13 monsters, 11 rounds: `effect_options` again, R22); party
    wins 98 / 98, monster wins 2 / 1, timed out 0 / 1; rounds 11.5 (2.5) /
    11.1 (2.2); PC deaths Thum 8 / 3, Clover 5 / 4, Kivi 4 / 3, Gabriel
    1 / 0, Obmar 0 / 2, Edmund 0 / 0; Kivi dropped to 0 702 / 693 times.
    Hill's Tumble (Prone) used 160 times (declined 233 before). Still
    declined: Warding Flare 5587 and Deflect
    Attacks 1531 (Reactions), Sneak Attack 384 and Divine Smite (Paladin's
    Smite) 305 (a condition the core couldn't check), Shield 239, the
    Pushes 349 and 220 (nothing to put on a creature without a map),
    Punch and Grab 220 (its gate). The deaths differ by a few fights in
    100: noise, not an effect.
  - What's left needs the core (each its own commit, approved first):
    a spell row's slots as `TriggerRow.uses` (left, and at most when
    rested: there's `max_pact_slots` but no rested spell slots), so
    SPENDING_TRIGGER_POLICY covers Ensnaring Strike and the smite spells;
    AttackOutcome saying melee or ranged (Divine Smite's "melee attack"
    asks, since `attack_made_with` gives only `weapon_attack`); and
    monster rows' Reaction cost (DI-204). Sneak Attack's ally within 5
    feet needs where creatures stand (step 6), or a named assumption.
  Tests: `test_turn.py`'s trigger tests (one per case: free used, half
  uses used, under half declined, a spell slot declined, a Reaction, a
  row on another creature, on an ally, putting nothing, an unchecked
  condition, answering another creature, a monster's row on a player,
  one question answered row by row), `test_runner.py`'s sums (Sneak
  Attack declined under the policy; accepted with `accepts_trigger`
  patched to take all), `test_simulate_encounter.py`'s new section.

  Checked: `tests/combat` + `tests/codebase` + `tests/tools`: 4281 passed,
  13 failed (DI-195's two, DI-209's ten, and the runner's sum test, which
  still expected Sneak Attack accepted after the review's fix; split, then
  `tests/combat/simulation` + `tests/tools` 88 passed); pyright 0 errors on
  `combat`, the script and the changed tests; importing the script loads
  no PyQt6; 15 mutants (applies nothing, the Reaction, the aim, the side
  check and its comparison, the cost, half as `>` and as always, own
  attack events, the condition the core couldn't check, no uses, nothing
  applied, nothing counted, the runner's sum, the report's section) each
  fail a test; one survivor (`uses.left > 0`, redundant: a row at 0 of 0
  is refused by the core) was removed. `code-reviewer`: three bugs in the
  first version (unchecked gates taken as met, Open Hand's alternatives,
  monster Reactions, above) fixed; its gaps (accepted is not used, what
  goes on its owner) said here and in the policy texts; its nits taken (a
  monster-owner test, the section's layout). Its re-review of the fixes:
  no bugs; the Bonus Action clause moved to cover both policies, the
  Asker's docstring says an accepted row can also be refused, two test
  comments reworded; then `test_turn.py`, `test_runner.py` and
  `test_simulate_encounter.py` 60 passed, pyright 0 errors on
  `combat/simulation`.

- **R25 (step 4, before slice 2: a spell row's slots, in the core, 2026-12-26).**
  The first of R24's two core changes, approved by the user as its own
  commit. `TriggerRow.slots` (`combat/lasting_effects/firings.py`): for a
  spell's triggered row, the spell slots and Pact Magic slots of its level
  or higher, left and when rested (`Uses`), from
  `combat/fight/picker/trigger_rows.py`'s `spell_row_slots`; the rested
  count is `combat/fight/new_combatant.py`'s new `max_spell_slots`, beside
  `max_pact_slots`. None for a cantrip, a part of a cast already counted,
  a feature's free casting, a caster whose slots aren't tracked, one with
  no slot of that level or higher, and a monster (its dict keeps no stat
  block, so its rested slots aren't known; 2024 stat blocks cast X/Day
  anyway). `uses` stays None for a spell on purpose: the gates that skip a
  row at `uses.left <= 0` would stop offering a spell with no slot left,
  which the GM can still cast (a ritual, an item). Nothing reads `slots`
  yet; the window is unchanged.
  - Found on the way: a monster's `char["spell_slots"]` is its stat block's
    own dict, so spending a slot writes into it (noted on CS-069); Divine
    Smite's gate asks for a melee attack, not a Melee weapon or an Unarmed
    Strike (DI-211).
  Tests: `tests/combat/fight/picker/test_trigger_rows.py` (the 2024 class
  tables: Ranger 3's three level 1 slots, spent ones, none of level 2, a
  Warlock 5's two level 3 Pact slots for a level 1 and a level 4 spell, a
  cantrip, a counted cast, untracked slots, a monster, and Ensnaring
  Strike's real row with `slots` and no `uses`).

  Checked: `tests/combat` + `tests/codebase` + `tests/tools`: 4291 passed,
  12 failed (DI-195's two, DI-209's ten); pyright 0 errors on `combat` and
  the test; 9 mutants (`>` for `>=`, no "none of the level" check, no Pact
  slots in `most` or in `left`, no cantrip check, no tracking check, no
  counted-cast check, the field not set, `max_spell_slots` empty) each
  fail a test. `code-reviewer`: no bugs; its probe over every build gave
  49 spell rows, a Wizard 3 / Warlock 3's Shield `Uses(8, 8)` (4 + 2 spell
  slots and 2 Pact slots); its nit taken (the slot keys read directly),
  then the slot tests and `tests/combat/lasting_effects` 742 passed.

- **R26 (step 4, before slice 2: melee or ranged on an attack, in the core, 2026-12-26).**
  The second of R24's core changes, approved by the user as its own
  commit. An attack's `AttackKind` says weapon, unarmed or spell, so a
  trigger gated on "melee attack" (Divine Smite, Armor of Agathys) couldn't
  be checked for a weapon attack and asked. Now:
  - `delivery: AttackKind | None` (MELEE, RANGED or None) on `EffectOption`
    (`combat/fight/saves.py`) and `AttackOutcome`
    (`combat/lasting_effects/outcomes.py`); `picked.py`'s
    `attack_made_with` takes it from the hit's pick, as it takes `row` and
    `weapon`, so the window's Use / Cast dialog, which builds its own
    `CustomEffect`, gets it too. `triggers.py`'s `kind_fits(wanted,
    kind, delivery)` settles MELEE or RANGED by it when it's known; both
    callers (a row's trigger, a badge's WhenHit) pass it.
  - Set by `weapon_rows.py`'s `weapon_delivery` for a player's weapon rows
    (a Ranged weapon RANGED, a Melee weapon with Thrown None, any other
    Melee weapon MELEE, an Unarmed Strike being Simple Melee), MELEE for a
    weapon effect that says "a melee attack with it" (Booming Blade, with
    a Dagger too), and by `described.py` for monster, spell and feature
    rows from the effect's own `CombatEffect.attack_kind` (only a reach
    MELEE, only a range RANGED, both or neither None).
  - The window's own hit paths that build `AttackOutcome` without
    `attack_made_with` (`combat/ui`) leave it None, as before; the Use /
    Cast path asks fewer melee-or-ranged questions, and doesn't offer a
    melee-only row on a ranged hit (Divine Smite on a Longbow hit). The
    window's monster button still puts melee or ranged in `kind` (CS-075).
    A thrown Javelin still asks Divine Smite's question: DI-211.
  Tests: `tests/combat/fight/picker/test_attack_delivery.py` (new: the
  weapons by the 2024 rules, the real rows of Hanna,
  Clover's Green-Flame Blade and Booming Blade with a Dagger, a Goblin
  Warrior, a picked row's hit),
  `test_hit_triggers.py` (`kind_fits` with a delivery; a melee rider
  unasked, absent at range, asked for a thrown weapon),
  `test_badge_hit_triggers.py` (Armor of Agathys by delivery);
  `tests/combat/ui/test_effect_options.py`'s stand-in weapon gains
  `traits`, which the weapon row now reads.

  Checked: `tests/combat` + `tests/codebase` + `tests/tools`: 4311 passed,
  12 failed (DI-195's two, DI-209's ten; the first run's seven more were
  `test_effect_options.py`'s stand-in weapon, which had no `traits`);
  pyright 0 errors on `combat` and the changed tests; 11 mutants (the
  delivery check and its answer, both callers, a Ranged weapon, Thrown, the
  weapon row's and the cantrip row's field, a melee-only effect, the
  described row's field, the pick's delivery) each fail a test, one
  survivor (an Unarmed Strike clause, redundant: it's Simple Melee)
  removed. `code-reviewer` (570 stat blocks' attacks agree with their
  text, every build's weapon rows probed): the window's dialog left out
  (fixed in `attack_made_with`), `stated_delivery` repeating
  `CombatEffect.attack_kind` (dropped), a melee-only effect with a weapon
  that could be thrown (fixed), melee or ranged in two fields (CS-075),
  its nits taken.
- **R27 (step 4, before slice 2: whether a creature concentrates, in the core, 2026-12-26).**
  The third core change before slice 2, approved by the user as its own
  commit. The spending rule (R28) declines a row that needs concentration
  while its owner is concentrating: Ensnaring Strike, accepted on every
  hit while half the slots are left, would otherwise end the one it cast
  before and spend a slot for nothing. The core had no reader for it:
  three places checked `CombatStatus.CONCENTRATING.value` in a creature's
  conditions themselves. Now:
  - `combat/fight/cascade.py`'s `is_concentrating(char)`, beside
    `start_concentration` (which gives Concentrating) and
    `clear_concentration_if_unused` (which takes it off, and now asks it).
  - `effects_given.py`'s `hold_concentration` and `summons.py`'s
    `remove_from_fight` ask it too. `hold_concentration` read
    `caster["conditions"]` without a default; a caster with no conditions
    listed is now not concentrating, where it raised `KeyError` before.
  - Four more checks still test the literal "Concentrating" themselves
    (`cascade.py`, `damage.py`, `death_saves.py`, `concentration_saves.py`):
    CS-076, left for a follow-up.
  Tests: `tests/combat/fight/test_conditions_cascade.py` (casting starts
  it, no spell left ends it, no conditions listed, and leaving the fight
  ends a concentration spell that holds nothing on anyone, which nothing
  tested before).

  Checked: `tests/combat` + `tests/codebase` + `tests/tools`: 4314 passed,
  12 failed (DI-195's two, DI-209's ten); pyright 0 errors on `combat` and
  the changed test; 4 mutants (the reader's answer, its default, both
  callers' use) each fail a test, after the leaving test killed the one
  survivor. `code-reviewer`: ready; the four direct checks left (CS-076),
  and the leaving test's log line is the code's wording (its spell ending is
  the rule).
- **R28 (step 4, slice 1 finished: the spending rule counts a spell's slots, 2026-12-26).**
  `combat/simulation/turn.py`'s `accepts_trigger` judges "at least half
  left" by what a row spends, counted: `counted_resource(row)` is
  `row.uses`, or for a spell's row `row.slots` (R25). A row with no count
  (a monster's spell, whose slots aren't tracked), or none at most, is
  declined. And a row that needs concentration (`EffectOption.concentration`)
  is declined while its owner is concentrating (`cascade.is_concentrating`,
  R27), free or spending. Without it, Ensnaring Strike is recast on every
  hit while half the slots are left: each cast ends the one before, so the
  slot buys nothing. The three `*_TRIGGER_POLICY` texts say both;
  DECLINED now names "what isn't counted" and the concentration already
  given, no longer "a spell slot".
  - Every row the new rule accepts, over every build (`BUILD_PARAMS`) and
    catalog stat block, at full resources with `why` empty: the same as
    before plus one, Ensnaring Strike (`when` empty, a weapon attack,
    concentration; 15 builds, 3 to 15 slots of level 1 or higher). Each
    row with a `when` is still declined by its unchecked condition, as in
    R24. Two surprises:
    - The smite spells (Searing, Thunderous, Wrathful, Blinding, Branding,
      Staggering, Banishing, Shining Smite) have no `CombatTrigger`, so the
      core never offers them on a hit, in the window or here: DI-212.
    - A listing at full resources misses the rows the core offers only
      once a free casting of the same spell is spent
      (`free_castings_first`): Divine Smite with a slot after Paladin's
      Smite, Shield after Magic Initiate's. The goblin batch shows them.
  - Speed and effect, 100 runs each, seed 1, against R24:
    - `time_loop_pr_drunk_oxe`: 108 s (108 s). Party wins 100 (100);
      rounds 4.3, standard deviation 0.9 (4.4, 0.8); Thomas dropped to 0
      10 times (16), Mira 117 (123). Ensnaring Strike accepted 98, about
      once a fight, since its concentration holds; declined 131
      (concentrating, or under half its slots), where R24 declined all 223.
      Longbow: Slow 230 (223). Shield (Magic Initiate) declined 2
      (a Reaction). 27 "Firing" prompts are left for the GM.
    - `goblin_warband_ambush`: 883 s (933 s). Party wins 100 (98), monster
      wins 0 (1), timed out 0 (1); rounds 10.1, standard deviation 1.9
      (11.1, 2.2); PC deaths Thum 3 (3), Clover 1 (4), Kivi 6 (3), Obmar 0
      (2), Gabriel and Edmund 0 (0); Kivi dropped to 0 654 times (693).
      Divine Smite (Paladin's Smite) accepted 98 (declined 305 in R24: the
      melee gate R26 made a field), and Divine Smite with a slot accepted
      34, declined 135 (under half its slots, or a ranged hit). Hill's
      Tumble 156 (160). Still declined: Warding Flare 5105 and Deflect
      Attacks 1430 (Reactions; fewer rounds), Sneak Attack 382, the Pushes
      325 and 228, Punch and Grab 228, Shield 198. Fewer rounds and no
      lost fight are the smites' doing; the deaths move by a few in 100,
      which is noise.
  Tests: `test_turn.py`'s trigger tests, one per case: half the slots
  left used, under half declined, slots None declined, none at most
  declined, a concentration spell while its owner concentrates declined,
  the same when it doesn't used, a row needing no concentration used while
  its owner concentrates, and a feature's uses counted before slots
  (replacing "a spell slot declined"); the uses cases stand as before.

  Checked: `tests/combat` + `tests/codebase` + `tests/tools`: 4322 passed,
  12 failed (DI-195's two, DI-209's ten); pyright 0 errors on `combat`,
  the script and the changed test; no PyQt6 imported by the command; 8
  single-change mutants (each concentration check, the None and the 0
  checks, `>=`, uses before slots, the slots fallback) each fail a test.
  `code-reviewer`: ready; DI-212's other seven classes noted.

- **R29 (step 4, slice 2: one Bonus Action a turn, 2026-12-28).**
  A listing of every picker row that takes a Bonus Action
  (`EffectOption.action_cost`, or a monster's `bonus_actions`), over every
  build (`BUILD_PARAMS`) and catalog stat block, at full resources, gave
  287 distinct rows, and the rule. It needed one reader the core had only
  privately, a row's counted uses, so that moved first, as its own commit
  (78acadf6: `picker/trigger_rows.py`'s `_trigger_row_uses` is now
  `row_uses`, for any picker row; no behaviour change).
  - **The rule** (`tactics.py`'s `BONUS_ACTION_POLICY`, with
    `ONE_ACTION_POLICY` replacing `ACTIONS_ONLY_POLICY`): one Bonus Action
    a turn, before the Action, the first row that `is_lasting_bonus_action`:
    it takes a Bonus Action (`takes_a_bonus_action`; a monster's by its
    stat block's `bonus_actions`, beside `takes_an_action`'s `actions`),
    goes on its user (`targets_self`), gives a condition
    (`condition_names(row.condition)`) for a duration (`duration_seconds`
    set, `until` None), none of which its user has already (its
    `conditions`), needs no concentration while its user concentrates,
    and passes the spending rule. That takes Rage (11 builds), Divine Favor
    (13), Armor of Agathys (10), Produce Flame (6), Wrath of the Sea,
    Vermin Protectors and the potions. It leaves out the turn-long ones
    (Dash, Disengage, Hide, Dodge, Steady Aim: no `duration_seconds`), the
    one-off ones, which give no condition (Healing Word 38 builds, Second
    Wind 18, Flurry of Blows 15, Bonus Unarmed Strike 15, Misty Step 16),
    and the aimed ones: no field says whether a row not on its user goes
    on an enemy (Hunter's Mark 17 builds, Hex 12) or an ally (Shield of
    Faith 25, Bardic Inspiration 14). That field, on `CombatEffect` and
    carried to `EffectOption`, belongs before slice 5 (targets).
  - **Shared with the trigger rule** (`turn.py`): `can_spend_on(char,
    option)` is the spending rule for a picker row, as `accepts_trigger`
    has it for a `TriggerRow`: its own counted uses (`row_uses`), or else
    a spell slot (`spell_row_slots`), at least half left
    (`has_half_left`, which both use); free when it counts nothing, a
    cantrip too. `needs_concentration_held` is the concentration check,
    used by both.
  - **A trigger's Bonus Action.** The core drops an accepted trigger it
    can't pay for without asking (`apply.py`'s row apply returns None), so
    a smite after Divine Favor counted as accepted though nothing was
    used. `accepts_trigger` now declines a firing whose action its owner
    has spent this turn (`resources.py`'s `action_lack`), and
    `answer_triggers` a second one taking the same action as one it uses
    on the same attack. `FREE_TRIGGER_POLICY` and `DECLINED_TRIGGER_POLICY`
    say so.
  - **The turn.** `take_turn(sim, choose, *, bonus_action=None)`: two
    Choices, the Bonus Action's asked first, used and settled before the
    Action's is asked (so the Action is chosen with the slot the Bonus
    Action spent gone). A Bonus Action the core applied is counted in
    `SimulatedFight.bonus_actions_used`, summed in `Report` and printed
    under "Used:" ("Bonus Actions").
  - **Surprises in the listing:** self-range rows without `targets_self`
    (Expeditious Retreat, Swift Quiver, Bladesong: DI-213); a potion spends
    nothing (DI-214); the core lets a creature spend two spell slots on one
    turn (DI-215). Rows the core offers only once a free casting is spent
    (`free_castings_first`) are trigger rows only (Divine Smite, Shield);
    none is a Bonus Action this rule takes.
  - **Speed and effect, 100 runs each, seed 1, against R28:**
    - `time_loop_pr_drunk_oxe`: 142 s (108 s). Party wins 100 (100);
      rounds 4.3, standard deviation 0.9 (4.3, 0.9); Thomas dropped to 0
      10 times (10), Mira 117 (117): the same fights. Bonus Actions:
      Produce Flame 100, once a fight, which only gives its badge.
      Ensnaring Strike accepted 98 and declined 131 (98, 131): it lost no
      Bonus Action. Longbow: Slow 230 (230).
    - `goblin_warband_ambush`: 1122 s (883 s). Party wins 99 (100),
      monster wins 1 (0); rounds 10.5, standard deviation 2.4 (10.1, 1.9);
      PC deaths Thum 7 (3), Clover 5 (1), Kivi 6 (6), the rest 0 (0); Kivi
      dropped to 0 625 times (654), Thum 129, Clover 79. Bonus Actions:
      Potion of Invisibility 686 (DI-214: Kivi drinks it again whenever an
      attack has ended it, so her attacks have Advantage most turns) and
      Divine Favor 100 (Edmund, once a fight). Paladin's Smite accepted 98
      (98), declined 5 (its Bonus Action spent on Divine Favor); Divine
      Smite with a slot accepted 7 (34), declined 193 (135): Divine Favor
      spends one of Edmund's slots, so fewer are left for the half rule.
      Hill's Tumble 145 (156). The extra deaths come with the smites lost
      and the longer fights; until DI-214 is fixed, the potion makes this
      batch's numbers too kind to Kivi.
    - Slower by a quarter or so: a turn builds the user's picker rows once
      more, for its Bonus Action. A profile of two goblin fights puts 57 of
      60 s in `effect_options`, 4383 of its 4777 calls from the core's
      `triggered_rows`, which rebuilds every creature's rows at each
      attack (standard actions 17 s, own spells 17 s). The next two
      commits: fights run in parallel worker processes, and the core's
      trigger lookup skips the standard actions, which have no trigger.
  Tests: `test_tactics.py`, one per case: a lasting Bonus Action used on
  its user, one already active skipped, half its uses left used, under
  half skipped, a spell's slots counted, a cantrip used with no slots, one
  that spends nothing used, a concentration one skipped while its user
  concentrates, a one-off (Second Wind, a Rage giving no condition) not
  used, one lasting only the turn (no duration, until a turn) not used,
  one on another creature or taking an Action not used, a monster's Bonus
  Action by its stat block, none while Incapacitated. `test_turn.py`: the
  Bonus Action used before the Action is asked, one its user can't pay for
  not counted, a trigger's Bonus Action declined once the turn used it
  (Edmund: Divine Favor, then a Longsword hit offering Paladin's Smite)
  and used when the turn left it, a firing taking a spent action declined,
  a second trigger taking the same action on one hit declined (another
  owner's used), triggers taking no action all used. `test_runner.py`: a
  batch counts the Bonus Actions (Ymira's Rage, once a fight).
  `test_simulate_encounter.py`: the "Bonus Actions" section, sorted.

  Checked: `tests/combat` + `tests/codebase` + `tests/tools`: 4341
  passed, 12 failed (DI-195's two, DI-209's ten); pyright 0 errors on
  `combat`, the script and the changed tests; no PyQt6 imported by the
  command; 24 single-change mutants (each check of the rule, the shared
  helpers, the trigger's spent action and second action, the cantrip, the
  counting, the report and the script line) each fail a test.
  `code-reviewer`: ready after two fixes, both made (a cantrip was
  declined; two Bonus Action triggers on one hit were both accepted); it
  also found DI-214 worse than first logged (updated).

- **R30 (batches ten times faster: a cheaper trigger lookup, fights in parallel, 2026-12-29).**
  A profile of two goblin fights put 57 of 60 s in `effect_options`, 4383
  of its 4777 calls from the core's `triggered_rows`, which rebuilds each
  creature's picker rows at every attack to find those with a trigger.
  Two commits:
  - **Core:** `effect_options(..., standard_actions=False)` leaves out the
    standard actions (Dash, Dodge, ...: 17 s of the 57), and
    `triggered_rows` asks for that, since none has a trigger
    (`test_no_standard_action_has_a_trigger` guards it). The same two
    fights: 38 s. The suite went from 238 s to 179 s too.
  - **Simulator:** each fight is seeded by itself (`runner.py`'s
    `run_seed(seed, run)`; D3 now says so), so fights can be shared out:
    `run_batch` plays them in this process, `run_batch_in_parallel` among
    worker processes (`ProcessPoolExecutor`), each making its setup once
    from a picklable maker (a built character doesn't pickle, so the
    command passes `partial(setup_for, encounter, lineup)`). Each fight
    comes back as a one-fight `Report`, summed in run order by
    `Report.merge` in both, so the reports are equal. The command's
    `--workers` (default one per CPU, 12 here) picks it; one worker, or
    one run, stays in this process.
  - Speed and effect, 100 runs each, seed 1, against R29. The seeds
    differ from R29's (one per fight), so these are new samples, the
    baseline from now on:
    - `time_loop_pr_drunk_oxe`: 21 s (142 s). Party wins 100 (100);
      rounds 4.2, standard deviation 0.9 (4.3, 0.9); Thomas dropped to 0
      29 times (10), Mira 115 (117). Produce Flame 100 (100); Ensnaring
      Strike accepted 95, declined 136 (98, 131); Longbow: Slow 233 (230).
    - `goblin_warband_ambush`: 112 s (1122 s). Party wins 98 (99), monster
      wins 2 (1); rounds 10.1, standard deviation 2.1 (10.5, 2.4); PC
      deaths Thum 3 (7), Clover 2 (5), Kivi 4 (6), Obmar 3 (0); Kivi
      dropped to 0 614 times (625). Potion of Invisibility 734 (686),
      Divine Favor 102 (100); Paladin's Smite accepted 96, declined 2;
      Divine Smite accepted 14, declined 134. Run twice, the workers
      sharing the fights differently: the same report, byte for byte.
    - The deaths move by a few in 100 between two samples of the same
      rules (Thum 7 then 3): 100 runs settle the win rate and the rounds,
      not a 3% death rate. With fights this fast, 500 runs is the better
      size for deaths.
  Tests: `test_runner.py`: a batch in parallel reports what one process
  does (2 workers, 3 fights), a fight of a batch plays the same alone,
  each fight has its own seed, merging sums every count (a player
  character who never died kept, at 0; every `Report` and `NotSimulated`
  field named, so a new one is merged and tested too), a batch in
  parallel needs a worker; `test_simulate_encounter.py`: `--workers 0`
  refused; `test_trigger_rows.py`: no standard action has a trigger.

  Checked: `tests/combat` + `tests/codebase` + `tests/tools`: 4352
  passed, 12 failed (DI-195's two, DI-209's ten); pyright 0 errors on
  `combat`, the script and the changed tests; 14 single-change mutants on
  `runner.py` (each merge line, the per-run seed, the seeding) each fail a
  test, and a check for fewer than 1 worker, which survived, was removed:
  `ProcessPoolExecutor` refuses 0 itself. `code-reviewer`: both ready;
  its three small points made (the zero-deaths assertion, with a mutant
  dropping them now caught; the fields guard; `--workers` capped at 61,
  `MAX_WORKERS`, Windows' limit, untested here with 12 CPUs). It also
  found 19 encounters' reports the same in forward and reverse order
  under two hash seeds, and `--workers` 1, 6 and 12 the same report.

- **R31 (step 4, slice 3: a damaging Bonus Action after the Action, 2026-12-29).**
  A listing of every picker row whose use depends on what its user did
  before it, over every build and catalog stat block (602 distinct rows
  with a trigger or such words in their text), gave the rule. Most said it
  only in text, so the core changed first, as its own commit (6866f772).
  - **Core:** `CombatEffect.needs_conditions` names the conditions a row's
    user must have (Frenzy and Relentless Rage: Rage; Wrath of the Sea's
    later spray; Vermin Protectors' later uses), on `EffectOption` and
    `TriggerRow`; a trigger doesn't fire without them. `cascade.py`'s
    `concentration_on(char, spell)` and `effects_given.py`'s
    `is_later_step_row(option)` say whether a later step of a casting is
    still up.
  - **The rule** (`tactics.py`'s `DAMAGING_BONUS_ACTION_POLICY`,
    `is_damaging_bonus_action`): once the Action is done, if the Bonus
    Action is unspent, a player character's Bonus Action that deals the
    weakest enemy the most damage on average. Its user has the row's
    `needs_conditions`; a later step needs its casting's concentration; a
    row that needs concentration waits while its user concentrates; the
    spending rule holds. Rows it takes: Flurry of Blows (15 builds), Bonus
    Unarmed Strike (15), Spiritual Weapon and its later attack (6 each),
    Holy Bolt, Wrath of the Sea's later spray. Left out: a monster's
    (Rampage and Trample wait for a Bloodied or a Prone target, in text
    only), and a row read from its text (`is_described` False: Raging
    Elements, Holy Weapon, Lightning Arrow).
  - **The turn.** `take_turn(sim, choose, *, bonus_action=None,
    bonus_action_after=None)`: three Choices, asked in the order bonus
    action, Action, bonus action after, each settled before the next. The
    core refuses a second Bonus Action. Both are counted by row in
    `bonus_actions_used`, so `Report`, `merge` and the script's "Used"
    section needed no new field.
  - **Surprises in the listing:** in the 2024 rules Flurry of Blows and
    Bonus Unarmed Strike don't need the Attack action, so they aren't
    riders. Reckless Attack has no combat effect at all. The Cultist
    Fanatic's "Spiritual Weapon: attack again" spends a daily use (DI-216).
  - **Still not covered, each needing the core or content first:** Reckless
    Attack (11 builds: a combat effect, and a field for "before the first
    attack"); Frenzy (3: also the ability an attack used and whose turn it
    is); Open Hand Technique (1: `after` can't name another feature's row,
    nor are Flurry's hits known to be Unarmed Strikes); Witch Bolt's later
    turn (1: the casting doesn't record its target), passed over and
    counted under "Damage the tactic couldn't judge"; Divine Fury and
    Fanatical Focus still say "your Rage is active" in a `when`; moving
    Hunter's Mark and Hex waits for slice 5.
  - **Speed and effect, 100 runs each, seed 1, against R30: the same
    fights.**
    - `time_loop_pr_drunk_oxe`: 26 s (21 s). Party wins 100, rounds 4.2,
      standard deviation 0.9, Thomas dropped to 0 29 times, Mira 115,
      Produce Flame 100, Longbow: Slow 233, Ensnaring Strike accepted 95
      and declined 136: all as in R30. New: Witch Bolt's later turn passed
      over 360 times, 3.6 a fight, each 1d12 Dessie doesn't deal.
    - `goblin_warband_ambush`: 113 s (112 s). Party wins 98, monster wins
      2, rounds 10.1, standard deviation 2.1, and every death, drop, Bonus
      Action and trigger as in R30. No damaging Bonus Action was used:
      Kivi, the only one with any, spends every Bonus Action on a potion
      that is never used up (DI-214).
    - What-if, 10 of those fights with nobody drinking a potion (a scratch
      patch, not in the code): Flurry of Blows 30, 3 a fight (4, 3, then 2
      of 4 Focus Points left), and Bonus Unarmed Strike 38; Divine Favor
      10; the party won all 10, in 8.1 rounds on average. With only
      Invisibility left out, Kivi drank Speed and the Resistance potions
      instead. So DI-214 decides whether this slice shows in that batch.
  Tests: `test_tactics.py`: the best row on the weakest enemy, half the
  uses kept, none once the Bonus Action is spent or while Incapacitated,
  the later spray only with its Emanation, Spiritual Weapon cast and then
  attacking again only while concentrating on it, Witch Bolt passed over
  and counted, each kind of row the rule leaves out, a monster's.
  `test_turn.py`: asked once the Action is done, one Bonus Action a turn,
  a creature leaving on it passes one turn. `test_runner.py`: a batch
  counts them. `test_needs_conditions.py` (core): each firing path, the
  round trip, the readers.

  Checked: `tests/combat` + `tests/codebase` + `tests/tools`: 4383
  passed, 12 failed (DI-195's two, DI-209's ten); pyright 0 errors on
  `combat`, the script and the changed tests; 20 single-change mutants on
  the simulator and 14 on the core each fail a test. `code-reviewer`: the
  core commit after one fix (Relentless Rage's drop to 0 went past the new
  check, as `damage_firings.py` has its own loop), the slice ready with no
  findings. The core commit's run also covered `tests/content`: 4 more
  failures there, not from this change (DI-217).

- **R32 (a fight counts the potions used up in it: DI-214, 2026-12-29).**
  The core left a potion uncounted on purpose (Decision 24 of the combat
  effects plan), so a simulated Kivi drank one Potion of Invisibility
  seven times a fight. The user changed that decision ("yes, count potions
  within each fight"): `items_used` on a combatant counts the consumables
  used up in this fight, of those the sheet carries (`feature_rows.py`'s
  `item_uses`; `EffectOption.item_name` names what a row uses up).
  `row_uses`, `effect_lacks` and `use_pick` read and spend it, so the
  simulator's half rule and the window's "go ahead anyway?" cover it. It's
  saved with the fight (`PLAYER_FIGHT_KEYS`) and dropped as the next one
  starts: the sheet stays the record between fights. The simulator's code
  is unchanged but for two docstrings.
  - Speed and effect, 100 runs each, seed 1, against R31. **These are the
    baseline from now on:**
    - `time_loop_pr_drunk_oxe`: 23 s; the same report, byte for byte
      (nobody there carries a potion with a row).
    - `goblin_warband_ambush`: 134 s (113 s). Party wins 98 (98), monster
      wins 2 (2); rounds 9.9, standard deviation 2.4 (10.1, 2.1); PC deaths
      Thum 5 (3), Clover 3 (2), Kivi 3 (4), Obmar 3 (3): noise at 100 runs.
      Dropped to 0: Kivi 612 times (614), Thum 123 (123), Clover 59 (55).
      Bonus Actions: Potion of Invisibility 100 (734), Speed 99, Resistance
      (Acid) 96, one each a fight; then slice 3's Flurry of Blows 257 and
      Bonus Unarmed Strike 147 (0, 0); Divine Favor 100 (102). Paladin's
      Smite accepted 98 (96); Divine Smite accepted 13 (14), declined 132
      (134).
  - A Resistance potion is drunk for the first type listed, Acid, whatever
    the enemies deal, and spends a Bonus Action on it: a choice for slice 5
    or later.
  Tests: `test_items.py`: a row counts those carried, a potion is used up
  and then asked about, a potion's rows share its count, the fight's log
  keeps it and Undo gives it back, another fight starts from the sheet's
  count, every potion with a row is a consumable.

  Checked: `tests/combat` + `tests/codebase` + `tests/tools` +
  `tests/content/items`: 4511 passed, 12 failed (DI-195's two, DI-209's
  ten); pyright 0 errors; 8 single-change mutants each fail a test; two
  picker goldens regenerated (Kivi, the Cleric PC2: only the counts and the
  potions' note). `code-reviewer`: ready, its two docstring points made.
- **R33 (step 4, slice 4: healing, 2026-12-30).** Two commits.
  - **The core first (46bb940b, DI-215; the user approved it).** "On a turn,
    you can expend only one spell slot to cast a spell": a combatant's
    `slot_spent_this_turn` is set as a spell row's slot is spent
    (`paying.py`) and cleared for everyone as any turn starts, since a turn
    is anyone's (a Shield on an enemy's turn is fine). `effect_lacks` reports
    a second one, so the GM is asked and the simulator refuses. A triggered
    spell (Divine Smite) is then skipped without a question. Found by its
    review, logged, not fixed: an upcast Armor of Agathys spends another
    slot on each hit (DI-218).
  - **The rules** (`tactics.py`), in this order, before the Action:
    1. `HEAL_DYING_BONUS_POLICY`: the dying ally with the most failed Death
       Saving Throws is healed, down to the last slot, use or potion: a life
       is worth it.
    2. `SELF_HEALING_POLICY`: at or below half its Hit Point maximum, a
       player character heals itself, keeping half its uses or potions, and
       never with a spell: that would take the turn's one slot from the
       Action.
    3. `BONUS_ACTION_POLICY`, as before (Rage).
    The Action then heals only an ally still dying. `is_ready_bonus_action`
    holds what these share with `is_damaging_bonus_action`.
  - **The listing** (every build and catalog stat block): 39 distinct rows,
    20 of them Bonus Actions. No player character's Bonus Action has a
    condition only its text says. Monsters' do, so theirs are left out:
    Healing Touch heals Celestials only, Unicorn's Blessing another creature
    only, and a cast one's ability modifier is left to add. Mass Healing Word
    is read from its text, so it's left out too. The Action rule still takes
    rows read from their text (Prayer of Mending, whose healing comes later).
  - **Speed and effect, 100 runs each, seed 1. These are the baseline from
    now on.** The core fix alone stayed within noise of R32.
    - `time_loop_pr_drunk_oxe`: 25 s (R32: 23 s). 100 party wins (100);
      rounds 4.2, standard deviation 0.9 (the same); dropped to 0: Thomas 32
      (29), Mira 113 (115). Healing Word 45 (0).
    - `goblin_warband_ambush`: 128 s (134 s). Party wins 100 (98); rounds
      8.8, standard deviation 1.3 (9.9, 2.4); PC deaths: Kivi 1 (Thum 5,
      Clover 3, Kivi 3, Obmar 3). Dropped to 0: Kivi 618 (612), Thum 82
      (123), Clover 44 (59). Healing by row: Healing Word 553, Potion of
      Healing 198, Second Wind 0 (Obmar was never at half on his turn in 5
      fights probed). What it displaced: Flurry of Blows 165 (257), Bonus
      Unarmed Strike 19 (147), the potions that last 289 (295), Divine Favor
      100 (100). The fights are also a round shorter.
    - Healing with an Action isn't counted in the report.
    - Kivi still drops six times a fight: brought up with a few Hit Points,
      then hit again, as every enemy picks the weakest. Slice 5's to settle.

  Checked: `tests/combat` + `tests/codebase` + `tests/tools` +
  `tests/content/items`: 4556 passed, 12 failed (DI-195's two, DI-209's
  ten); pyright 0 errors; 18 single-change mutants of the slice and 11 of the
  core fix each fail a test. `code-reviewer`: the core's one finding fixed,
  the slice ready, its wording points made.

- **R34 (step 4, slice 5: targets, 2026-12-30). Step 4 is done.** The user
  left the choices below to the session.
  - **Four target policies** (`combat/simulation/targets.py`), one per side
    (`TargetPolicies`), each with its text in the report; `--monster-targets`
    and `--party-targets` choose them:
    1. `weakest`: the fewest Hit Points, as before.
    2. `random`: any enemy that is up, anew for each attack.
    3. `threat`: the enemy whose best Action would deal the attacker the most
       damage on average. It is judged by the Actions it has left, even if
       this turn's is used (`tactics.py`'s `actions_left`).
    4. `hold`: the enemy this attacker picked last, until it drops, even if it
       is healed back up since (told by its `times_downed`); then one at
       random. Each attacker holds its own.
  - **The default is new: `hold` for the monsters, `weakest` for the party.**
    Players do focus their attacks; every monster picking whoever was just
    healed overstated the drops. A probe of 20 fights had shown that holding
    a target and then picking the weakest again barely helps (Kivi 4.85 drops
    a fight, from 6.35).
  - `HealThenWeakest` is now `HealThenAttack`, given its target chooser, a new
    one each fight.
  - **The Resistance potion** (`RESISTANCE_POLICY`): a lasting row that only
    gives Resistance to named damage types is used only for the types the
    enemies' damaging Actions deal most, summed; with none, it's passed over.
    Kivi now drinks Psychic (the hexers'), not Acid.
  - **Aimed rows wait** until a rule needs them. The field for them would be
    set on about 38 rows: 31 of 24 spells (cantrips 2, level 1 11, level 2 6,
    level 3 9, level 4 2, level 6 1) and 7 features the test builds have.
    Monsters weren't counted.
  - **R33 is reproduced:** `weakest` for both sides, before the potion rule,
    gave both of R33's reports exactly, apart from the tactic's name and the
    policy texts.
  - **100 runs each, seed 1.** Drops are the times dropped to 0 in all 100
    fights. The policies are the monsters' / the party's.

    `goblin_warband_ambush`:

    | Policies | Time | Party wins | Rounds (sd) | PC deaths | Kivi | Thum | Clover | Gabriel | Obmar | Edmund | Healing Word | Potion of Healing | Second Wind |
    |---|---|---|---|---|---|---|---|---|---|---|---|---|---|
    | R33 | 128 s | 100 | 8.8 (1.3) | 1 | 618 | 82 | 44 | 0 | 0 | 0 | 553 | 198 | 0 |
    | weakest / weakest | 106 s | 100 | 8.8 (1.3) | 0 | 583 | 80 | 45 | 0 | 0 | 0 | 526 | 198 | 0 |
    | **hold / weakest (default)** | 91 s | 100 | 7.4 (1.2) | 0 | 27 | 45 | 30 | 19 | 21 | 9 | 85 | 111 | 86 |
    | random / weakest | 88 s | 100 | 7.2 (1.0) | 0 | 16 | 57 | 27 | 7 | 6 | 0 | 58 | 117 | 76 |
    | threat / weakest | 119 s | 99 | 7.7 (1.4) | 6 | 1 | 1 | 55 | 413 | 3 | 3 | 201 | 115 | 12 |
    | hold / hold | 96 s | 100 | 7.3 (1.1) | 0 | 33 | 54 | 31 | 12 | 19 | 9 | 93 | 108 | 89 |

    `time_loop_pr_drunk_oxe` (100 party wins and no deaths with each):

    | Policies | Time | Rounds (sd) | Mira | Thomas | Other PCs | Healing Word |
    |---|---|---|---|---|---|---|
    | R33, and weakest / weakest | 25 s, 17 s | 4.2 (0.9) | 113 | 32 | 0 | 45 |
    | **hold / weakest (default)** | 17 s | 4.1 (0.9) | 39 | 6 | 8 | 21 |
    | random / weakest | 17 s | 4.0 (0.9) | 45 | 4 | 2 | 14 |
    | threat / weakest | 19 s | 4.3 (0.9) | 0 | 3 | 6 | 8 |
    | hold / hold | 18 s | 4.3 (0.8) | 43 | 9 | 22 | 34 |

  - **The hold / weakest rows are the baseline from now on.**
  - **Why Kivi's drops fell** (618 to 27): the weakest was whoever had just
    been healed, so every enemy went back to Kivi. `threat` moves the same
    pile-up to Gabriel (413), whose best Action stays the best whatever his
    Hit Points. The potion rule alone moved Kivi from 618 to 583.
  - The random picks are different fights, not the same ones played otherwise:
    compare totals, not runs. A few deaths' difference is noise at 100 runs.

  Checked: `tests/combat` + `tests/codebase` + `tests/tools` +
  `tests/content/items`: 4592 passed, 12 failed (DI-195's two, DI-209's
  ten), and one test added since, which passes; pyright 0 errors; 31
  single-change mutants each fail a test. `code-reviewer` found that `threat`
  counted a player character whose Action was used as harmless, and that a
  target was picked, and held, with nothing to attack it with. Both are fixed
  and tested, and the batches above ran after that.

- **R35 (after step 4: finishing off the dying, 2026-12-30).** The user asked
  for `--finish-dying`, and for the default to be whatever makes the monsters
  hardest.
  - **The rule** (`targets.py`'s `FINISH_DYING_POLICY`): a monster attacks the
    dying enemy with the most failed Death Saving Throws before any that is
    up. `tactics.py`'s `FINISHING_POLICY` picks its Action: the one expected
    to cause the most failed saves (`expected_failures`), not the most damage.
    A Stable creature is left alone. Monsters die at 0 Hit Points, so only the
    party's side can be finished: player characters, and allies who make
    Death Saving Throws (Mira).
  - **Distance** (Q1 is still open): an attack on a dying creature is made
    from 5 feet, unless it can only be ranged (`turn.py`'s `attacks_from_ft`).
    `UnmappedFight` tells the core so, and the core applies the rules:
    Advantage, any hit from within 5 feet a Critical Hit, two failed saves.
    No other attack has a distance, as before.
  - **The defaults are now `weakest` for both sides, and `--finish-dying`.**
    40 fights each, seed 1, the party on `weakest`; "+f" finishes the dying.
    Each cell is the party's wins, then PC deaths a fight:

    | Encounter | weakest | random | threat | hold | weakest+f | random+f | threat+f | hold+f |
    |---|---|---|---|---|---|---|---|---|
    | `time_loop_pr_square` | 38%, 0.70 | 20%, 0.53 | 15%, 1.05 | 18%, 0.95 | 28%, 2.70 | 25%, 2.33 | 10%, 3.23 | 25%, 2.45 |
    | `a_christmas_guest_old_presents` | 52%, 1.07 | 88%, 0.17 | 52%, 0.88 | 80%, 0.40 | 40%, 3.48 | 75%, 2.17 | 52%, 2.92 | 78%, 1.82 |
    | `curse_broken_horde` | 22%, 1.62 | 60%, 0.80 | 62%, 0.78 | 58%, 0.70 | 8%, 4.83 | 60%, 2.65 | 52%, 3.35 | 58%, 2.45 |
    | `cursed_harald` | 100%, 0.50 | 100%, 0.05 | 100%, 0.45 | 100%, 0.17 | 100%, 0.57 | 100%, 0.17 | 100%, 0.68 | 100%, 0.25 |
    | `goblin_warband_ambush` | 100%, 0.00 | 100%, 0.00 | 98%, 0.05 | 100%, 0.00 | 98%, 1.88 | 100%, 0.20 | 100%, 0.90 | 100%, 0.40 |

    `weakest+f` has the fewest party wins (55% on average; `threat+f` 63%)
    and the most deaths (2.7 a fight; 2.2). `threat+f` is harder in two of the
    five, the square and Harald.
  - **100 runs each, seed 1. These are the baseline from now on.** With
    `--no-finish-dying` both reports are R34's `weakest / weakest` exactly,
    apart from the policy texts.
    - `time_loop_pr_drunk_oxe`: 22 s; 100 party wins; 4.2 rounds (standard
      deviation 0.9); deaths: Thomas 2; dropped to 0: Thomas 34, Mira 107, The
      Cat 100. Healing Word 39.
    - `goblin_warband_ambush`: 117 s; 97 party wins; 9.9 rounds (2.6); deaths:
      Kivi 94, Thum 42, Clover 34, Obmar 9, Gabriel 3; dropped to 0: Kivi 219,
      Thum 152, Clover 129, Obmar 25, Gabriel 8, Edmund 3. Healing Word 230,
      Potion of Healing 73.
  - A monster still makes one attack where its Multiattack makes more (step
    5), so the real monsters hit harder than this.

  Checked: `tests/combat` + `tests/codebase` + `tests/tools` +
  `tests/content/items`: 4618 passed, 12 failed (DI-195's two, DI-209's
  ten). After the review's fixes, `tests/combat/simulation`,
  `tests/codebase` and the command's tests again: all passed. pyright 0
  errors; 22 single-change mutants each fail a test. `code-reviewer` found
  that a monster's ranged spells (Scorching Ray) counted as made from 5 feet:
  fixed and tested. It changed no row in the campaigns' 19 encounters, so the
  numbers above stand.

- **R36 (step 5: Multiattack as data, 2026-12-30). Step 5 is done.** The user
  approved the design, the whole catalog and the files it needed outside the
  simulator, and asked for the statistics.
  - **The fields:** `MonsterAbility.attacks`, a tuple of `AttackSet(count,
    names, hp_each)`: one for "two Rend attacks", one with several names for
    "in any combination", several for a mix, `hp_each` for the Accursed
    Groups. A structured `Multiattack` writes its text from them. No stat
    block's text changed (569 compared).
  - **Where they come from:** `monster_ability_text.py`'s `read_attacks`, for
    the generator. The generated files were filled in by a script that writes
    what the generator would, as DI-156 still keeps it from running; a test
    checks every field against its text.
  - **Covered: 272 of 333 Multiattacks, and every one in the campaigns' 19
    encounters.** The other 61 make one attack, and the report names them:
    those that also use something ("and uses Roar"), leave a choice ("two
    Rend or Slam attacks"), or count by something else (a summoned spirit's
    spell level, the Hydra's heads). "It can replace one attack" isn't used.
  - **The tactic:** `MULTIATTACK_POLICY`. Each attack picks its target anew,
    so with `--finish-dying` the second can finish whom the first dropped.
    `threat` counts all the attacks as one Action.
  - **A damage type its user chooses** (Harald's Lightning, Harat's Thunder)
    is the first listed (`CHOSEN_TYPE_POLICY`): these attacks were never made
    before.
  - **Scores:** `monster_stats.py` counts the attacks from the fields. No
    homebrew score moved (56 compared); the damage per round shown, which
    isn't scored, did.
  - **Statistics** (`combat/simulation/tally.py`): the report has a table of
    each combatant's damage per round, damage dealt and taken, healing,
    Temporary Hit Points, attacks, hits, spell slots, knockouts, drops and
    whom it helped up. Counting changes no fight.
  - **100 runs each, seed 1. These are the baseline from now on.**

    | | `time_loop_pr_drunk_oxe` R35 | R36 | `goblin_warband_ambush` R35 | R36 |
    |---|---|---|---|---|
    | Party wins | 100 | 100 | 97 | 40 (1 timed out) |
    | Rounds (sd) | 4.2 (0.9) | 4.2 (0.9) | 9.9 (2.6) | 11.4 (3.1) |
    | PC deaths | Thomas 2 | Thomas 8, Maggie 1 | Kivi 94, Thum 42, Clover 34, Obmar 9, Gabriel 3 | Kivi 98, Clover 95, Thum 92, Obmar 80, Gabriel 65 |
    | Dropped to 0 | Thomas 34, Mira 107, The Cat 100 | Thomas 42, Maggie 1, Mira 107, The Cat 100 | Kivi 219, Thum 152, Clover 129, Obmar 25, Gabriel 8, Edmund 3 | Clover 183, Kivi 176, Thum 168, Obmar 150, Gabriel 96, Edmund 59 |
    | Healing Word | 39 | 32 | 230 | 225 |

    The two Goblin Hexers do the most in the ambush: 12.5 damage a round each,
    against 2.3 for a Goblin Boss.
  - **`weakest` is still the hardest default.** 40 fights each, seed 1, the
    party on `weakest`, both finishing the dying. Each cell is the party's
    wins, then PC deaths a fight:

    | Encounter | weakest, R35 | weakest, R36 | threat, R35 | threat, R36 |
    |---|---|---|---|---|
    | `time_loop_pr_square` | 28%, 2.70 | 5%, 3.00 | 10%, 3.23 | 0%, 4.00 |
    | `a_christmas_guest_old_presents` | 40%, 3.48 | 40%, 3.48 | 52%, 2.92 | 52%, 2.92 |
    | `curse_broken_horde` | 8%, 4.83 | 0%, 5.12 | 52%, 3.35 | 2%, 5.28 |
    | `cursed_harald` | 100%, 0.57 | 95%, 0.97 | 100%, 0.68 | 100%, 0.95 |
    | `goblin_warband_ambush` | 98%, 1.88 | 28%, 4.60 | 100%, 0.90 | 72%, 3.25 |

    `weakest` leaves the party 34% of the wins and costs 3.4 deaths a fight;
    `threat` 45% and 3.3. `threat` is harder in the square, as in R35. Nobody
    in the Christmas fight has a Multiattack. Harald's change is partly his
    Lightning: 98%, 0.60 with that alone.

  Checked: `tests/combat` + `tests/codebase` + `tests/tools` +
  `tests/content/items` + `tests/content/monsters` + `tests/engine/creatures`
  and the monster sheet and summon tests: 4949 passed, 12 failed (DI-195's
  two, DI-209's ten); after the last test and wording changes,
  `tests/combat/simulation`, `tests/tools` and `tests/codebase` again: all
  passed. pyright 0 errors. 48 single-change mutants: 46 fail a test, one
  loops forever, and one (the runner leaving out `next_attack`) survived until
  a test was added for it. `code-reviewer` found no bug in Multiattack; in the
  statistics it found that an attack that makes a summon vanish isn't counted,
  which needs the core and is logged. A 40-fight batch is the same with and
  without the counting, apart from the new table.
