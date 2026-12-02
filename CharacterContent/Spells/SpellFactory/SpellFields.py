"""Moved to Model/Content/SpellFields.py (Notes/spell-identity-plan.md, step 2).
This re-export keeps the old import path working until the plan's
codemod (step 5) rewrites the imports."""

from Model.Content.SpellFields import (
    FEET_PER_MILE,
    CastingTime,
    Area,
    Range,
    Components,
    Duration,
)

__all__ = [
    "FEET_PER_MILE",
    "CastingTime",
    "Area",
    "Range",
    "Components",
    "Duration",
]
