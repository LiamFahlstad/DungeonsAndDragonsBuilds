"""The saves a creature makes as its turn ends, without the combat window
(combat/fight/repeat_saves.py's end_of_turn_saves), logged through a
RecordingLogger.

Expected values are the 2024 rules: Hold Person's target "repeats the save,
ending the spell on itself on a success" at the end of each of its turns;
Sleep's target is Incapacitated "until the end of its next turn, at which
point it must repeat the save. If the target fails the second save, the
target has the Unconscious condition". A dead creature makes none (as the
combat window had it). A player rolls their own dice, so the GM is reminded
of their save."""

from combat.fight.asker import ScriptedAsker
from combat.fight.fight import Fight
from combat.fight.logger import RecordingLogger
from combat.fight.repeat_saves import end_of_turn_saves, reminder
from combat.fight.step import Step, StepResult
from combat.lasting_effects.active_effects import (
    ActiveEffect,
    find_effect,
    set_repeat_save,
)
from combat.turns import Phase
from rules.abilities import Ability
from rules.dice import DiceRollCondition

DC = 13
HIGH_ROLL = 20  # beats the DC
LOW_ROLL = 1  # misses it


def _monster(name: str, *conditions: str) -> dict:
    return {"name": name, "hp": 20, "max_hp": 20, "conditions": list(conditions)}


def _held(char: dict, condition: str = "Paralyzed") -> dict:
    """char repeats a Wisdom save against `condition` at each turn's end
    (Hold Person's)."""
    set_repeat_save(
        char, condition, Ability.WISDOM, DC, DiceRollCondition.NEUTRAL, False, []
    )
    return char


def _asleep(char: dict) -> dict:
    """char repeats Sleep's Wisdom save once, Unconscious if it fails."""
    set_repeat_save(
        char,
        "Incapacitated",
        Ability.WISDOM,
        DC,
        DiceRollCondition.NEUTRAL,
        False,
        [],
        on_fail=["Unconscious"],
    )
    return char


def _effect(char: dict, name: str) -> ActiveEffect:
    """char's lasting effect `name`, which the test has put on it."""
    effect = find_effect(char, name)
    assert effect is not None
    return effect


def _kept_roll(char: dict, condition: str, total: int):
    """The roll kept for char's save on the first turn of round 1, as a turn
    undone and passed again finds it."""
    char["_repeat_rolls"] = {(1, 0, condition, "WIS"): total}


def _step(*chars: dict, logger: RecordingLogger | None = None, shows=None) -> Step:
    """A fight of chars in that order, on the first one's turn of round 1."""
    fight = Fight(
        characters=list(chars), initiative_order=list(chars), phase=Phase.COMBAT
    )
    return Step(fight, logger or RecordingLogger(), ScriptedAsker(), shows=shows)


def _texts(step: Step) -> list[str]:
    logger = step.logger
    assert isinstance(logger, RecordingLogger)
    return logger.texts


def test_a_monster_that_saves_ends_the_condition():
    goblin = _held(_monster("Goblin", "Paralyzed"))
    _kept_roll(goblin, "Paralyzed", HIGH_ROLL)
    step = _step(goblin)

    end_of_turn_saves(step, goblin, monsters_roll=True)

    assert "Paralyzed" not in goblin["conditions"]
    assert len(step.result.turn_notes) == 1
    assert "Paralyzed" in step.result.turn_notes[0]
    assert _texts(step)  # how it went is logged


def test_a_monster_that_fails_keeps_the_condition():
    goblin = _held(_monster("Goblin", "Paralyzed"))
    _kept_roll(goblin, "Paralyzed", LOW_ROLL)
    step = _step(goblin)

    end_of_turn_saves(step, goblin, monsters_roll=True)

    assert goblin["conditions"] == ["Paralyzed"]
    assert _effect(goblin, "Paralyzed")["repeat_save"] is not None
    assert len(step.result.turn_notes) == 1


def test_a_roll_is_kept_for_the_same_turn_passed_again():
    """An undone turn passed again rolls the same: the first pass keeps its
    total under the turn and the save, and the second pass uses it."""
    goblin = _held(_monster("Goblin", "Paralyzed"))
    first = _step(goblin)

    end_of_turn_saves(first, goblin, monsters_roll=True)

    kept = goblin["_repeat_rolls"]
    assert list(kept) == [(1, 0, "Paralyzed", "WIS")]
    again = _held(_monster("Goblin", "Paralyzed"))
    again["_repeat_rolls"] = dict(kept)
    second = _step(again)
    end_of_turn_saves(second, again, monsters_roll=True)
    assert second.result.turn_notes == first.result.turn_notes


