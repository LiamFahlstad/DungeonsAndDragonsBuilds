# Rolled at the table (Phase 8, new, 2026-11-11)

Part of the [combat effects plan](README.md).

The user (Decision 15): extra damage like Hunter's Mark should be "rollable
in real life", and so should everything else that's rolled. Players roll
their own dice; the simulator rolling for them is a convenience. Design
principle 13 is the rule; this is where each roll stands.

## Every roll, and how it's made at the table

| Roll | Rolled by | At the table | State |
|---|---|---|---|
| Initiative as the fight starts | the setup rows' Roll buttons | each row's box | already |
| A summon's initiative mid-fight | `_roll_into_turn_order` | the card's Set initiative... (anyone's, in a fight) | **built** (8.4) |
| A monster's attack and damage, main window | its action button (`_roll_action`) | the Attack roll and Damage fields; the rolled damage lands in the Damage field, which can be changed before Enter | already |
| A hit's extra damage, main window | the action button adds it to the Damage field; a typed hit says "+1d6 Force (Pirate's Hunter's Mark)" (Q27) | change the Damage field, or type it with the damage ("7 sl + 4 fo") | already |
| Attack rolls, saves and damage in the Custom Effect dialog | `_apply_custom_effect` | a box per target, and the Damage field | already |
| A hit's extra damage in the dialog | `_with_hit_extras` | a box under its target's row, per thing that gives it | **built** (8.1) |
| What modifiers add to a roll (Bless's 1d4, cover's +2) | `roll_bonuses` | in the total typed; the target's row says what to add (Decision 4) | already |
| Times copies after the first (Scorching Ray's second and third rays) | `repeated()` | a roll per copy in each box ("17, 9, nat 20"); blank or missing ones roll | **built** (8.5) |
| A fired row's damage, save and conditions (Hellish Rebuke) | `_use_trigger` → `_apply_row` | the pop-up's Edit... opens the dialog with it picked | already |
| A fired row's damage reduction (Deflect Attacks, Stone's Endurance) | `_before_hit` | a box beside its checkbox in the pop-up | **built** (8.2) |
| Hit Points a badge gives as a turn starts (Heroism) | `turn_triggers.py`'s `turn_triggers` | dice from a player's badge, or a monster's with `monsters_roll_turn_dice` off: a turn-column button opening the dialog; a number is given by itself | **built** (8.6) |
| A badge's Hit Point maximum with dice (Heroes' Feast's 2d10) | rolled as the badge is given (R85) | the dialog's Hit Point maximum box: one total, or one per target | **built** (8.6) |
| A monster's recharge | `turn_start.py`'s `start_monster_turn` | `monsters_roll_turn_dice` off: a reminder, and ↺ makes the action ready | **built** (8.3) |
| A monster's repeat save | `repeat_saves.py`'s `end_of_turn_saves` | `monsters_roll_turn_dice` off: a reminder, as a player's | **built** (8.3) |
| A monster's Concentration save | `_ask_concentration_saves` | `monsters_roll_concentration` off (the default): on its card | already |
| A player's repeat, Concentration and death saves | nothing | reminders and card buttons | already |
| A badge's turn-end damage (Spirit Guardians) | its turn-column button opens the dialog | the dialog's boxes | already |

The free d20 roller under the turn panel is a convenience, not a rules
roll, and stays as it is.

## Steps

| # | Step | Done when |
|---|---|---|
| 8.1 | **Done** (R115-R117). `CustomEffect.typed_extras` (by target, then by what gives it); `hit_plan(..., rolled)` and `HitPlan.at_table`; a box under each target's attack row for each extra a hit on it deals. | Hunter's Mark typed as 3 deals 5 + 3 with no d6 rolled and logs "+3 Force (rolled at the table)"; a typed 4 joins a typed damage total of 7; 0 leaves it out; on a Critical Hit it isn't doubled; a blank under a typed total is logged as not rolled; the box goes with an attack roll's hit only; with Times, the first copy takes it; the dialog fits 600 high with eight targets under Divine Favor |
| 8.2 | **Done** (R118). A box for a fired row's own roll in the trigger pop-up (`TriggerChoice.rolled`). | Deflect Attacks typed as 11 takes 11 off a 13 hit without rolling, logged "(1d10 + 8, rolled at the table)"; "7 + 8" reads as 15; blank rolls |
| 8.3 | **Done** (R119). The setting `monsters_roll_turn_dice` (on by default, the old behaviour). | Off: a spent recharge action stays spent with a reminder and no d6 rolled; a monster's repeat save is a reminder and its condition stays; the Settings dialog still fits 600 high |
| 8.4 | **Done** (R120). Set initiative... on a card (Q58). | The Tiger's 10 set to 20 puts it first and it's still the Pirate's turn; the current turn's own moves and keeps the turn; one undo puts it back; the card menu asks and sets it; nothing to set before the fight |
| 8.5 | **Done** (R121). A roll per Times copy in each box (Q59). | Times 2 with "nat 1, nat 20" misses, then lands a Critical Hit with the extra typed for it (", 5"); "nat 1" alone rolls the second; "17, 9" with Times 1 is refused |
| 8.6 | **Done** (R122, R123). A rolled Hit Point maximum box; a player's dice Hit Points at a turn's start as a button (Q60). | Heroes' Feast typed as 12 raises the maximum by 12 with nothing rolled; the box is hidden for a pick without one; Heroism with 1d4 on a player gives nothing by itself and leaves a turn-column button |
| 8.7 | **Done** (R124). `tests/codebase/test_roll_sites.py` (Q61). | Every call of a rolling function is listed with its way to the table; a new one, or a listed one gone, fails |
