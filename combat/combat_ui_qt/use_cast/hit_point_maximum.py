"""The Use / Cast dialog's Hit Point maximum box: whether a pick rolls one."""

from combat.fight.saves import EffectOption
from rules.dice import Dice
from model.content.combat_modifiers import HitPointMaximum


def rolled_maximum(option: EffectOption) -> Dice | None:
    """The amount of the first Hit Point maximum change `option`'s badges
    make that rolls dice (in its amount or its upcast), or None."""
    for _, modifiers in option.badge_modifiers:
        for modifier in modifiers:
            if not isinstance(modifier, HitPointMaximum):
                continue
            upcast_flat = modifier.upcast is None or modifier.upcast.is_flat
            if not (modifier.amount.is_flat and upcast_flat):
                return modifier.amount
    return None