def test_a_player_is_reminded_to_roll_at_the_table():
    fighter = _held(_monster("Fighter", "Paralyzed"))
    fighter["_is_player"] = True
    step = _step(fighter)

    end_of_turn_saves(step, fighter, monsters_roll=True)

    effect = _effect(fighter, "Paralyzed")
    assert step.result.turn_notes == [reminder(fighter, effect)]
    assert fighter["conditions"] == ["Paralyzed"]
    assert _texts(step) == []
    assert "_repeat_rolls" not in fighter


def test_a_monster_is_reminded_when_monsters_dont_roll():
    goblin = _held(_monster("Goblin", "Paralyzed"))
    step = _step(goblin)

    end_of_turn_saves(step, goblin, monsters_roll=False)

    effect = _effect(goblin, "Paralyzed")
    assert step.result.turn_notes == [reminder(goblin, effect)]
    assert _texts(step) == []


def test_sleeps_save_is_made_only_when_escalating():
    """Sleep's second save comes before its Incapacitated runs out at the
    turn's end, so it's made in the escalating pass and not the other;
    Hold Person's is the other way round."""
    goblin = _asleep(_held(_monster("Goblin", "Paralyzed", "Incapacitated")))
    goblin["_is_player"] = True  # reminders, so nothing ends between passes
    sleep = _effect(goblin, "Incapacitated")
    hold = _effect(goblin, "Paralyzed")

    escalating = _step(goblin)
    end_of_turn_saves(escalating, goblin, monsters_roll=True, escalating=True)
    other = _step(goblin)
    end_of_turn_saves(other, goblin, monsters_roll=True)

    assert escalating.result.turn_notes == [reminder(goblin, sleep)]
    assert other.result.turn_notes == [reminder(goblin, hold)]


def test_failing_sleeps_second_save_makes_it_unconscious():
    goblin = _asleep(_monster("Goblin", "Incapacitated"))
    _kept_roll(goblin, "Incapacitated", LOW_ROLL)
    step = _step(goblin)

    end_of_turn_saves(step, goblin, monsters_roll=True, escalating=True)

    assert "Unconscious" in goblin["conditions"]
    again = _step(goblin)
    end_of_turn_saves(again, goblin, monsters_roll=True, escalating=True)
    assert again.result.turn_notes == []  # the save is made only once


def test_a_dead_creature_makes_no_save():
    goblin = _held(_monster("Goblin", "Paralyzed"))
    goblin["hp"] = 0
    step = _step(goblin)

    end_of_turn_saves(step, goblin, monsters_roll=True)

    assert step.result.turn_notes == []
    assert _texts(step) == []


def test_a_save_whose_condition_already_ended_is_dropped():
    goblin = _held(_monster("Goblin", "Paralyzed"))
    goblin["conditions"].remove("Paralyzed")
    step = _step(goblin)

    end_of_turn_saves(step, goblin, monsters_roll=True)

    assert step.result.turn_notes == []
    effect = find_effect(goblin, "Paralyzed")
    assert effect is None or effect["repeat_save"] is None


def test_each_save_is_shown_before_the_next_is_logged():
    """Held twice over, the Goblin saves against each: each save's line and
    note are handed to the window before the next save is logged."""
    goblin = _held(_held(_monster("Goblin", "Paralyzed", "Frightened")), "Frightened")
    goblin["_repeat_rolls"] = {
        (1, 0, "Paralyzed", "WIS"): LOW_ROLL,
        (1, 0, "Frightened", "WIS"): LOW_ROLL,
    }
    logger = RecordingLogger()
    shown: list[tuple[int, list[str]]] = []

    def shows(result: StepResult) -> str:
        shown.append((len(logger.texts), list(result.turn_notes)))
        return ""

    step = _step(goblin, logger=logger, shows=shows)

    end_of_turn_saves(step, goblin, monsters_roll=True)

    assert [logged for logged, _ in shown] == [1, 2]
    assert all(len(notes) == 1 for _, notes in shown)
    assert step.result.turn_notes == []
