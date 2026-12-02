"""Moved to Model/Content/ClassSpell.py (Notes/spell-identity-plan.md, step 2).
This re-export keeps the old import path working until the plan's
codemod (step 5) rewrites the imports."""

from Model.Content.ClassSpell import (
    SpellRules,
    RecordStamp,
    UnknownSpell,
    ClassSpell,
)

__all__ = [
    "SpellRules",
    "RecordStamp",
    "UnknownSpell",
    "ClassSpell",
]
