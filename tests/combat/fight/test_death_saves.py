"""Death Saving Throws without the combat window (combat/fight/death_saves.py),
logged through a RecordingLogger.

Expected values come from the 2024 rules (Rules Glossary: Death Saving
Throw, Stable; Player's Handbook, "Damage and Healing"): a player character
at 0 Hit Points rolls a d20, 10 or higher a success and anything lower a
failure; a 1 counts as two failures, a 20 makes it regain 1 Hit Point.
Three successes make it Stable, three failures kill it, and Concentration
ends when its concentrator dies."""

import random

import pytest

from combat.fight.death_saves import (
    DeathSaveResult,
    apply_death_save,
    death_save_result,
    roll_death_save,
)
from combat.fight.fight import Fight
from combat.fight.health import ALIVE, DEAD, STABLE, death_state
from combat.fight.logger import RecordingLogger
from combat.fight.step import Step
from combat.fight.asker import ScriptedAsker
from combat.logged_actions import Action


def _dying(**extra) -> dict:
    """A player character at 0 Hit Points, so Unconscious."""
    return {
        "name": "Kivi",
        "hp": 0,
        "max_hp": 20,
        "_is_player": True,
        "conditions": ["Unconscious"],
        **extra,
    }


def _step(*chars: dict, logger: RecordingLogger | None = None) -> Step:
    return Step(
        Fight(characters=list(chars)), logger or RecordingLogger(), ScriptedAsker()
    )


@pytest.mark.parametrize(
    "d20, result",
    [
        (1, DeathSaveResult.TWO_FAILURES),
        (2, DeathSaveResult.FAILURE),
        (9, DeathSaveResult.FAILURE),
        (10, DeathSaveResult.SUCCESS),
        (19, DeathSaveResult.SUCCESS),
        (20, DeathSaveResult.REGAIN_HIT_POINT),
    ],
)
def test_each_band_of_the_d20_gives_its_result(d20, result):
    assert death_save_result(d20) is result


@pytest.mark.parametrize("d20", [0, 21])
def test_a_number_off_the_d20_is_refused(d20):
    with pytest.raises(ValueError):
        death_save_result(d20)


def test_a_failure_counts_one_and_a_1_counts_two():
    kivi = _dying()
    step = _step(kivi)
    apply_death_save(step, kivi, DeathSaveResult.FAILURE)
    assert kivi["death_saves_fail"] == 1
    apply_death_save(step, kivi, DeathSaveResult.TWO_FAILURES)
    assert kivi["death_saves_fail"] == 3
    assert death_state(kivi) == DEAD


def test_three_successes_make_it_stable():
    kivi = _dying()
    logger = RecordingLogger()
    step = _step(kivi, logger=logger)
    for _ in range(3):
        apply_death_save(step, kivi, DeathSaveResult.SUCCESS)
    assert death_state(kivi) == STABLE
    assert logger.lines[-1].action == Action.DEATH_SAVE_SUCCESS


def test_a_20_regains_1_hit_point():
    kivi = _dying(death_saves_fail=2)
    step = _step(kivi)
    apply_death_save(step, kivi, DeathSaveResult.REGAIN_HIT_POINT)
    assert kivi["hp"] == 1
    assert "Unconscious" not in kivi["conditions"]
    assert death_state(kivi) == ALIVE


def test_the_third_failure_ends_concentration():
    kivi = _dying(death_saves_fail=2, conditions=["Unconscious", "Concentrating"])
    step = _step(kivi)
    apply_death_save(step, kivi, DeathSaveResult.FAILURE)
    assert death_state(kivi) == DEAD
    assert "Concentrating" not in kivi["conditions"]


def test_a_failure_short_of_death_keeps_concentration():
    kivi = _dying(conditions=["Unconscious", "Concentrating"])
    apply_death_save(_step(kivi), kivi, DeathSaveResult.FAILURE)
    assert "Concentrating" in kivi["conditions"]


def test_a_creature_that_isnt_dying_makes_none():
    stable = _dying(death_saves_success=3)
    logger = RecordingLogger()
    step = _step(stable, logger=logger)
    apply_death_save(step, stable, DeathSaveResult.FAILURE)
    assert stable.get("death_saves_fail", 0) == 0
    assert logger.lines == []
    assert roll_death_save(step, stable) is None


def test_a_rolled_death_save_takes_the_d20s_result(monkeypatch):
    kivi = _dying()
    monkeypatch.setattr(random, "randint", lambda low, high: 1)
    assert roll_death_save(_step(kivi), kivi) is DeathSaveResult.TWO_FAILURES
    assert kivi["death_saves_fail"] == 2
