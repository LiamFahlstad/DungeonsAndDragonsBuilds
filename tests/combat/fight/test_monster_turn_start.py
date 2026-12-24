"""What a monster's turn start does by itself, without the combat window
(combat/fight/turn_start.py's start_monster_turn), logged through a
RecordingLogger.

Expected values are the stat blocks' rules: an action marked "Recharge 5–6"
comes back when the d6 rolled at the start of each of the monster's turns
shows 5 or 6, and stays spent on 1–4; a legendary monster "regains all
expended uses at the start of each of its turns" (3 uses). A per-day ability
("1/Day") doesn't recharge. A dead creature gets neither (as the combat
window had it). With the dice rolled at the table, the GM is reminded to
roll the recharge."""

import random

import pytest

from combat.fight.asker import ScriptedAsker
from combat.fight.fight import Fight
from combat.fight.logger import RecordingLogger
from combat.fight.step import Step
from combat.fight.turn_start import start_monster_turn
from combat.turns import Phase
from engine.creatures.monster_abilities import MonsterAbility
from rules.numbers import LEGENDARY_ACTIONS_PER_ROUND

BREATH = MonsterAbility(
    "Fire Breath (Recharge 5\N{EN DASH}6)", "Fire in a 30-foot Cone.", recharge=5
)
SCREECH = MonsterAbility("Screech (1/Day)", "Each creature is Frightened.", per_day=1)


def _monster(name: str = "Dragon", **fields) -> dict:
    char = {"name": name, "hp": 20, "max_hp": 20, "conditions": []}
    char.update(actions=[BREATH, SCREECH], **fields)
    return char


def _no_roll(low: int, high: int) -> int:
    pytest.fail("nothing should be rolled")


def _kept_roll(char: dict, roll: int):
    """The d6 kept for char's Fire Breath on the first turn of round 1, as a
    turn undone and passed again finds it."""
    char["_recharge_rolls"] = {(1, 0, BREATH.name): roll}


def _step(*chars: dict, logger: RecordingLogger | None = None) -> Step:
    """A fight of chars in that order, on the first one's turn of round 1;
    chars with the same "initiative_group" take it together."""
    fight = Fight(
        characters=list(chars), initiative_order=list(chars), phase=Phase.COMBAT
    )
    return Step(fight, logger or RecordingLogger(), ScriptedAsker())


@pytest.mark.parametrize("roll", [5, 6])
def test_a_spent_recharge_comes_back_on_5_or_6(roll):
    dragon = _monster(spent_abilities={BREATH.name: 1})
    _kept_roll(dragon, roll)
    logger = RecordingLogger()
    step = _step(dragon, logger=logger)
    start_monster_turn(step, dragon, monsters_roll=True)
    assert dragon["spent_abilities"] == {}
    assert step.result.turn_notes == [f"{BREATH.name} recharged (rolled {roll})"]
    assert logger.texts == [f"Dragon's {BREATH.name} recharged (rolled {roll})"]
    assert logger.lines[0].character == "Dragon"


def test_a_spent_recharge_stays_spent_on_4():
    dragon = _monster(spent_abilities={BREATH.name: 1})
    _kept_roll(dragon, 4)
    logger = RecordingLogger()
    step = _step(dragon, logger=logger)
    start_monster_turn(step, dragon, monsters_roll=True)
    assert dragon["spent_abilities"] == {BREATH.name: 1}
    assert step.result.turn_notes == [f"{BREATH.name} not recharged (rolled 4)"]
    assert logger.texts == []


def test_the_turns_roll_is_kept_so_passing_it_again_rolls_the_same(monkeypatch):
    dragon = _monster(spent_abilities={BREATH.name: 1})
    monkeypatch.setattr(random, "randint", lambda low, high: 4)
    start_monster_turn(_step(dragon), dragon, monsters_roll=True)
    # The turn undone and passed again: a second roll would have come back.
    monkeypatch.setattr(random, "randint", lambda low, high: 6)
    step = _step(dragon)
    start_monster_turn(step, dragon, monsters_roll=True)
    assert dragon["spent_abilities"] == {BREATH.name: 1}
    assert step.result.turn_notes == [f"{BREATH.name} not recharged (rolled 4)"]


