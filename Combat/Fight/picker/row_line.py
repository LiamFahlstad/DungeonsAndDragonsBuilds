"""A picker row's line, the numbers it shows ("DC 15 DEX  8d6 Fire  half
on save"), and the notes for the numbers nobody knows."""

from collections.abc import Iterable

from ..monster_actions import DamageRoll
from ..saves import DAMAGE_AMOUNT, HEALING, TEMP_HP, damage_text
from .effect_text import EffectText


def roll_summary(
    text: EffectText,
    dc: int | None,
    bonus: int | None,
    rolls: Iterable[DamageRoll],
    amount_kind: str = DAMAGE_AMOUNT,
) -> list[str]:
    """The numbers a row shows for what `text` says."""
    parts = []
    if text.is_attack:
        parts.append("attack" if bonus is None else f"{bonus:+d}")
    elif text.ability is not None:
        parts.append(f"DC {dc or '?'} {text.ability}")
    amount = damage_text(rolls)
    if amount:
        parts.append(amount_text(amount, amount_kind))
    if text.half_on_save:
        parts.append("half on save")
    if text.condition:
        parts.append(text.condition)
    return parts


def amount_text(amount: str, amount_kind: str) -> str:
    """ "8d6 Fire", "heals 2d4 + 3", "2d4 + 4 temp HP"."""
    if amount_kind == HEALING:
        return f"heals {amount}"
    if amount_kind == TEMP_HP:
        return f"{amount} temp HP"
    return amount


def unknown_number_notes(
    text: EffectText, dc: int | None, bonus: int | None
) -> list[str]:
    if text.is_attack and bonus is None:
        return [UNKNOWN_BONUS]
    if text.ability is not None and dc is None:
        return ["The DC isn't known: set it."]
    return []


# What a described attack row says when nobody's spell attack bonus is known,
# which a weapon row's bonus makes untrue.
UNKNOWN_BONUS = "The attack bonus isn't known: set it."
