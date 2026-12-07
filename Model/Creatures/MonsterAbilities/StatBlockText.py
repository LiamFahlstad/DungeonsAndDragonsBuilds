"""Stat-block phrases the structured abilities write."""

from typing import Optional

from Core.Definitions import DamageType
from Core.Dice import Dice
from Model.Content.CombatEffect import CombatDamage


def _stat_block_dice(dice: Dice) -> str:
    """A damage entry as a stat block writes it, its average rounded down
    and then its dice: "7 (1d10 + 2)"."""
    return f"{dice.stat_block_average} ({dice})"


def _range_text(range_ft: int, long_range_ft: Optional[int]) -> str:
    """ "30 ft." or "80/320 ft." """
    if long_range_ft:
        return f"{range_ft}/{long_range_ft} ft."
    return f"{range_ft} ft."


def _damage_type(name: str, roll: CombatDamage) -> DamageType:
    """The type a stat block's damage entry names; a ValueError naming the
    ability when it has none."""
    if roll.damage_type is None:
        raise ValueError(f"{name}: each damage needs its damage_type")
    return roll.damage_type
