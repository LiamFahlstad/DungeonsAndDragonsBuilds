"""Where a token may stand on the battle map and where new ones go, with no
Qt: on the map, on no wall or blocking object and on nobody (fits_at), or
where what a creature has lets a move end (can_end_at); the party's side on
the left edge and everyone else on the right (place_new), a summon beside
its owner (place_summons).
"""

from __future__ import annotations

from typing import Callable, Iterable

from Combat.Arena.arena import (
    POSITION_KEY,
    ArenaSettings,
    footprint,
    footprint_at,
    occupied,
    position,
    size_cells,
)
from Combat.Arena.geometry import Cell
from Combat.Arena.movement import can_share_space, movement_rules
from Combat.Effects.sides import on_party_side
from Combat.Summons import owner_name


def fits_at(
    char: dict, anchor: Cell, chars: Iterable[dict], settings: ArenaSettings
) -> bool:
    """Whether char can stand with its anchor at `anchor`: on the map, on
    no wall or blocking object, and on nobody else's cells. Where a token
    is put; can_end_at says where a move can end."""
    rule = settings.distance_rule
    taken = occupied((c for c in chars if c is not char), rule)
    cells = footprint_at(char, anchor, rule)
    return all(settings.standable(cell) and cell not in taken for cell in cells)


def can_end_at(
    char: dict, anchor: Cell, chars: Iterable[dict], settings: ArenaSettings
) -> bool:
    """Whether a move of char's can end with its anchor at `anchor`: where
    it fits (fits_at), or where what it has lets it stay
    (movement_rules): inside a wall or an object with `through_objects`
    (Incorporeal Movement, which hurts as its turn ends there), in another
    creature's space when either is a Swarm."""
    rule = settings.distance_rule
    rules = movement_rules(char)
    taken = occupied((c for c in chars if c is not char), rule)
    for cell in footprint_at(char, anchor, rule):
        if not settings.on_map(cell):
            return False
        if settings.terrain.blocks(cell) and not rules.through_objects:
            return False
        other = taken.get(cell)
        if other is not None and not can_share_space(char, other, rules):
            return False
    return True


def nearest_free(
    char: dict, near: Iterable[Cell], chars: Iterable[dict], settings: ArenaSettings
) -> Cell | None:
    """The anchor nearest to the cells `near` (by the rule's steps) where char
    fits, searching outward from them; None when the map is full. The cells
    in `near` themselves count when char fits there."""
    chars = list(chars)

    def fits(cell: Cell) -> bool:
        return fits_at(char, cell, chars, settings)

    return nearest_cell(
        [cell for cell in near if settings.on_map(cell)], fits, settings
    )


def nearest_cell(
    starts: Iterable[Cell], fits: Callable[[Cell], bool], settings: ArenaSettings
) -> Cell | None:
    """The first cell `fits` accepts, searching outward from `starts` a step
    at a time by the map's rule (`starts` first, then their neighbours on
    the map, and so on); None when none does."""
    rule = settings.distance_rule
    frontier = list(starts)
    seen = set(frontier)
    while frontier:
        for cell in frontier:
            if fits(cell):
                return cell
        following = []
        for cell in frontier:
            for step in rule.neighbours(cell):
                if step not in seen and settings.on_map(step):
                    seen.add(step)
                    following.append(step)
        frontier = following
    return None


def place_beside(
    char: dict, owner: dict, chars: Iterable[dict], settings: ArenaSettings
) -> Cell | None:
    """The first free anchor next to `owner` (a summon beside its caster);
    None when the owner isn't on the map or there's no room."""
    rule = settings.distance_rule
    own = footprint(owner, rule)
    if not own:
        return None
    around = [step for cell in own for step in rule.neighbours(cell) if step not in own]
    return nearest_free(char, dict.fromkeys(around), chars, settings)


def place_new(chars: Iterable[dict], settings: ArenaSettings) -> list[dict]:
    """Give everyone without a position a starting cell (the plan's Q1): the
    party's side along the left edge, everyone else along the right, from
    the middle row outward and then inward column by column, never on
    anyone. Sets each one's "position" and returns those placed."""
    chars = list(chars)
    shape = settings.distance_rule.shape
    placed = []
    for left in (True, False):
        order = shape.from_edge(settings.width, settings.height, left)
        for char in chars:
            if position(char) is not None or on_party_side(char) != left:
                continue
            for cell in order:
                anchor = _anchor_from_edge(char, cell, left, settings)
                if anchor is not None and fits_at(char, anchor, chars, settings):
                    char[POSITION_KEY] = anchor.to_list()
                    placed.append(char)
                    break
    return placed


def _anchor_from_edge(
    char: dict, cell: Cell, left: bool, settings: ArenaSettings
) -> Cell | None:
    """The anchor that puts char's footprint against the edge it starts on:
    `cell` itself from the left, and from the right the anchor whose
    footprint ends at `cell`'s column."""
    if left:
        return cell
    across = size_cells(char)
    anchor = settings.distance_rule.shape.offset(cell, 1 - across, 0)
    return anchor if settings.on_map(anchor) else None


def place_summons(new: Iterable[dict], chars: Iterable[dict], settings: ArenaSettings):
    """Put each of the summons `new` beside its owner among `chars`, when the
    owner is on the map and there's room; the rest stay off it."""
    chars = list(chars)
    for char in new:
        owner = next((c for c in chars if c.get("name") == owner_name(char)), None)
        if owner is None or position(char) is not None:
            continue
        cell = place_beside(char, owner, chars + [char], settings)
        if cell is not None:
            char[POSITION_KEY] = cell.to_list()
            chars.append(char)
