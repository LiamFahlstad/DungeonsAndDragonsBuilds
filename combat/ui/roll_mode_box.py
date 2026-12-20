"""The boxes a d20 roll's mode is picked in (the window's free roll, the Use /
Cast dialog's): each item holds the mode, a DiceRollCondition, as its data,
and shows its text, so the label the GM reads never decides the roll
(CS-005)."""

from PyQt6.QtWidgets import QComboBox

from combat.lasting_effects.roll_modes import ROLL_MODES
from rules.dice import DiceRollCondition


def add_roll_modes(combo: QComboBox):
    """Fill `combo` with the roll modes: Neutral, Advantage, Disadvantage."""
    for mode in ROLL_MODES:
        combo.addItem(mode.value, mode)


def roll_mode_in(combo: QComboBox) -> DiceRollCondition:
    """The mode picked in a box add_roll_modes filled."""
    mode = combo.currentData()
    assert isinstance(mode, DiceRollCondition), "a box add_roll_modes filled"
    return mode
