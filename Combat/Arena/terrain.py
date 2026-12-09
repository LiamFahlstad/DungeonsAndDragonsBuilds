"""What a battle map is made of besides its grid, with no Qt
(Notes/map-painter-plan.md): each cell's ground (open, a wall, Difficult
Terrain, water), its height, its light, and an object standing on it (a
table, a barrel, a campfire), as the Map Painter paints them.

The rules the arena counts from it (Combat/Arena/arena.py):

- Nobody enters or ends a move on a wall, or on an object that blocks
  movement (a barrel, a pillar).
- Difficult Terrain and furniture make a step cost 1 extra foot a foot
  (Rules Glossary, Difficult Terrain: "isn't cumulative", so a creature's
  space on top of it costs no more).
- Water is swum (Rules Glossary, Swimming, step 26 of the arena plan): 1
  extra foot a foot, 2 in Difficult Terrain (an enemy's space in it), none
  for a creature swimming by its Swim Speed or flying over it.
- A step between two heights is a climb (Rules Glossary, Climbing: each foot
  costs 1 extra foot, 2 extra in Difficult Terrain, none with a Climb
  Speed), and height counts into the distance between two creatures.
- Dim light is Lightly Obscured and Darkness Heavily Obscured (Rules
  Glossary, Dim Light and Darkness): shown, and Darkness hides who's in it
  from sight (Combat/Arena/senses.py, the arena plan's step 28).
- An object's cover (Rules Glossary, Cover) is shown on the hover, and
  counted between two creatures (Combat/Arena/cover.py); a wall is Total
  Cover. A hazard (a campfire, a trap) is a reminder to whoever enters it or
  starts a turn on it.

Everything is plain JSON in the encounter's map file and the fight's log
(`Terrain.to_dict`), and only cells that differ from open, level, brightly
lit ground are kept. Nothing here does arithmetic on a cell's coordinates
(the arena plan's Decision 3)."""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from enum import StrEnum
from typing import TypeVar

from Combat.Arena.geometry import Cell
from Core.Wording import name_with_note
from Model.Content.CombatArea import AreaCover


class Ground(StrEnum):
    """A cell's ground; its value is what the map file keeps."""

    OPEN = "open"
    WALL = "wall"
    DIFFICULT = "difficult"
    WATER = "water"

    @property
    def label(self) -> str:
        """What the painter and the hover call it: "Water (swimming)"."""
        return _GROUND_LABELS[self]


_GROUND_LABELS = {
    Ground.OPEN: "Open ground",
    Ground.WALL: "Wall",
    Ground.DIFFICULT: "Difficult Terrain",
    Ground.WATER: "Water (swimming)",
}


class Light(StrEnum):
    """A cell's light (Rules Glossary, Vision and Senses); its value is what
    the map file keeps."""

    BRIGHT = "bright"
    DIM = "dim"
    DARK = "dark"

    @property
    def label(self) -> str:
        """What the painter and the hover call it: "Dim Light (Lightly
        Obscured)"."""
        return _LIGHT_LABELS[self]

    @property
    def obscured(self) -> str:
        """What it makes a creature in it: "Lightly Obscured", "Heavily
        Obscured"; "" in Bright Light."""
        return _OBSCURED[self]


_LIGHT_LABELS = {
    Light.BRIGHT: "Bright Light",
    Light.DIM: "Dim Light (Lightly Obscured)",
    Light.DARK: "Darkness (Heavily Obscured)",
}
_OBSCURED = {
    Light.BRIGHT: "",
    Light.DIM: "Lightly Obscured",
    Light.DARK: "Heavily Obscured",
}

# An object's cover (Rules Glossary, Cover), None for none: the model's
# AreaCover, which a wall area gives too. The map file keeps its value, and
# "none" for none.
NO_COVER_KEY = "none"
_COVER_LABELS = {
    AreaCover.HALF: "Half Cover",
    AreaCover.THREE_QUARTERS: "Three-Quarters Cover",
    AreaCover.TOTAL: "Total Cover",
}


def cover_label(cover: AreaCover | None) -> str:
    """ "Half Cover", "No cover" for None."""
    return _COVER_LABELS[cover] if cover is not None else "No cover"


_E = TypeVar("_E", bound=StrEnum)


# A map file is read strictly: a key it lacks keeps its default (an older
# file has fewer), and a value it has that isn't valid raises ValueError
# naming where it is and the key, so a damaged or hand-edited file is found
# rather than played on a quietly different map.


def _member(kind: type[_E], value: object, where: str, key: str) -> _E:
    """`value` as a member of `kind`; ValueError when it's none of them."""
    try:
        return kind(value)
    except ValueError:
        valid = ", ".join(member.value for member in kind)
        raise ValueError(f"{where}: {key} {value!r} isn't one of {valid}") from None


