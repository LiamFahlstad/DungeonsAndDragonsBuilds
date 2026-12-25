"""Setting a simulated fight up: who of the party fights an encounter, how
many there are of each of its monsters, and the fight's combatants, made
fresh for every run.

The party's characters are built once, before the runs: a fight never
changes a Character, only the combatant dicts made from it (combat/fight/
new_combatant.py), and those are made again for each run, as are the stat
blocks of everyone else. Nothing here rolls dice, imports Qt or reads a log
file."""

from collections.abc import Mapping
from dataclasses import dataclass, field, replace

from combat.encounters import party_allies
from combat.encounters.campaign import character_names
from combat.encounters.config import (
    CombatantSpec,
    EncounterSpec,
    PartySpec,
    resolve_players,
    split_taking_part,
)
from combat.fight.new_combatant import (
    combatant_from_character,
    combatant_from_stat_block,
)
from combat.fight.replay import slots_by_level
from combat.fight.stats import _default_stats
from engine.character.character import Character


@dataclass(frozen=True)
class Lineup:
    """Who fights in one variant of an encounter. `left_out`: party members
    and party allies who stay out of it, each as (part of) one name, the way
    an encounter's `players` names them. `counts`: how many there are of the
    encounter's monster lines, by line name (line_name); 0 leaves the line
    out. A line not in `counts` keeps the encounter's count."""

    left_out: tuple[str, ...] = ()
    counts: Mapping[str, int] = field(default_factory=dict)


@dataclass(frozen=True)
class FightSetup:
    """An encounter ready to be fought again and again: the party's
    characters taking part (built once), the names of the party allies
    taking part, and the encounter with its monster counts set.
    fresh_combatants makes a run's combatants from it."""

    characters: list[Character]
    party_allies: list[CombatantSpec]
    ally_names: list[str]
    encounter: EncounterSpec


def line_name(line: CombatantSpec) -> str:
    """What a Lineup's `counts` calls an encounter's monster line: its name,
    or its stat block's class name when it has none ("Coal Crow",
    "Krampus")."""
    return line.name or line.monster.__name__


def set_up(
    encounter: EncounterSpec,
    party: PartySpec,
    characters: list[Character],
    lineup: Lineup,
) -> FightSetup:
    """`encounter` as `lineup` changes it, fought by those of the party
    taking part: its members (`characters`, the party built once) and allies
    that the encounter's `players` names (everyone, for None), but for those
    `lineup` leaves out. Raises UnknownPlayer for a name left out that
    matches no one taking part, or several, and ValueError for a count that
    names no monster line, or two, or is below 0."""
    taking_part = split_taking_part(
        encounter.players, character_names(characters), party.ally_names()
    )
    left_out = set(
        resolve_players(list(lineup.left_out), taking_part.members + taking_part.allies)
    )
    return FightSetup(
        characters=[
            character
            for character in characters
            if character.character_name in taking_part.members
            and character.character_name not in left_out
        ],
        party_allies=list(party.allies),
        ally_names=[name for name in taking_part.allies if name not in left_out],
        encounter=replace(
            encounter, monsters=_counted(encounter.monsters, lineup.counts)
        ),
    )


def _counted(
    lines: list[CombatantSpec], counts: Mapping[str, int]
) -> list[CombatantSpec]:
    """`lines` with the counts `counts` gives them, the lines counted 0 left
    out."""
    names = [line_name(line) for line in lines]
    for name, count in counts.items():
        if names.count(name) != 1:
            raise ValueError(
                f"{name!r} names {names.count(name)} of the encounter's monster"
                f" lines, not one: they are {names}"
            )
        if count < 0:
            raise ValueError(f"{name!r}: a count can't be below 0, not {count}")
    counted = [
        replace(line, count=counts.get(name, line.count))
        for line, name in zip(lines, names)
    ]
    return [line for line in counted if line.count > 0]


def fresh_combatants(setup: FightSetup) -> list[dict]:
    """A new run's combatants, each a new dict at full Hit Points with no
    statistics yet, in the order the combat window lists them: the
    players, the party's allies, the encounter's own allies, then its
    monsters. Allies are marked as on the party's side (combat/lasting_
    effects/sides.py says who is), the party's allies also as making Death
    Saving Throws. Each has a spell slot table of its own: a
    character without spellcasting hands out its sheet's own (empty) one.
    """
    players = [combatant_from_character(c) for c in setup.characters]
    allies = [
        party_allies.mark(combatant_from_stat_block(block))
        for spec in setup.party_allies
        for block, name in zip(spec.build(), spec.names())
        if name in setup.ally_names
    ]
    encounter_allies = [
        party_allies.mark_encounter_ally(combatant_from_stat_block(block))
        for spec in setup.encounter.allies
        for block in spec.build()
    ]
    monsters = [
        combatant_from_stat_block(block)
        for spec in setup.encounter.monsters
        for block in spec.build()
    ]
    combatants = players + allies + encounter_allies + monsters
    for char in combatants:
        char["stats"] = _default_stats()
        char["spell_slots"] = slots_by_level(char.get("spell_slots"))
    return combatants
