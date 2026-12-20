"""What answers a hit on a creature: the WhenHit modifiers its badges give
(Armor of Agathys' Cold damage, Fire Shield's), read by
triggers.badge_hit_firings.

A hit path takes them as the hit lands, before its damage, since the damage
can end the badge that answers it: Armor of Agathys ends once its Temporary
Hit Points are gone, and its Cold damage still answers the hit that took
them ("If a creature hits you with a melee attack roll while you have these
Temporary Hit Points ...").
"""

from model.content.combat_modifiers import WhenHit

from .active_effects import ActiveEffect
from .modifiers import counted_badge_modifiers

# Each WhenHit a creature's badges give, with its badge.
HitBadges = tuple[tuple[ActiveEffect, WhenHit], ...]


def when_hit_badges(char: dict, taken: HitBadges | None = None) -> HitBadges:
    """The WhenHit modifiers char's badges give, with their badges: `taken`,
    the ones a hit path took as the hit landed (AttackOutcome.badges_at_hit),
    or when it took none, the ones char has now."""
    if taken is not None:
        return taken
    return tuple(
        (record, modifier)
        for record, modifier in counted_badge_modifiers(char)
        if isinstance(modifier, WhenHit)
    )
