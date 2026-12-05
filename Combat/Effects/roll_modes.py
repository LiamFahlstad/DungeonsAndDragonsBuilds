"""A d20 roll's mode as the combat code passes it: Core's DiceRollCondition
(CS-005). Text only at the edges: a box or a log line shows the mode's
`.value` ("Advantage"), and a lasting effect's saved repeat save keeps its
modes as text (active_effects.py), read back with saved_mode. Qt-free."""

from Core.Definitions import DiceRollCondition
from Model.Content.CombatModifiers import RollMode

NEUTRAL = DiceRollCondition.NEUTRAL
ADVANTAGE = DiceRollCondition.ADVANTAGE
DISADVANTAGE = DiceRollCondition.DISADVANTAGE
# The modes a roll can be asked for with, in the order the UI's boxes list
# them.
ROLL_MODES = (NEUTRAL, ADVANTAGE, DISADVANTAGE)
# What older records say for a straight roll.
_OLD_NEUTRAL = ("Normal", "")


def mode_of(modifier_mode: RollMode) -> DiceRollCondition:
    """The roll mode a modifier's RollMode (Advantage or Disadvantage)
    gives."""
    return DiceRollCondition(modifier_mode.value)


def saved_mode(text: str | None) -> DiceRollCondition:
    """A mode as a saved record keeps it: its text, which "Normal" (or
    nothing) is in older records for a straight roll."""
    return NEUTRAL if text is None or text in _OLD_NEUTRAL else DiceRollCondition(text)


def _and(labels: list[str]) -> str:
    if len(labels) == 1:
        return labels[0]
    return f"{', '.join(labels[:-1])} and {labels[-1]}"


def combine_modes(
    mode: DiceRollCondition, given: list[tuple[str, RollMode]]
) -> tuple[DiceRollCondition, list[str]]:
    """`mode` (the one asked for) with the modes `given`, by what gives each:
    Advantage and Disadvantage cancel out however many of each there are.
    Returns the mode and the notes saying why it changed."""
    if not given:
        return mode, []
    modes = {mode_of(m) for _, m in given} | ({mode} - {NEUTRAL})
    notes = [f"{label}: {m.value}" for label, m in given]
    if len(modes) == 1:
        return modes.pop(), notes
    if mode is not NEUTRAL and all(mode_of(m) is not mode for _, m in given):
        # Only the asked-for mode is gone: "Restrained: Disadvantage,
        # cancelling Advantage".
        theirs = given[0][1].value
        labels = _and([label for label, _ in given])
        return NEUTRAL, [f"{labels}: {theirs}, cancelling {mode.value}"]
    return NEUTRAL, [*notes, "Advantage and Disadvantage cancel out"]
