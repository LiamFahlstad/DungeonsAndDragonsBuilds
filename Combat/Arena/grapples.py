"""Grapples on the battle map (Notes/combat-arena-plan.md, step 22), Qt-free.

Rules Glossary, Grappled: "Movable. The grappler can drag or carry you
when it moves, but every foot of movement costs it 1 extra foot unless you
are Tiny or two or more sizes smaller than it." Grappling: "The condition
also ends if the grappler has the Incapacitated condition or if the
distance between the Grappled target and the grappler exceeds the
grapple's range."

Who grapples whom is on the grappled creature (GRAPPLER_KEY), and here is
who has whom Grappled, what dragging costs (counted into a walk by
walking.reachable) and how far a grapple holds. And where a dragged
creature ends up as its grappler walks (`dragged_to`, Decision 34), and
which grapples a move has stretched past their range (`stretched`)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from Combat.Arena.arena import (
    POSITION_KEY,
    ArenaSettings,
    distance_ft,
    position,
    size_rank,
)
from Combat.Arena.geometry import Cell
from Combat.Arena.placement import can_end_at
from Combat.Arena.reach import reach_ft
from Combat.Effects.modifiers import has_condition
from Combat.Effects.stats_in_use import size_in_use
from Core.Definitions import Condition, CreatureSize

# Who has a Grappled creature grappled, by name (step 22).
GRAPPLER_KEY = "grappled_by"


def grappler_of(char: dict, chars: Iterable[dict]) -> dict | None:
    """Who has char Grappled, among `chars`: the one it names (GRAPPLER_KEY)
    while it's Grappled; None when it isn't, or the grappler isn't known
    (Grappled given by hand with no source) or has left the fight."""
    name = char.get(GRAPPLER_KEY)
    if not name or not has_condition(char, Condition.GRAPPLED):
        return None
    return next((c for c in chars if c is not char and c.get("name") == name), None)


def grappled_by(grappler: dict, chars: Iterable[dict]) -> list[dict]:
    """The creatures among `chars` that `grappler` has Grappled."""
    chars = list(chars)
    return [c for c in chars if grappler_of(c, chars) is grappler]


def drag_costs_extra(grappler: dict, grappled: dict) -> bool:
    """Whether dragging `grappled` costs `grappler` 1 extra foot a foot
    (Rules Glossary, Grappled: Movable): unless it's Tiny or two or more
    sizes smaller."""
    if size_in_use(grappled) == CreatureSize.TINY:
        return False
    return size_rank(grappler) - size_rank(grappled) < 2


def drags_at_a_cost(grappler: dict, chars: Iterable[dict]) -> bool:
    """Whether `grappler` walking now drags someone at a cost: one it has
    Grappled, on the map, not Tiny or two sizes smaller. Several cost no
    more than one (each foot costs 1 extra foot, whoever is dragged)."""
    return any(
        position(held) is not None and drag_costs_extra(grappler, held)
        for held in grappled_by(grappler, chars)
    )


def grapple_range_ft(grappler: dict) -> int:
    """How far apart a grapple holds (Rules Glossary, Grappling: it ends
    "if the distance between the Grappled target and the grappler exceeds
    the grapple's range"): the grappler's reach, as the attack or Unarmed
    Strike that grappled was made within it (Decision 34)."""
    return reach_ft(grappler)


def _within_range(
    held: dict, anchor: Cell, grappler: dict, settings: ArenaSettings
) -> bool:
    placed = dict(held, **{POSITION_KEY: anchor.to_list()})
    feet = distance_ft(placed, grappler, settings)
    return feet is not None and feet <= grapple_range_ft(grappler)


def dragged_to(
    held: dict,
    grappler: dict,
    grappler_from: Cell,
    chars: Iterable[dict],
    settings: ArenaSettings,
) -> Cell | None:
    """Where `held` goes as `grappler` (already moved) walks from
    `grappler_from`: the same way and as far, keeping its place beside the
    grappler, or, when that cell won't take it (a wall, someone, the map's
    edge), the nearest one to it that does and is within the grapple's
    range. None when either isn't on the map or nowhere fits, which the
    caller leaves to the grapple's range to end."""
    chars = list(chars)
    start, now = position(held), position(grappler)
    if start is None or now is None:
        return None
    rule = settings.distance_rule
    wanted = rule.shape.shifted(start, grappler_from, now)
    frontier = [wanted]
    seen = {wanted}
    while frontier:
        for cell in frontier:
            if (
                settings.on_map(cell)
                and can_end_at(held, cell, chars, settings)
                and _within_range(held, cell, grappler, settings)
            ):
                return cell
        following = []
        for cell in frontier:
            for step in rule.neighbours(cell):
                if step not in seen and settings.on_map(step):
                    seen.add(step)
                    following.append(step)
        frontier = following
    return None


@dataclass(frozen=True)
class Stretched:
    """A grapple a move has pulled apart: `held` is `feet` from its
    `grappler`, past the grapple's `range_ft`."""

    held: dict
    grappler: dict
    feet: int
    range_ft: int


def stretched(chars: Iterable[dict], settings: ArenaSettings) -> list[Stretched]:
    """Each grapple whose two are farther apart than its range now; one
    with either off the map isn't measured."""
    chars = list(chars)
    found = []
    for held in chars:
        grappler = grappler_of(held, chars)
        if grappler is None:
            continue
        feet = distance_ft(held, grappler, settings)
        reach = grapple_range_ft(grappler)
        if feet is not None and feet > reach:
            found.append(Stretched(held, grappler, feet, reach))
    return found
