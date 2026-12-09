"""A walk on the battle map, with no Qt: where a creature can end a move and
what each place costs, the way it's taken to get there, and what a walk to a
cell costs.

A Grappled creature names its grappler (grapples.GRAPPLER_KEY): the grappler
drags it as it walks, each foot costing 1 extra foot unless it's Tiny or two
or more sizes smaller (Rules Glossary, Grappled: Movable).

A creature moves by one of its speeds (Combat/Arena/speeds.py): its Speed,
or its Fly, Swim, Climb or Burrow Speed. Flying, the ground's Difficult
Terrain, water and heights cost nothing; burrowing, it passes under creatures
and Difficult Terrain; swimming, it stays in the water. Water is swum (Rules
Glossary, Swimming): each foot costs 1 extra foot, 2 in Difficult Terrain,
none by a Swim Speed.
"""

from __future__ import annotations

import heapq
from itertools import count
from typing import Iterable

from Combat.Arena.arena import ArenaSettings, footprint_at, occupied, position
from Combat.Arena.geometry import Cell
from Combat.Arena.grapples import drags_at_a_cost
from Combat.Arena.movement import (
    can_pass_through,
    can_share_space,
    has_climb_speed,
    is_difficult_for,
    movement_rules,
)
from Combat.Arena.speeds import BURROW, FLY, SWIM, mode_of
from Combat.Effects.modifiers import has_condition
from Core.Definitions import Condition


def reachable(
    char: dict, chars: Iterable[dict], settings: ArenaSettings, feet: int
) -> dict[Cell, int]:
    """Where char can end a move of up to `feet` feet, with what each costs
    (_walk_search)."""
    return _walk_search(char, chars, settings, feet)[0]


def walk_path(
    char: dict, chars: Iterable[dict], settings: ArenaSettings, to: Cell
) -> list[Cell] | None:
    """The cells char's anchor goes through on the cheapest walk to `to`,
    its own cell first and `to` last (step 23: the GM clicks where a walk
    ends, and this is the way it's taken to have gone); None when no walk
    gets there, or char isn't on the map."""
    ends, parents = _walk_search(char, chars, settings, _ANY_DISTANCE)
    if to not in ends:
        return None
    path = [to]
    while path[-1] in parents:
        path.append(parents[path[-1]])
    return path[::-1]


