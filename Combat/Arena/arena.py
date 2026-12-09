"""The battle map's state, with no Qt: the map's settings, where each
combatant is and what it covers, and how far apart two creatures are.

A combatant's place is on the combatant, as plain JSON:
`char["position"] = [col, row]`, its footprint's anchor cell. No "position"
means it isn't on the map. Every count goes through geometry's GridShape and
DistanceRule, never through the coordinates themselves.

The map's terrain (Combat/Arena/terrain.py, painted in the Map Painter) is
part of its settings, and the ground's height under a creature, with the
altitude it flies at (Combat/Arena/speeds.py), counts into its distances.

How a creature may move is Combat/Arena/movement.py, the walk itself
walking.py, where tokens go placement.py, and reach and the reactions a walk
sets off reach.py.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable

from Combat.Arena.geometry import DEFAULT_RULE, Cell, DistanceRule, rule_named
from Combat.Arena.speeds import altitude_ft
from Combat.Arena.terrain import Terrain
from Combat.Effects.modifiers import has_condition
from Combat.Effects.sides import on_party_side
from Combat.Effects.stats_in_use import size_in_use
from Core.Definitions import Condition, CreatureSize

POSITION_KEY = "position"


# How many cells across a creature of each size covers on a 5-foot grid
# (Rules Glossary, Creature Size: Tiny 2.5 ft., Small and Medium 5 ft.,
# Large 10 ft., Huge 15 ft., Gargantuan 20 ft.). A Tiny creature takes a
# whole cell on the map; several Tiny creatures in one cell is Later.
SIZE_CELLS = {
    CreatureSize.TINY: 1,
    CreatureSize.SMALL: 1,
    CreatureSize.MEDIUM: 1,
    CreatureSize.LARGE: 2,
    CreatureSize.HUGE: 3,
    CreatureSize.GARGANTUAN: 4,
}


_SIZE_ORDER = list(CreatureSize)


# ArenaSettings.to_dict's key for `in_use`, there only when it's True.
IN_USE_KEY = "in_use"


@dataclass
class ArenaSettings:
    """The fight's map: `width` by `height` cells of `cell_ft` feet, counted
    by the distance rule named `rule` (geometry.RULES), with the `terrain`
    the Map Painter painted on it. The plan's Q1 suggestion gives the size:
    24 x 16 cells of 5 ft. for a fight with no map painted.

    `in_use`: the fight is being played on the map (a token was moved, or
    the painted map's starting cells placed someone), so its distances
    count in the rules that ask for one (Decision 29). Until then the
    tokens stand where place_new put them, which says nothing about the
    fight, and those rules stay notes for the GM."""

    width: int = 24
    height: int = 16
    cell_ft: int = 5
    rule: str = DEFAULT_RULE
    terrain: Terrain = field(default_factory=Terrain)
    in_use: bool = False

    @property
    def distance_rule(self) -> DistanceRule:
        return rule_named(self.rule)

    def to_dict(self) -> dict:
        """What the encounter log keeps under its "arena" key; "terrain"
        only when something is painted, "in_use" only when it is."""
        data: dict = {
            "width": self.width,
            "height": self.height,
            "cell_ft": self.cell_ft,
            "rule": self.rule,
        }
        if self.terrain:
            data["terrain"] = self.terrain.to_dict()
        if self.in_use:
            data[IN_USE_KEY] = True
        return data

    @classmethod
    def from_dict(cls, data: dict | None) -> ArenaSettings:
        """The settings an encounter log kept; the defaults for anything it
        doesn't have, as an older log has none."""
        data = data or {}
        default = cls()
        return cls(
            width=int(data.get("width", default.width)),
            height=int(data.get("height", default.height)),
            cell_ft=int(data.get("cell_ft", default.cell_ft)),
            rule=str(data.get("rule", default.rule)),
            terrain=Terrain.from_dict(data.get("terrain")),
            in_use=bool(data.get(IN_USE_KEY, False)),
        )

    def copy(self) -> ArenaSettings:
        """A copy whose terrain can be painted without changing this one's."""
        return ArenaSettings.from_dict(self.to_dict())

    def on_map(self, cell: Cell) -> bool:
        return self.distance_rule.shape.in_bounds(cell, self.width, self.height)

    def standable(self, cell: Cell) -> bool:
        """On the map, and not a wall or a blocking object."""
        return self.on_map(cell) and not self.terrain.blocks(cell)

    def height_of(self, cells: Iterable[Cell]) -> int:
        """The ground height, in feet, under a footprint: its highest cell's,
        as a creature half on a ledge stands on it."""
        return max((self.terrain.height(cell) for cell in cells), default=0)

    def elevation(self, char: dict, cells: Iterable[Cell]) -> int:
        """How high char is with its footprint on `cells`: the ground's
        height there and the altitude it flies at (step 26)."""
        return self.height_of(cells) + altitude_ft(char)


def position(char: dict) -> Cell | None:
    """Char's anchor cell, or None when it isn't on the map."""
    data = char.get(POSITION_KEY)
    return None if data is None else Cell.of(data)


def size_cells(char: dict) -> int:
    """How many cells across char covers, by its size in use (an Enlarged
    Medium creature covers 2); 1 when its size isn't known."""
    size = size_in_use(char)
    return SIZE_CELLS.get(size, 1) if size is not None else 1


def footprint_at(char: dict, anchor: Cell, rule: DistanceRule) -> list[Cell]:
    """The cells char would cover with its anchor at `anchor`."""
    return rule.shape.footprint(anchor, size_cells(char))


def footprint(char: dict, rule: DistanceRule) -> list[Cell]:
    """The cells char covers now; none when it isn't on the map."""
    anchor = position(char)
    return [] if anchor is None else footprint_at(char, anchor, rule)


def occupied(chars: Iterable[dict], rule: DistanceRule) -> dict[Cell, dict]:
    """Each covered cell, with whoever covers it."""
    return {cell: char for char in chars for cell in footprint(char, rule)}


def distance_ft(a: dict, b: dict, settings: ArenaSettings) -> int | None:
    """How far apart two creatures are, in feet, between their nearest cells
    (the plan's Decision 8): a Large creature is 5 ft. from anything next to
    any of its cells. None when either isn't on the map. The ground's
    height under each counts too (the map-painter plan's Decision 5): a
    goblin on a 10-foot ledge next to you is 15 ft. away."""
    rule = settings.distance_rule
    return _distance_between(a, footprint(a, rule), b, footprint(b, rule), settings)


def distance_from(
    char: dict, anchor: Cell, other: dict, settings: ArenaSettings
) -> int | None:
    """How far `other` would be from char with char's anchor at `anchor`
    (distance_ft, char's footprint and the ground under it taken there);
    None when other isn't on the map. Where a walk passes, or a dragged
    creature might go."""
    rule = settings.distance_rule
    return _distance_between(
        char, footprint_at(char, anchor, rule), other, footprint(other, rule), settings
    )


def _distance_between(
    a: dict, cells_a: list[Cell], b: dict, cells_b: list[Cell], settings: ArenaSettings
) -> int | None:
    """How far apart a on `cells_a` and b on `cells_b` are (distance_ft);
    None when either has no cells."""
    if not cells_a or not cells_b:
        return None
    rule = settings.distance_rule
    flat = min(rule.feet(x, y, settings.cell_ft) for x in cells_a for y in cells_b)
    rise = abs(settings.elevation(a, cells_a) - settings.elevation(b, cells_b))
    return rule.with_height(flat, rise)


def size_rank(char: dict) -> int:
    size = size_in_use(char) or CreatureSize.MEDIUM
    return _SIZE_ORDER.index(size)


def are_allies(a: dict, b: dict) -> bool:
    return on_party_side(a) == on_party_side(b)


def at_0_hp(char: dict) -> bool:
    """Down at 0 Hit Points: it lies on the ground, so it gives no cover."""
    return char["hp"] <= 0


def out_of_the_fight(char: dict) -> bool:
    """Incapacitated, or down at 0 Hit Points (the plan's Q9): it blocks
    nobody, threatens nobody and takes no Reaction."""
    return has_condition(char, Condition.INCAPACITATED) or at_0_hp(char)


def straight_ft(char: dict, to: Cell, settings: ArenaSettings) -> int | None:
    """How far anchor `to` is from char's anchor by the rule, ignoring
    whoever is in the way (a teleport, or a walk that can't be made); None
    when char isn't on the map."""
    start = position(char)
    if start is None:
        return None
    return settings.distance_rule.feet(start, to, settings.cell_ft)


def distance_to_cell_ft(char: dict, cell: Cell, settings: ArenaSettings) -> int | None:
    """How far `cell` is from char, from char's nearest cell (Decision 8),
    the ground's height under both counted in; None when char isn't on the
    map."""
    rule = settings.distance_rule
    cells = footprint(char, rule)
    if not cells:
        return None
    flat = min(rule.feet(own, cell, settings.cell_ft) for own in cells)
    rise = abs(settings.elevation(char, cells) - settings.terrain.height(cell))
    return rule.with_height(flat, rise)