def _cover_of(value: object, where: str) -> AreaCover | None:
    """A map file's cover key as an AreaCover; None for "none"."""
    if value == NO_COVER_KEY:
        return None
    return _member(AreaCover, value, where, "cover")


def _flag(data: dict, key: str, where: str) -> bool:
    """`data[key]` as true or false; False when it lacks it."""
    value = data.get(key, False)
    if not isinstance(value, bool):
        raise ValueError(f"{where}: {key} {value!r} isn't true or false")
    return value


def _text(data: dict, key: str, default: str, where: str) -> str:
    """`data[key]` as text; `default` when it lacks it."""
    value = data.get(key, default)
    if not isinstance(value, str):
        raise ValueError(f"{where}: {key} {value!r} isn't text")
    return value


# How far the painter's heights go, in feet, either way.
MAX_HEIGHT_FT = 500


@dataclass(frozen=True)
class MapObject:
    """Something standing on a cell: its `name`, whether it `blocks`
    movement (nobody can be on its cell), makes the cell `difficult`
    terrain (furniture), the `cover` it gives, and whether it's a `hazard`
    (a reminder on entering it, or starting a turn on it)."""

    name: str
    blocks: bool = False
    difficult: bool = False
    cover: AreaCover | None = None
    hazard: bool = False

    def to_dict(self) -> dict:
        data: dict = {"name": self.name}
        if self.blocks:
            data["blocks"] = True
        if self.difficult:
            data["difficult"] = True
        if self.cover is not None:
            data["cover"] = self.cover.value
        if self.hazard:
            data["hazard"] = True
        return data

    @classmethod
    def from_dict(cls, data: dict, where: str = "A map object") -> MapObject:
        """The object `data` (to_dict's) describes. Raises ValueError naming
        `where` for a value that isn't valid."""
        return cls(
            name=_text(data, "name", "Object", where),
            blocks=_flag(data, "blocks", where),
            difficult=_flag(data, "difficult", where),
            cover=_cover_of(data.get("cover", NO_COVER_KEY), where),
            hazard=_flag(data, "hazard", where),
        )

    def describe(self) -> str:
        """ "Barrel (blocks movement, Half Cover)"."""
        notes = []
        if self.blocks:
            notes.append("blocks movement")
        if self.difficult:
            notes.append("Difficult Terrain")
        if self.cover is not None:
            notes.append(cover_label(self.cover))
        if self.hazard:
            notes.append("hazard")
        return name_with_note(self.name, ", ".join(notes))


# What the painter offers to put down, each changeable before it's painted.
# Cover as the Player's Handbook's examples give it: a low wall or large
# furniture half, a thick tree trunk three-quarters.
OBJECT_PRESETS: tuple[MapObject, ...] = (
    MapObject("Table", difficult=True, cover=AreaCover.HALF),
    MapObject("Low wall", difficult=True, cover=AreaCover.HALF),
    MapObject("Barrel", blocks=True, cover=AreaCover.HALF),
    MapObject("Crate", blocks=True, cover=AreaCover.HALF),
    MapObject("Pillar", blocks=True, cover=AreaCover.THREE_QUARTERS),
    MapObject("Tree", blocks=True, cover=AreaCover.THREE_QUARTERS),
    MapObject("Boulder", blocks=True, cover=AreaCover.THREE_QUARTERS),
    MapObject("Statue", blocks=True, cover=AreaCover.THREE_QUARTERS),
    MapObject("Door", blocks=True, cover=AreaCover.TOTAL),
    MapObject("Rubble", difficult=True),
    MapObject("Bushes", difficult=True),
    MapObject("Campfire", hazard=True),
    MapObject("Trap", hazard=True),
)


@dataclass(frozen=True)
class Spot:
    """What one cell is: its ground, height in feet, light and object."""

    ground: Ground = Ground.OPEN
    height_ft: int = 0
    light: Light = Light.BRIGHT
    thing: MapObject | None = None

    @property
    def plain(self) -> bool:
        """Open, level, brightly lit and empty: not kept."""
        return self == PLAIN

    def to_dict(self, cell: Cell) -> dict:
        data: dict = {"at": cell.to_list()}
        if self.ground != Ground.OPEN:
            data["ground"] = self.ground.value
        if self.height_ft:
            data["height"] = self.height_ft
        if self.light != Light.BRIGHT:
            data["light"] = self.light.value
        if self.thing is not None:
            data["object"] = self.thing.to_dict()
        return data

    @classmethod
    def from_dict(cls, data: dict, where: str = "A map cell") -> Spot:
        """The cell `data` (to_dict's) describes. Raises ValueError naming
        `where` for a value that isn't valid."""
        thing = data.get("object")
        if thing is not None and not isinstance(thing, dict):
            raise ValueError(f"{where}: object {thing!r} isn't an object")
        return cls(
            ground=_member(Ground, data.get("ground", Ground.OPEN), where, "ground"),
            height_ft=_height(data.get("height", 0), where),
            light=_member(Light, data.get("light", Light.BRIGHT), where, "light"),
            thing=(
                MapObject.from_dict(thing, f"{where}'s object")
                if thing is not None
                else None
            ),
        )


