"""Small pure functions that write stat-block phrases from values, for the
structured abilities.

This is the opposite direction of engine/creatures/monster_ability_text.py,
which reads values back out of stat-block text. Keep the two apart."""

from typing import Optional

from rules.dice import Dice
from combat_effects.combat_effect import CombatDamage


def dice_with_average(dice: Dice) -> str:
    """The average rounded down, then the dice: "7 (1d10 + 2)"."""
    return f"{dice.stat_block_average} ({dice})"


def damage_text(ability_name: str, damage: tuple[CombatDamage, ...]) -> str:
    """Each damage with its type, or the types it's chosen from, joined with
    "plus": "7 (1d8 + 3) Slashing damage plus 3 (1d6) Fire damage";
    "9 (1d6 + 6) Bludgeoning or Lightning damage".

    Raises ValueError, naming the ability, for no damage."""
    if not damage:
        raise ValueError(f"{ability_name}: no damage to write")
    parts = []
    for roll in damage:
        if roll.damage_type is None:
            kinds = " or ".join(kind.value for kind in roll.choices)
        else:
            kinds = roll.damage_type.value
        parts.append(f"{dice_with_average(roll.dice)} {kinds} damage")
    return " plus ".join(parts)


def range_text(range_ft: int, long_range_ft: Optional[int]) -> str:
    """A ranged attack's range: "30 ft.", or "80/320 ft." with a long range."""
    if long_range_ft:
        return f"{range_ft}/{long_range_ft} ft."
    return f"{range_ft} ft."


def signed(bonus: int) -> str:
    """A bonus with its sign: "+5", "+0", "-1"."""
    return f"{bonus:+d}"


# How stat blocks write how many attacks a Multiattack makes, from one up.
NUMBER_WORDS = (
    "one",
    "two",
    "three",
    "four",
    "five",
    "six",
    "seven",
    "eight",
    "nine",
    "ten",
)


def number_word(count: int) -> str:
    """A count as stat blocks write it: "two"; "12" past ten."""
    if 1 <= count <= len(NUMBER_WORDS):
        return NUMBER_WORDS[count - 1]
    return str(count)


def listed(items: tuple[str, ...], conjunction: str) -> str:
    """The items as a stat block lists them, a comma before the last of three
    or more: "Bite", "Bite or Claw", "Bite, Claw, or Harpoon"."""
    if len(items) <= 2:
        return f" {conjunction} ".join(items)
    return f"{', '.join(items[:-1])}, {conjunction} {items[-1]}"


def subject(creature_name: str, use_article: bool = True) -> str:
    """The creature as a sentence starts with it: "The troll", or the name
    alone for a proper name ("Garron")."""
    return f"The {creature_name}" if use_article else creature_name
