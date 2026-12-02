"""The tags a feature's or spell's card carries: its role chips (UsageTag)
and who or what it's aimed at (FeatureTarget). In a module of their own, with
no imports from Model, so the spell types (Model/Content/Spell.py,
ClassSpell.py) can use them without importing Feature.py, which imports the
spell grant records (Model/Spells.py) that hold spell classes. Feature.py
re-exports both; import them from either."""

from enum import Enum
from typing import Literal

# A feature's or spell's functional role, shown as a chip on its card (the
# usage-tags skill has the rubric).
UsageTag = Literal["heal", "buff", "control", "damage", "utility", "summon"]


class FeatureTarget(str, Enum):
    """Who or what a feature's effect can be aimed at, as stated in the
    feature's own description."""

    SELF = "self"
    ALLY = "ally"
    CREATURE = "creature"
    ENEMY = "enemy"
    OBJECT = "object"
    AREA = "area"
