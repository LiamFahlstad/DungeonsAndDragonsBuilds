"""What the rules do by themselves as a monster's turn starts, Qt-free: it
regains its Legendary Action uses, and rolls to recharge each Recharge
action it has spent. Passing a turn (the combat window's
TurnsMixin._pass_turn) calls start_monster_turn for each member of the
turn starting."""

import random

from rules.dice import Die
from rules.numbers import LEGENDARY_ACTIONS_PER_ROUND

from .health import is_dead
from .monster_actions import MonsterAction, monster_actions
from .step import Step


def start_monster_turn(step: Step, char: dict, *, monsters_roll: bool):
    """As char's turn starts, its Legendary Action uses come back and each
    spent Recharge action is rolled for, each a line for the turn column
    (StepResult.turn_notes), named for char when its turn is a group's. A
    recharge is rolled when `monsters_roll` (the setting
    monsters_roll_turn_dice), logged when it comes back; with it off, the
    line reminds the GM to roll it at the table. A dead creature gets
    neither."""
    if is_dead(char):
        return
    notes = step.result.turn_notes
    name = f"{char['name']}: " if len(step.fight.current_turn_group()) > 1 else ""
    if char.get("legendary_actions_left", LEGENDARY_ACTIONS_PER_ROUND) < (
        LEGENDARY_ACTIONS_PER_ROUND
    ):
        char["legendary_actions_left"] = LEGENDARY_ACTIONS_PER_ROUND
        notes.append(f"{name}Legendary actions back to {LEGENDARY_ACTIONS_PER_ROUND}")
    spent = char.get("spent_abilities", {})
    for _, actions in monster_actions(char):
        for action in actions:
            if action.recharge_on is None or action.name not in spent:
                continue
            if not monsters_roll:
                # Rolled at the table: ↺ on its card makes it ready.
                notes.append(
                    f"{name}{action.name}: roll its recharge (a d6 of"
                    f" {action.recharge_on} or more), ↺ if it comes back"
                )
                continue
            roll = _recharge_roll(step, char, action)
            if roll >= action.recharge_on:
                del spent[action.name]
                text = f"{action.name} recharged (rolled {roll})"
                step.log(f"{char['name']}'s {text}", character=char["name"])
            else:
                text = f"{action.name} not recharged (rolled {roll})"
            notes.append(f"{name}{text}")


def _recharge_roll(step: Step, char: dict, action: MonsterAction) -> int:
    """The d6 for action on this turn, kept in char's "_recharge_rolls":
    undoing the turn and passing it again gets the same one, so a failed
    recharge has no second chance. It's an underscore key so undo leaves
    it alone."""
    rolls = char.setdefault("_recharge_rolls", {})
    turn = (step.fight.round_number, step.fight.current_turn_idx, action.name)
    if turn not in rolls:
        rolls[turn] = random.randint(1, Die.D6)
    return rolls[turn]