PLAIN = Spot()


def _height(value: object, where: str) -> int:
    """A cell's height in feet, within the painter's range (MAX_HEIGHT_FT
    either way)."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{where}: height {value!r} isn't a whole number of feet")
    return max(-MAX_HEIGHT_FT, min(MAX_HEIGHT_FT, value))


@dataclass
class Terrain:
    """Every cell that isn't plain, by cell. A cell not in `cells` is open,
    level, brightly lit ground with nothing on it."""

    cells: dict[Cell, Spot] = field(default_factory=dict)

    def __bool__(self) -> bool:
        return bool(self.cells)

    def at(self, cell: Cell) -> Spot:
        return self.cells.get(cell, PLAIN)

    def put(self, cell: Cell, spot: Spot):
        """Make `cell` what `spot` says; a plain one is forgotten."""
        if spot.plain:
            self.cells.pop(cell, None)
        else:
            self.cells[cell] = spot

    def change(self, cell: Cell, **changes) -> bool:
        """Change some of `cell`'s Spot fields (ground=, height_ft=, light=,
        thing=); whether anything changed."""
        before = self.at(cell)
        after = replace(before, **changes)
        if after == before:
            return False
        self.put(cell, after)
        return True

    def blocks(self, cell: Cell) -> bool:
        """Nobody can enter it: a wall, or an object that blocks movement."""
        spot = self.at(cell)
        return spot.ground == Ground.WALL or (
            spot.thing is not None and spot.thing.blocks
        )

    def difficult(self, cell: Cell) -> bool:
        """Difficult Terrain: its ground, or furniture on it. Water isn't:
        it's swum (water)."""
        spot = self.at(cell)
        return spot.ground == Ground.DIFFICULT or (
            spot.thing is not None and spot.thing.difficult
        )

    def water(self, cell: Cell) -> bool:
        """Water to swim in (Rules Glossary, Swimming)."""
        return self.at(cell).ground == Ground.WATER

    def height(self, cell: Cell) -> int:
        return self.at(cell).height_ft

    def hazard(self, cell: Cell) -> MapObject | None:
        thing = self.at(cell).thing
        return thing if thing is not None and thing.hazard else None

    def describe(self, cell: Cell) -> list[str]:
        """What the hover says of the cell, besides its distance: ["Wall"],
        ["Difficult Terrain", "10 ft. up", "Darkness (Heavily Obscured)",
        "Barrel (blocks movement, Half Cover)"]; nothing for plain ground."""
        spot = self.at(cell)
        parts = []
        if spot.ground != Ground.OPEN:
            parts.append(spot.ground.label)
        if spot.height_ft:
            parts.append(height_text(spot.height_ft))
        if spot.light != Light.BRIGHT:
            parts.append(spot.light.label)
        if spot.thing is not None:
            parts.append(spot.thing.describe())
        return parts

    def within(self, on_map) -> Terrain:
        """Only the cells `on_map(cell)` keeps: what's left after the map
        shrinks."""
        return Terrain({cell: s for cell, s in self.cells.items() if on_map(cell)})

    def to_dict(self) -> dict:
        """{"cells": [{"at": [col, row], "ground": "wall", ...}, ...]}, row
        by row."""
        order = sorted(self.cells, key=lambda c: (c.row, c.col))
        return {"cells": [self.cells[c].to_dict(c) for c in order]}

    @classmethod
    def from_dict(cls, data: dict | None) -> Terrain:
        """The terrain `data` (to_dict's) describes; none for None. Raises
        ValueError naming the cell and the key for a value that isn't
        valid."""
        terrain = cls()
        for index, entry in enumerate((data or {}).get("cells", [])):
            if not isinstance(entry, dict) or "at" not in entry:
                raise ValueError(f"Map terrain entry {index}: {entry!r} has no cell")
            where = f"Map cell {entry['at']!r}"
            terrain.put(Cell.read(entry["at"], where), Spot.from_dict(entry, where))
        return terrain


def height_text(feet: int) -> str:
    """ "10 ft. up", "5 ft. down"."""
    return f"{abs(feet)} ft. {'up' if feet > 0 else 'down'}"
