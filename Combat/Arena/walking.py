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
from dataclasses import dataclass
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
from Combat.Arena.speeds import SpeedMode, mode_of
from Combat.Effects.modifiers import has_condition
from Core.Definitions import Condition


def reachable(
    char: dict, chars: Iterable[dict], settings: ArenaSettings, feet: int
) -> dict[Cell, int]:
    """Where char can end a move of up to `feet` feet, with what each costs
    (_walk_search)."""
    return _walk_search(char, chars, settings, feet).ends


def walk_path(
    char: dict, chars: Iterable[dict], settings: ArenaSettings, to: Cell
) -> list[Cell] | None:
    """The cells char's anchor goes through on the cheapest walk to `to`,
    its own cell first and `to` last (step 23: the GM clicks where a walk
    ends, and this is the way it's taken to have gone); None when no walk
    gets there, or char isn't on the map."""
    search = _walk_search(char, chars, settings, _ANY_DISTANCE)
    if to not in search.ends:
        return None
    path = [to]
    while path[-1] in search.parents:
        path.append(search.parents[path[-1]])
    return path[::-1]


@dataclass(frozen=True)
class WalkSearch:
    """What a walk search found: each anchor a move can end on, with what
    getting there costs in feet (`ends`), and the cell each anchor was
    reached from on its cheapest way (`parents`, for walk_path)."""

    ends: dict[Cell, int]
    parents: dict[Cell, Cell]


@dataclass(frozen=True)
class StepInto:
    """What standing with its anchor on a cell means for a walker: whether a
    move can end there, whether the step there is Difficult Terrain to it,
    the ground's height under its footprint there, and whether it swims
    there."""

    can_end: bool
    difficult: bool
    height_ft: int
    swims: bool


class _Walker:
    """One creature walking on one map: what it has that changes its walk
    (its movement rules, the speed it moves by, crawling, dragging), what
    each anchor it could step to means for it (`into`), and what a step
    costs (`step_cost`). Built once per search."""

    def __init__(self, char: dict, chars: list[dict], settings: ArenaSettings):
        self.char = char
        self.settings = settings
        self.rule = settings.distance_rule
        self.rules = movement_rules(char)
        self.others = occupied((c for c in chars if c is not char), self.rule)
        self.crawling = has_condition(char, Condition.PRONE)
        # Dragging a creature it grapples: 1 extra foot a foot (Grappled:
        # Movable).
        self.dragging = drags_at_a_cost(char, chars)
        mode = mode_of(char)
        self.flying = mode is SpeedMode.FLY
        self.burrowing = mode is SpeedMode.BURROW
        self.swimming = mode is SpeedMode.SWIM
        self.climb_extra = 0 if has_climb_speed(char) or self.rules.climbs else 1
        self._seen: dict[Cell, StepInto | None] = {}

    def into(self, anchor: Cell) -> StepInto | None:
        """What the walker's footprint at `anchor` means for it (_entering);
        None when it can't go there. Each anchor is worked out once."""
        if anchor not in self._seen:
            self._seen[anchor] = self._entering(anchor)
        return self._seen[anchor]

    def _entering(self, anchor: Cell) -> StepInto | None:
        """It stays on the map, enters no wall or blocking object (with
        `through_objects` they are Difficult Terrain to it), passes nobody
        can_pass_through refuses, and can end only where can_share_space
        lets it. Painted Difficult Terrain and another creature's space
        (unless it's Tiny or an ally: is_difficult_for) are Difficult
        Terrain, which costs nothing extra with `ignores_difficult`. Flying,
        the ground's Difficult Terrain doesn't count; burrowing, it passes
        under anyone and only what it's inside of is Difficult; swimming,
        it goes only where water is. A step into water is swum unless it
        flies, burrows or swims by its Swim Speed."""
        settings, terrain, rules = self.settings, self.settings.terrain, self.rules
        cells = footprint_at(self.char, anchor, self.rule)
        if not all(settings.on_map(cell) for cell in cells):
            return None
        wet = any(terrain.water(cell) for cell in cells)
        if self.swimming and not wet:
            return None
        inside = [cell for cell in cells if terrain.blocks(cell)]
        if inside and not rules.through_objects:
            return None
        met: list[dict] = []
        for cell in cells:
            other = self.others.get(cell)
            if other is not None and not any(other is m for m in met):
                if not self.burrowing and not can_pass_through(self.char, other, rules):
                    return None
                met.append(other)
        ground = not self.flying and any(terrain.difficult(c) for c in cells)
        crowded = not self.burrowing and any(
            is_difficult_for(self.char, o) for o in met
        )
        difficult = (bool(inside) or ground or crowded) and not rules.ignores_difficult
        if self.burrowing:
            difficult = bool(inside) and not rules.ignores_difficult
        return StepInto(
            can_end=all(can_share_space(self.char, o, rules) for o in met),
            difficult=difficult,
            height_ft=settings.height_of(cells),
            swims=(
                wet and not self.flying and not self.swimming and not self.burrowing
            ),
        )

    def step_cost(self, cell: Cell, height_ft: int, step: Cell, there: StepInto) -> int:
        """What the step from `cell` (the ground `height_ft` high) to its
        neighbour `step` costs, in feet: the step itself, 1 extra foot a foot
        for each of crawling while Prone, Difficult Terrain (not
        cumulative), dragging and swimming; and climbing the height between,
        each foot costing 1 extra (2 in Difficult Terrain, none with a Climb
        Speed or `climbs`). Flying over a ledge or burrowing under it climbs
        nothing."""
        extra = (
            int(self.crawling)
            + int(there.difficult)
            + int(self.dragging)
            + int(there.swims)
        )
        climbed = abs(there.height_ft - height_ft) * (
            1 + self.climb_extra + int(there.difficult)
        )
        if self.flying or self.burrowing:
            climbed = 0  # over the ledge, or under it
        walked = self.rule.step_cost(cell, step) * self.settings.cell_ft * (1 + extra)
        return int(walked) + climbed


def _walk_search(
    char: dict, chars: Iterable[dict], settings: ArenaSettings, feet: int
) -> WalkSearch:
    """Where char can end a move of up to `feet` feet, as its anchor cell,
    with what getting there costs: a uniform-cost search over the rule's
    steps, each costed by _Walker.step_cost into what _Walker.into allows.
    Char's own cell costs 0. Nothing when char isn't on the map."""
    start = position(char)
    if start is None:
        return WalkSearch({}, {})
    walker = _Walker(char, list(chars), settings)
    rule = settings.distance_rule
    start_height = settings.height_of(footprint_at(char, start, rule))
    best: dict[Cell, int] = {start: 0}
    parents: dict[Cell, Cell] = {}
    ends: dict[Cell, int] = {}
    tie = count()
    queue: list[tuple[int, int, Cell]] = [(0, next(tie), start)]
    while queue:
        cost, _, cell = heapq.heappop(queue)
        if cost > best.get(cell, cost):
            continue
        here = walker.into(cell) if cell != start else None
        if cell == start or (here is not None and here.can_end):
            ends[cell] = cost
        height = here.height_ft if here is not None else start_height
        for step in rule.neighbours(cell):
            there = walker.into(step)
            if there is None:
                continue
            new_cost = cost + walker.step_cost(cell, height, step, there)
            if new_cost <= feet and new_cost < best.get(step, new_cost + 1):
                best[step] = new_cost
                parents[step] = cell
                heapq.heappush(queue, (new_cost, next(tie), step))
    return WalkSearch(ends, parents)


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
