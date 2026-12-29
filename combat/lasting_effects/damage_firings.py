"""What a creature answers damage with before it's dealt, Qt-free: its
rows of WOULD_TAKE_DAMAGE as damage is about to be dealt it, before
Resistance counts (coming_damage_firings: Absorb Elements' Resistance,
which then counts against that damage; Stone's Endurance's 1d12 +
Constitution off it), and its rows of DROPS_TO_ZERO as the damage would
drop it to 0 Hit Points (drop_firings: Relentless Endurance's "you can drop
to 1 Hit Point instead"). The window asks and applies them
(DamageMixin._deal_damage)."""

from collections.abc import Callable

from combat_effects.triggers import TriggerAim, TriggerEvent

from .active_effects import has_conditions
from .firings import HitFiring, TriggerMode, TriggerRow
from .outcomes import ComingDamage, DropOutcome
from .triggers import has_died, reaction_lack


def _mode(row: TriggerRow) -> TriggerMode:
    """AUTO when it isn't optional, has no `when` and costs nothing;
    otherwise ASK."""
    trigger = row.trigger
    automatic = not (
        trigger.optional or trigger.asks or row.costs or row.takes_reaction
    )
    return TriggerMode.AUTO if automatic else TriggerMode.ASK


def coming_damage_firings(
    outcome: ComingDamage,
    rows_of: Callable[[dict], list[TriggerRow]],
    *,
    is_dead: Callable[[dict], bool] = has_died,
) -> tuple[list[HitFiring], list[str]]:
    """What the creature `outcome`'s damage is about to be dealt can answer
    it with first (WOULD_TAKE_DAMAGE): its rows of that event, each firing
    on itself. A row with `damage_types` fires only for damage of one of
    them (Absorb Elements: Fire); when a part's type isn't known (a total
    typed with no type), it asks "if it's Fire damage". Left out: no damage
    to take, an owner without the row's needs_conditions, a Reaction its
    owner can't take (used this round, Incapacitated), a dead owner; one with no uses left is said in the
    second list instead."""
    owner = outcome.target
    found: list[HitFiring] = []
    spent: list[str] = []
    if outcome.damage <= 0:
        return found, spent
    known = {kind for kind in outcome.types if kind}
    unknown = len(known) < len(set(outcome.types))
    for row in rows_of(owner):
        trigger = row.trigger
        if trigger.event is not TriggerEvent.WOULD_TAKE_DAMAGE:
            continue
        if not has_conditions(owner, row.needs_conditions):
            continue
        why = []
        if trigger.damage_types and not known & set(trigger.damage_types):
            if not unknown:
                continue
            kinds = " or ".join(kind.value for kind in trigger.damage_types)
            why.append(f"it's {kinds} damage")
        if row.takes_reaction and (reaction_lack(owner) is not None or is_dead(owner)):
            continue
        if row.uses is not None and row.uses.left <= 0:
            spent.append(f"{row.name}: no uses left")
            continue
        if trigger.asks:
            why.append(trigger.asks)
        found.append(
            HitFiring(
                owner=owner,
                target=owner,
                row=row,
                mode=TriggerMode.ASK if why else _mode(row),
                why=f"if {' and '.join(why)}" if why else "",
                outcome=outcome,
            )
        )
    return found, spent


def drop_firings(
    outcome: DropOutcome,
    rows_of: Callable[[dict], list[TriggerRow]],
    *,
    maximum: int,
) -> tuple[list[HitFiring], list[str]]:
    """What the creature `outcome`'s damage would drop to 0 Hit Points can
    use instead, before it drops (DROPS_TO_ZERO: Relentless Endurance's "you
    can drop to 1 Hit Point instead"), or does as it drops (a Death Burst):
    its rows of that event, each firing on itself, but those whose
    needs_conditions it lacks (Relentless Rage's Rage). One that keeps it up
    (`drops_to`) is left out if it's killed outright, the damage past 0
    being at least its Hit Point maximum `maximum` (the rules' Instant Death:
    combat/fight/damage.py's die_outright), said in the second list as rows
    with no uses left are; a Death Burst goes off either way. A row is AUTO
    when it isn't optional, has no `when`, costs nothing and goes on its
    owner; otherwise ASK (a Death Burst's TriggerAim.OTHERS: the GM picks
    who's near)."""
    owner = outcome.target
    found: list[HitFiring] = []
    spent: list[str] = []
    for row in rows_of(owner):
        trigger = row.trigger
        if trigger.event is not TriggerEvent.DROPS_TO_ZERO:
            continue
        if not has_conditions(owner, row.needs_conditions):
            continue  # Relentless Rage with no Rage active
        if row.takes_reaction and reaction_lack(owner) is not None:
            continue
        if row.drops_to and outcome.left_over >= maximum > 0:
            spent.append(
                f"{row.name}: not when killed outright ({outcome.left_over}"
                f" damage past 0, Hit Point maximum {maximum})"
            )
            continue
        if row.uses is not None and row.uses.left <= 0:
            spent.append(f"{row.name}: no uses left")
            continue
        found.append(
            HitFiring(
                owner=owner,
                target=owner,
                row=row,
                mode=(
                    _mode(row) if trigger.aim is TriggerAim.TARGET else TriggerMode.ASK
                ),
                why=f"if {trigger.asks}" if trigger.asks else "",
                outcome=outcome,
            )
        )
    return found, spent
