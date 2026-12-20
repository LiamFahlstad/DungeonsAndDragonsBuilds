"""The area being aimed on the map (ArenaMixin._area_targeting): placing a
new one for the Custom Effect's pick, or moving a kept one again."""

from dataclasses import dataclass, field

from Combat.Arena.geometry import Cell
from model.content.combat_area import CombatArea


@dataclass(frozen=True)
class AreaMove:
    """A kept area being moved: its key (area_key) and the cell it was
    aimed at before, which how far it moves is counted from."""

    key: str
    from_cell: Cell


@dataclass
class AreaRequest:
    """An area being aimed: for the Custom Effect's pick, or with `move`, a
    kept area moved again. `pick` names the pick ("" for an effect typed by
    hand or a move), `what` names it in the bar, `read` is whether the area
    came from the pick's text, `range_ft` is how far from the source it may
    be aimed (or a move may go), and `about` is the pick's tooltip."""

    pick: str
    source: dict
    what: str
    read: bool
    range_ft: int | None
    about: str
    # Its pick's CombatArea, for the record kept (when it acts, how it's
    # moved, what it hides, a wall's terrain).
    rules: CombatArea | None = None
    # A Wall's clicks so far (its ends, a ring's middle), the ring and
    # straight sizes its rules give, and how far its damaging side reaches
    # (Wall of Fire's 10 feet), if it has one.
    ends: list[Cell] = field(default_factory=list)
    wall_ft: int | None = None
    ring_ft: int | None = None
    side_ft: int | None = None
    # Set when a kept area is moved rather than a new one placed.
    move: AreaMove | None = None
