"""Death Saving Throws, Qt-free (2024 rules: the Rules Glossary's Death
Saving Throw, and the Player's Handbook's "Damage and Healing" it points
to). A dying creature rolls a d20 at the start of its turn: 10 or higher is
a success, anything lower a failure; a 1 counts as two failures, and a 20
makes it regain 1 Hit Point instead. Three successes make it Stable, three
failures kill it (health.py keeps the counts).

What a result does is apply_death_save: counted, logged, a 20's Hit Point
regained, and what dying ends. The combat card's buttons call it with the
result the GM rolled at the table; roll_death_save rolls the d20 here, for
a fight with no GM (the headless simulator)."""

import random
from enum import Enum

from combat.logged_actions import Action
from rules.dice import Die

from .cascade import heal_target, remove_condition
from .health import (
    DEATH_SAVES_TO_END,
    DYING,
    death_state,
    fail_death_save,
    succeed_death_save,
)
from .step import Step
from .summons import summons_die_with

# A Death Saving Throw has no ability: a d20 against DC 10.
DEATH_SAVE_DC = 10
# The two faces with a rule of their own.
_TWO_FAILURES_ROLL = 1
_REGAIN_HIT_POINT_ROLL = Die.D20


class DeathSaveResult(Enum):
    """What one Death Saving Throw comes out as."""

    TWO_FAILURES = "two failures"  # a 1 on the d20
    FAILURE = "failure"
    SUCCESS = "success"
    REGAIN_HIT_POINT = "regain 1 Hit Point"  # a 20 on the d20


def death_save_result(d20: int) -> DeathSaveResult:
    """What a Death Saving Throw with `d20` on the die comes out as: a 1 two
    failures, 2-9 a failure, 10-19 a success, a 20 1 Hit Point regained.
    Raises ValueError for a number that isn't a face of a d20."""
    if not _TWO_FAILURES_ROLL <= d20 <= Die.D20:
        raise ValueError(f"a d20 shows 1 to 20, not {d20}")
    if d20 == _TWO_FAILURES_ROLL:
        return DeathSaveResult.TWO_FAILURES
    if d20 == _REGAIN_HIT_POINT_ROLL:
        return DeathSaveResult.REGAIN_HIT_POINT
    if d20 >= DEATH_SAVE_DC:
        return DeathSaveResult.SUCCESS
    return DeathSaveResult.FAILURE


def roll_death_save(step: Step, char: dict) -> DeathSaveResult | None:
    """char, dying, rolls its Death Saving Throw and takes the result
    (apply_death_save), which is returned; None, with nothing rolled, for
    a creature that isn't dying."""
    if death_state(char) != DYING:
        return None
    result = death_save_result(random.randint(1, Die.D20))
    apply_death_save(step, char, result)
    return result


def apply_death_save(step: Step, char: dict, result: DeathSaveResult):
    """char's Death Saving Throw comes out as `result`: counted, logged, a
    20's Hit Point regained, and, when it's the third failure, what dying
    ends (end_with_death). Nothing happens to a creature that isn't dying;
    the card of one that is is redrawn, whatever the result."""
    if death_state(char) != DYING:
        return
    if result is DeathSaveResult.FAILURE:
        _fail(step, char)
    elif result is DeathSaveResult.TWO_FAILURES:
        _fail_twice(step, char)
    elif result is DeathSaveResult.SUCCESS:
        _succeed(step, char)
    else:
        _regain_hit_point(step, char)
    step.result.change(char)


def end_with_death(step: Step, char: dict):
    """What char's death ends with it: its Concentration, and the summons
    that drop with it (summons.py's summons_die_with)."""
    if "Concentrating" in char.get("conditions", []):
        remove_condition(step, char, "Concentrating", source=char)
    summons_die_with(step, char)


def _fail(step: Step, char: dict):
    """char fails one Death Saving Throw."""
    name = char["name"]
    newly_dead = fail_death_save(char)
    if newly_dead:
        text = f"{name} has died ({DEATH_SAVES_TO_END} failed death saves)"
    else:
        text = (
            f"{name} fails a death save"
            f" ({char['death_saves_fail']}/{DEATH_SAVES_TO_END} fails)"
        )
    # The replay (combat/fight/replay.py) reads a bool here: one failure.
    step.log(text, character=name, action=Action.DEATH_SAVE_FAIL, value=newly_dead)
    if newly_dead:
        end_with_death(step, char)


def _fail_twice(step: Step, char: dict):
    """char rolls a 1 on a Death Saving Throw: two failures."""
    name = char["name"]
    failures = 2
    newly_dead = fail_death_save(char, failures=failures)
    died = " and dies" if newly_dead else ""
    step.log(
        f"{name} rolls a 1 on a death save: two failures"
        f" ({char['death_saves_fail']}/{DEATH_SAVES_TO_END} fails){died}",
        character=name,
        action=Action.DEATH_SAVE_FAIL,
        # The replay (combat/fight/replay.py) reads the failures from it.
        value={
            "newly_dead": newly_dead,
            "failures": failures,
            "ends_stable": False,
            "massive": False,
            "target_name": name,
        },
    )
    if newly_dead:
        end_with_death(step, char)


def _succeed(step: Step, char: dict):
    """char succeeds on one Death Saving Throw."""
    name = char["name"]
    if succeed_death_save(char):
        text = f"{name} stabilizes ({DEATH_SAVES_TO_END} successful death saves)"
    else:
        text = (
            f"{name} succeeds a death save"
            f" ({char['death_saves_success']}/{DEATH_SAVES_TO_END} successes)"
        )
    step.log(text, character=name, action=Action.DEATH_SAVE_SUCCESS, value=None)


def _regain_hit_point(step: Step, char: dict):
    """char rolls a 20 on a Death Saving Throw and regains 1 Hit Point."""
    step.log(f"{char['name']} rolls a 20 on a death save", character=char["name"])
    heal_target(step, char, 1, source=None)
