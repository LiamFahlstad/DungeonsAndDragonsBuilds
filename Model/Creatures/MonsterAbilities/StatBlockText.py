"""Small pure functions that write stat-block phrases from values, for the
structured abilities.

This is the opposite direction of Model/Creatures/MonsterAbilityText.py,
which reads values back out of stat-block text. Keep the two apart."""

from typing import Optional

from Core.Dice import Dice
from Model.Content.CombatEffect import CombatDamage


def dice_with_average(dice: Dice) -> str:
    """The average rounded down, then the dice: "7 (1d10 + 2)"."""
    return f"{dice.stat_block_average} ({dice})"


def damage_text(ability_name: str, damage: tuple[CombatDamage, ...]) -> str:
    """Each damage with its type, joined with "plus":
    "7 (1d8 + 3) Slashing damage plus 3 (1d6) Fire damage".

    Raises ValueError, naming the ability, for no damage or a damage
    without a damage_type."""
    if not damage:
        raise ValueError(f"{ability_name}: no damage to write")
    parts = []
    for roll in damage:
        if roll.damage_type is None:
            raise ValueError(f"{ability_name}: each damage needs its damage_type")
        parts.append(f"{dice_with_average(roll.dice)} {roll.damage_type.value} damage")
    return " plus ".join(parts)


def range_text(range_ft: int, long_range_ft: Optional[int]) -> str:
    """A ranged attack's range: "30 ft.", or "80/320 ft." with a long range."""
    if long_range_ft:
        return f"{range_ft}/{long_range_ft} ft."
    return f"{range_ft} ft."


def signed(bonus: int) -> str:
    """A bonus with its sign: "+5", "+0", "-1"."""
    return f"{bonus:+d}"


def joined(*parts: str) -> str:
    """The parts that aren't empty, joined with spaces:
    joined("The ogre makes two attacks.", "", "It can replace one.") is
    "The ogre makes two attacks. It can replace one."."""
    return " ".join(part for part in parts if part)


def name_with_note(name: str, note: str) -> str:
    """A name with its note in parentheses, when it has one:
    "Regeneration (Slaad Only)" or "Regeneration"."""
    return f"{name} ({note})" if note else name


def subject(creature_name: str, use_article: bool = True) -> str:
    """The creature as a sentence starts with it: "The troll", or the name
    alone for a proper name ("Garron")."""
    return f"The {creature_name}" if use_article else creature_name