def _walk_search(
    char: dict, chars: Iterable[dict], settings: ArenaSettings, feet: int
) -> tuple[dict[Cell, int], dict[Cell, Cell]]:
    """Where char can end a move of up to `feet` feet, as its anchor cell,
    with what getting there costs: a uniform-cost search over the rule's
    steps. A step into another creature's space is Difficult Terrain unless
    it's Tiny or an ally, as is a step onto painted Difficult Terrain (1
    extra foot per foot, not cumulative), and Prone char crawls (1 extra
    foot per foot, both together 2); a step up or down a height difference
    climbs it, each foot costing 1 extra (2 in Difficult Terrain, none with
    a Climb Speed). It can't pass a creature it can't move through, a wall
    or a blocking object, can't end on anyone, and stays on the map. Char's
    own cell costs 0. Empty when char isn't on the map.

    What char has changes that (movement_rules): it passes whoever
    can_pass_through says, and ends where can_end_at would let it; walls and
    blocking objects are Difficult Terrain to it with `through_objects`;
    Difficult Terrain costs it nothing extra with `ignores_difficult`, and
    climbing nothing with `climbs`.

    So does the speed it moves by (mode_of, step 26): flying, the ground's
    Difficult Terrain (painted, water, furniture) and its heights cost
    nothing, only another creature's space is Difficult; burrowing, it
    passes under anyone (ending on nobody) and no Difficult Terrain or
    height costs anything; swimming, it goes only where water is. A step
    into water is swum otherwise (Rules Glossary, Swimming): 1 extra foot a
    foot, as well as Difficult Terrain's."""
    start = position(char)
    if start is None:
        return {}, {}
    chars = list(chars)
    rule, cell_ft = settings.distance_rule, settings.cell_ft
    rules = movement_rules(char)
    others = {
        cell: other
        for cell, other in occupied((c for c in chars if c is not char), rule).items()
    }
    crawling = has_condition(char, Condition.PRONE)
    # Dragging a creature it grapples: 1 extra foot a foot (Grappled: Movable).
    dragging = drags_at_a_cost(char, chars)
    mode = mode_of(char)
    flying, burrowing, swimming = mode == FLY, mode == BURROW, mode == SWIM
    climb_extra = 0 if has_climb_speed(char) or rules.climbs else 1
    terrain = settings.terrain
    seen: dict[Cell, tuple[bool, bool, int, bool] | None] = {}

    def entered(anchor: Cell) -> tuple[bool, bool, int, bool] | None:
        """Whether char's footprint at `anchor` can end a move there,
        whether it's Difficult Terrain there, the ground's height, and
        whether it swims there; None when it can't go there."""
        if anchor not in seen:
            seen[anchor] = _entering(anchor)
        return seen[anchor]

    def _entering(anchor: Cell) -> tuple[bool, bool, int, bool] | None:
        cells = footprint_at(char, anchor, rule)
        if not all(settings.on_map(cell) for cell in cells):
            return None
        wet = any(terrain.water(cell) for cell in cells)
        if swimming and not wet:
            return None
        inside = [cell for cell in cells if terrain.blocks(cell)]
        if inside and not rules.through_objects:
            return None
        met: list[dict] = []
        for cell in cells:
            other = others.get(cell)
            if other is not None and not any(other is m for m in met):
                if not burrowing and not can_pass_through(char, other, rules):
                    return None
                met.append(other)
        ground = not flying and any(terrain.difficult(c) for c in cells)
        difficult = (
            bool(inside)
            or ground
            or (not burrowing and any(is_difficult_for(char, o) for o in met))
        ) and not rules.ignores_difficult
        if burrowing:
            difficult = bool(inside) and not rules.ignores_difficult
        can_end = all(can_share_space(char, o, rules) for o in met)
        swims = wet and not flying and not swimming and not burrowing
        return can_end, difficult, settings.height_of(cells), swims

    start_height = settings.height_of(footprint_at(char, start, rule))
    best: dict[Cell, int] = {start: 0}
    # The cell each was reached from on its cheapest way (walk_path).
    parents: dict[Cell, Cell] = {}
    ends: dict[Cell, int] = {}
    tie = count()
    queue: list[tuple[int, int, Cell]] = [(0, next(tie), start)]
    while queue:
        cost, _, cell = heapq.heappop(queue)
        if cost > best.get(cell, cost):
            continue
        here = entered(cell) if cell != start else None
        if cell == start or (here is not None and here[0]):
            ends[cell] = cost
        height = here[2] if here is not None else start_height
        for step in rule.neighbours(cell):
            there = entered(step)
            if there is None:
                continue
            _, difficult, step_height, swims = there
            extra = int(crawling) + int(difficult) + int(dragging) + int(swims)
            climbed = abs(step_height - height) * (1 + climb_extra + int(difficult))
            if flying or burrowing:
                climbed = 0  # over the ledge, or under it
            new_cost = (
                cost + int(rule.step_cost(cell, step) * cell_ft * (1 + extra)) + climbed
            )
            if new_cost <= feet and new_cost < best.get(step, new_cost + 1):
                best[step] = new_cost
                parents[step] = cell
                heapq.heappush(queue, (new_cost, next(tie), step))
    return ends, parents


# A walk no map is long enough to need: reachable's limit when it's a cost
# that's wanted, not a reach.
_ANY_DISTANCE = 1_000_000


def move_cost(
    char: dict, chars: Iterable[dict], settings: ArenaSettings, to: Cell
) -> int | None:
    """What walking char to anchor `to` costs, in feet, by the cheapest way
    it can go (around whoever it can't pass, crawling while Prone); None
    when no walk gets there, or char isn't on the map."""
    return reachable(char, chars, settings, _ANY_DISTANCE).get(to)
