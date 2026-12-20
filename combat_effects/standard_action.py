"""The names of the actions every creature can take (Rules Glossary, Combat >
Actions). Its own module so both standard_actions.py (what taking each does)
and combat_modifiers.py (Movement.after) can use it without importing each
other."""

from enum import StrEnum


class StandardAction(StrEnum):
    """A standard action, by its rules name. A member is its name as text,
    so it compares equal to the badge names logs and combat dicts hold."""

    DODGE = "Dodge"
    DASH = "Dash"
    DISENGAGE = "Disengage"
    HELP = "Help"
    HIDE = "Hide"
    READY = "Ready"
    INFLUENCE = "Influence"
    SEARCH = "Search"
    STUDY = "Study"
    UTILIZE = "Utilize"
