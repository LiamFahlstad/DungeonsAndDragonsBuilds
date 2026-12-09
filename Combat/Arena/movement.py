"""How a creature may move on the battle map, with no Qt: past whom, through
what, at what cost, and how far it can still go this turn.

`char["moved_ft"]` is how far it has moved this turn, and `char["dashes"]`
how many times it has taken the Dash action. How a creature moves past others
and over the ground can change by what it has (movement_rules): a Movement on
a badge (Freedom of Movement), from an always-on feature (Halfling
Nimbleness, Feature.movement) or a stat block's trait (Incorporeal Movement,
Swarm). It moves by one of its speeds (Combat/Arena/speeds.py).
"""

from __future__ import annotations

from dataclasses import dataclass

from Combat.Arena.arena import are_allies, out_of_the_fight, size_rank
from Combat.Arena.speeds import movements, speed_of_mode
from Combat.Effects.stats_in_use import size_in_use, speed_in_use
from Core.Definitions import CreatureSize
from Model.Content.CombatModifiers import Movement
from Model.Content.StandardActions import DISENGAGE

MOVED_KEY = "moved_ft"


# How many times it has taken the Dash action this turn (movement_ft).
DASHES_KEY = "dashes"


def walking_speed_ft(char: dict) -> int | None:
    """The speed char's reach on the map comes from, in use (Haste doubles
    it, Grappled makes it 0): its walking speed (a monster's
    speed_ground_ft, a player's speed), or with neither its highest other
    speed (the plan's Q7). None when it has no speed as a number."""
    for key in ("speed_ground_ft", "speed"):
        stored = char.get(key)
        if isinstance(stored, int) and not isinstance(stored, bool):
            return speed_in_use(char, stored)
    others = [
        char[key]
        for key in ("speed_fly_ft", "speed_climb_ft")
        if isinstance(char.get(key), int)
    ]
    return speed_in_use(char, max(others)) if others else None


def _in_force(char: dict, movement: Movement) -> bool:
    """Whether `movement` counts now: always, or one `after` an action only
    once char took it this turn (its Dash counted, its Disengage badge)."""
    if movement.after == "Dash":
        return dashes(char) > 0
    if movement.after == DISENGAGE:
        return DISENGAGE in (char.get("conditions") or ())
    return True


@dataclass(frozen=True)
class MovementRules:
    """What char's Movements in force add up to (movement_rules): each rule
    as Movement says it; the cheapest way to stand up when several give
    one."""

    past_larger: bool = False
    through_creatures: bool = False
    through_objects: bool = False
    shares_space: bool = False
    ignores_difficult: bool = False
    climbs: bool = False
    stands_up_ft: int | None = None
    sources: tuple[str, ...] = ()


def movement_rules(char: dict) -> MovementRules:
    """The rules for how char moves now, from every Movement it has that's
    in force (movements)."""
    found = [(source, m) for source, m in movements(char) if _in_force(char, m)]
    moves = [m for _, m in found]
    stands = [m.stands_up_ft for m in moves if m.stands_up_ft is not None]
    return MovementRules(
        past_larger=any(m.past_larger for m in moves),
        through_creatures=any(m.through_creatures for m in moves),
        through_objects=any(m.through_objects for m in moves),
        shares_space=any(m.shares_space for m in moves),
        ignores_difficult=any(m.ignores_difficult for m in moves),
        climbs=any(m.climbs for m in moves),
        stands_up_ft=min(stands) if stands else None,
        sources=tuple(dict.fromkeys(source for source, _ in found)),
    )


def can_pass_through(
    mover: dict, other: dict, rules: MovementRules | None = None
) -> bool:
    """Whether `mover` can move through `other`'s space (Player's Handbook,
    Moving Around Other Creatures): an ally's, an Incapacitated creature's,
    a Tiny creature's, or that of a creature two or more sizes larger or
    smaller. Or by what mover has (`rules`, its movement_rules): anyone's
    with Incorporeal Movement, a larger creature's with Halfling
    Nimbleness; and anyone can pass a Swarm, which others can occupy."""
    rules = rules if rules is not None else movement_rules(mover)
    return (
        are_allies(mover, other)
        or out_of_the_fight(other)
        or size_in_use(other) == CreatureSize.TINY
        or abs(size_rank(mover) - size_rank(other)) >= 2
        or rules.through_creatures
        or (rules.past_larger and size_rank(other) > size_rank(mover))
        or rules.shares_space
        or movement_rules(other).shares_space
    )


def can_share_space(
    mover: dict, other: dict, rules: MovementRules | None = None
) -> bool:
    """Whether `mover` can end a move in `other`'s space, which nobody
    willingly can (Moving Around Other Creatures) but a Swarm, in anyone's
    and anyone in its."""
    rules = rules if rules is not None else movement_rules(mover)
    return rules.shares_space or movement_rules(other).shares_space


def is_difficult_for(mover: dict, other: dict) -> bool:
    """Whether `other`'s space is Difficult Terrain to `mover` (Rules
    Glossary, Difficult Terrain: a creature that isn't Tiny or your ally)."""
    return not are_allies(mover, other) and size_in_use(other) != CreatureSize.TINY


def has_climb_speed(char: dict) -> bool:
    """Whether char has a Climb Speed, which climbs at no extra cost."""
    climb = char.get("speed_climb_ft")
    return isinstance(climb, int) and not isinstance(climb, bool) and climb > 0


def stand_up_ft(char: dict) -> int | None:
    """What righting itself from Prone costs char, in feet of movement
    (Rules Glossary, Prone: "half your Speed (round down)"), or a feature's
    less (Athlete's Hop Up: 5 feet); None when it has no speed as a number.
    A Speed of 0 can't right itself, which is the caller's to say."""
    speed = walking_speed_ft(char)
    own = movement_rules(char).stands_up_ft
    if speed is None:
        return own
    return speed // 2 if own is None else min(speed // 2, own)


def dashes(char: dict) -> int:
    """How many times char has taken the Dash action this turn."""
    return int(char.get(DASHES_KEY, 0))


def movement_ft(char: dict) -> int | None:
    """How far char can move this turn by the speed it moves by (mode_of:
    its Speed, or its Fly Speed, ...), and its Speed more for each Dash it
    has taken (Rules Glossary, Dash: "The increase equals your Speed after
    applying any modifiers"; a creature with no Speed, its speed's). What
    it moved already counts against a new speed (Speed: "subtract the
    distance already moved from the new speed": remaining_ft). None when it
    has no speed as a number."""
    speed = speed_of_mode(char)
    if speed is None:
        speed = walking_speed_ft(char)
    if speed is None:
        return None
    return speed + dashes(char) * (walking_speed_ft(char) or speed)


def remaining_ft(char: dict) -> int:
    """How far char can still move this turn: its movement (its walking
    speed in use, with its Dashes) less what it has moved (0 with no speed)."""
    return max((movement_ft(char) or 0) - int(char.get(MOVED_KEY, 0)), 0)
