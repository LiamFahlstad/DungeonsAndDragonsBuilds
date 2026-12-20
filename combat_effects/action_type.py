"""The action economy cost of using a feature. Its own module so both
feature.py (FeatureActivation) and combat_effect.py can use it without
importing each other; feature.py re-exports it, so the usual import is
`from engine.features.feature import ActionType`."""

from enum import Enum


class ActionType(str, Enum):
    """Action economy cost to activate a feature."""

    ACTION = "action"
    BONUS_ACTION = "bonus_action"
    REACTION = "reaction"
    # None at all: part of another action (Fleet Step's Step of the Wind,
    # right after another Bonus Action). A CombatEffect's action_type of None
    # means "its source's action", so "no action" needs a value of its own.
    NO_ACTION = "no_action"
