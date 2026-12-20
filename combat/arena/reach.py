"""A creature's reach on the battle map and who strikes as a walk leaves or
enters it, with no Qt: Opportunity Attacks (Rules Glossary, Opportunity
Attacks) and Polearm Master's Reactive Strike, along the cells of the walk
(walking.walk_path).
"""

from __future__ import annotations

from typing import Iterable

from character_content.features.character_feats.general_feats import PolearmMaster
from character_content.items.weapons.simple_melee import Quarterstaff, Spear
from combat.arena.arena import (
    ArenaSettings,
    are_allies,
    distance_from,
    out_of_the_fight,
    position,
)
from combat.arena.geometry import Cell
from combat.definitions import ActionCost
from rules.weapons import WeaponProperty

# Rules Glossary, Reach: 5 feet, 10 with a Reach weapon.
MELEE_REACH_FT = 5
REACH_WEAPON_FT = 10

_STAT_BLOCK_SECTIONS = ("actions", "bonus_actions", "reactions", "legendary_actions")


def reach_ft(char: dict) -> int:
    """How far char's melee attacks reach (Rules Glossary, Reach: 5 feet,
    10 with a Reach weapon): a monster's longest reach in its stat block
    (its attack effect's or a MeleeAttack's `reach_ft`), a
    player's 10 feet with a Reach weapon; else 5 feet."""
    reaches = [MELEE_REACH_FT]
    for key in _STAT_BLOCK_SECTIONS:
        for ability in char.get(key) or ():
            stated = ability.stated_distances()
            if stated is not None and stated.reach_ft is not None:
                reaches.append(stated.reach_ft)
    for weapon in char.get("_weapons_objects") or ():
        if WeaponProperty.REACH in weapon.properties:
            reaches.append(REACH_WEAPON_FT)
    return max(reaches)


def _in_reach_along(
    mover: dict, cells: list[Cell], other: dict, reach: int, settings: ArenaSettings
) -> list[bool]:
    """Whether mover is within `reach` feet of `other` at each of `cells`
    (its anchor on the way)."""
    inside = []
    for cell in cells:
        feet = distance_from(mover, cell, other, settings)
        inside.append(feet is not None and feet <= reach)
    return inside


def _can_react(mover: dict, other: dict) -> bool:
    """Whether `other` could take a Reaction against mover now: not on its
    side, not down or Incapacitated, its Reaction not used since its turn
    began."""
    if other is mover or are_allies(mover, other) or out_of_the_fight(other):
        return False
    return (other.get("action_uses") or {}).get(ActionCost.REACTION, 0) == 0


def opportunity_attackers(
    mover: dict,
    start: Cell,
    chars: Iterable[dict],
    settings: ArenaSettings,
    path: list[Cell] | None = None,
) -> list[dict]:
    """Who can make an Opportunity Attack as mover's walk from `start` to
    where it stands now takes it out of their reach (Rules Glossary,
    Opportunity Attacks): each creature not on its side, on the map, not
    down or Incapacitated, its Reaction not used since its turn began, that
    had mover in its reach at one cell of the walk and not at the next.
    `path` is the walk's cells (walk_path, `start` first), so a walk that
    passes through a reach, or leaves it and comes back, is caught (step
    23); without it only the walk's two ends are known."""
    end = position(mover)
    cells = list(path) if path else [start] + ([end] if end is not None else [])
    found = []
    for other in chars:
        if not _can_react(mover, other):
            continue
        inside = _in_reach_along(mover, cells, other, reach_ft(other), settings)
        if any(was and not now for was, now in zip(inside, inside[1:])):
            found.append(other)
    return found


# The weapons Polearm Master's Reactive Strike is made with, besides any
# Heavy Reach one: a magic Spear is a Spear; a Javelin shares Spear's
# family, SpearMedium, but isn't one.
_POLEARMS = (Quarterstaff, Spear)


def _polearm_reach_ft(char: dict) -> int | None:
    """The reach char has with a weapon it holds that Polearm Master's
    Reactive Strike is made with (a Quarterstaff, a Spear, or one with the
    Heavy and Reach properties), when it has the feat; None otherwise. A
    player's weapons are taken to be held, as the picker lists them."""
    features = char.get("_feature_objects") or ()
    if not any(isinstance(f, PolearmMaster) for f in features):
        return None
    reaches = []
    for weapon in char.get("_weapons_objects") or ():
        properties = weapon.properties
        named = isinstance(weapon, _POLEARMS)
        heavy_reach = (
            WeaponProperty.HEAVY in properties and WeaponProperty.REACH in properties
        )
        if named or heavy_reach:
            reach = WeaponProperty.REACH in properties
            reaches.append(REACH_WEAPON_FT if reach else MELEE_REACH_FT)
    return max(reaches) if reaches else None


def reactive_strikers(
    mover: dict,
    path: list[Cell],
    chars: Iterable[dict],
    settings: ArenaSettings,
) -> list[dict]:
    """Who can make Polearm Master's Reactive Strike on mover, whose walk
    along `path` entered the reach it has with its polearm ("a creature
    that enters the reach you have with that weapon"): each that could react
    now (as an Opportunity Attack's attacker), had mover outside that reach
    at one cell of the walk and inside it at the next. Disengage doesn't
    stop it: it isn't an Opportunity Attack."""
    found = []
    for other in chars:
        reach = _polearm_reach_ft(other)
        if reach is None or not _can_react(mover, other):
            continue
        inside = _in_reach_along(mover, path, other, reach, settings)
        if any(now and not was for was, now in zip(inside, inside[1:])):
            found.append(other)
    return found