def test_the_recharge_die_is_a_d6(monkeypatch):
    dragon = _monster(spent_abilities={BREATH.name: 1})
    asked = []

    def roll(low: int, high: int) -> int:
        asked.append((low, high))
        return high

    monkeypatch.setattr(random, "randint", roll)
    start_monster_turn(_step(dragon), dragon, monsters_roll=True)
    assert asked == [(1, 6)]


def test_rolled_at_the_table_the_gm_is_reminded(monkeypatch):
    dragon = _monster(spent_abilities={BREATH.name: 1})
    monkeypatch.setattr(random, "randint", _no_roll)
    logger = RecordingLogger()
    step = _step(dragon, logger=logger)
    start_monster_turn(step, dragon, monsters_roll=False)
    assert dragon["spent_abilities"] == {BREATH.name: 1}
    assert step.result.turn_notes == [
        f"{BREATH.name}: roll its recharge (a d6 of 5 or more), ↺ if it comes back"
    ]
    assert logger.texts == []
    assert "_recharge_rolls" not in dragon


def test_a_per_day_ability_doesnt_recharge(monkeypatch):
    dragon = _monster(spent_abilities={SCREECH.name: 1})
    monkeypatch.setattr(random, "randint", _no_roll)
    step = _step(dragon)
    start_monster_turn(step, dragon, monsters_roll=True)
    assert dragon["spent_abilities"] == {SCREECH.name: 1}
    assert step.result.turn_notes == []


def test_expended_legendary_action_uses_all_come_back():
    dragon = _monster(legendary_actions_left=1)
    step = _step(dragon)
    start_monster_turn(step, dragon, monsters_roll=True)
    assert dragon["legendary_actions_left"] == LEGENDARY_ACTIONS_PER_ROUND == 3
    assert step.result.turn_notes == ["Legendary actions back to 3"]


def test_nothing_expended_notes_nothing():
    dragon = _monster(legendary_actions_left=LEGENDARY_ACTIONS_PER_ROUND)
    step = _step(dragon)
    start_monster_turn(step, dragon, monsters_roll=True)
    assert step.result.turn_notes == []


def test_legendary_uses_are_noted_before_the_recharges():
    dragon = _monster(legendary_actions_left=0, spent_abilities={BREATH.name: 1})
    _kept_roll(dragon, 2)
    step = _step(dragon)
    start_monster_turn(step, dragon, monsters_roll=True)
    assert step.result.turn_notes == [
        "Legendary actions back to 3",
        f"{BREATH.name} not recharged (rolled 2)",
    ]


def test_in_a_groups_turn_each_note_names_its_monster():
    first = _monster("Wyrmling A", initiative_group="Wyrmlings")
    second = _monster(
        "Wyrmling B",
        initiative_group="Wyrmlings",
        legendary_actions_left=0,
        spent_abilities={BREATH.name: 1},
    )
    _kept_roll(second, 6)
    step = _step(first, second)
    start_monster_turn(step, second, monsters_roll=True)
    assert step.result.turn_notes == [
        "Wyrmling B: Legendary actions back to 3",
        f"Wyrmling B: {BREATH.name} recharged (rolled 6)",
    ]


def test_a_dead_monster_gets_nothing_back(monkeypatch):
    dragon = _monster(hp=0, legendary_actions_left=0, spent_abilities={BREATH.name: 1})
    monkeypatch.setattr(random, "randint", _no_roll)
    logger = RecordingLogger()
    step = _step(dragon, logger=logger)
    start_monster_turn(step, dragon, monsters_roll=True)
    assert dragon["legendary_actions_left"] == 0
    assert dragon["spent_abilities"] == {BREATH.name: 1}
    assert step.result.turn_notes == []
    assert logger.texts == []
