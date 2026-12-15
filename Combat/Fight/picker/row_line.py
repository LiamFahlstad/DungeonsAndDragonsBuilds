"""A picker row's line, the numbers it shows ("DC 15 DEX  8d6 Fire  half
on save"), and the notes for the numbers nobody knows."""

from collections.abc import Iterable
from dataclasses import dataclass

from Core.Definitions import Ability

from ..monster_actions import DamageRoll
from ..saves import damage_text, AmountKind


@dataclass(frozen=True)
class RollNumbers:
    """What a row rolls and the numbers it's known by: an attack and its
    bonus, a save's ability and DC, or neither. A number is
    None when nobody knows it."""

    is_attack: bool = False
    ability: Ability | None = None
    dc: int | None = None
    bonus: int | None = None


def roll_summary(
    roll: RollNumbers,
    rolls: Iterable[DamageRoll],
    amount_kind: AmountKind = AmountKind.DAMAGE,
    half_on_save: bool = False,
    condition: str = "",
) -> list[str]:
    """The numbers a row shows: its roll, its amount, half on a save, and
    the condition it gives."""
    parts = []
    if roll.is_attack:
        parts.append("attack" if roll.bonus is None else f"{roll.bonus:+d}")
    elif roll.ability is not None:
        parts.append(f"DC {roll.dc or '?'} {roll.ability.short_name}")
    amount = damage_text(rolls)
    if amount:
        parts.append(amount_text(amount, amount_kind))
    if half_on_save:
        parts.append("half on save")
    if condition:
        parts.append(condition)
    return parts


def amount_text(amount: str, amount_kind: AmountKind) -> str:
    """ "8d6 Fire", "heals 2d4 + 3", "2d4 + 4 temp HP"."""
    if amount_kind == AmountKind.HEALING:
        return f"heals {amount}"
    if amount_kind == AmountKind.TEMP_HP:
        return f"{amount} temp HP"
    return amount


def unknown_number_notes(
    roll: RollNumbers, bonus_from_weapon: bool = False
) -> list[str]:
    """The note for the number of `roll` nobody knows, for the GM to set;
    none for an attack bonus each of the row's weapons gives
    (`bonus_from_weapon`)."""
    if roll.is_attack and roll.bonus is None:
        return [] if bonus_from_weapon else [UNKNOWN_BONUS]
    if roll.ability is not None and roll.dc is None:
        return ["The DC isn't known: set it."]
    return []


# What a described attack row says when nobody's spell attack bonus is known,
# which a weapon row's bonus makes untrue.
UNKNOWN_BONUS = "The attack bonus isn't known: set it."
