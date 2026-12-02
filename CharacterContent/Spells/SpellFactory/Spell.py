"""Moved to Model/Content/Spell.py (Notes/spell-identity-plan.md, step 2).
This re-export keeps the old import path working until the plan's
codemod (step 5) rewrites the imports."""

from Model.Content.Spell import (
    UPCAST_OPTION_NAMES,
    Spell,
)

__all__ = [
    "UPCAST_OPTION_NAMES",
    "Spell",
]
