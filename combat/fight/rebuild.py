"""A log's non-player combatants built again from their definitions, Qt-free
(Notes/done/lean-encounter-logs-plan.md, phase 1).

An encounter log keeps of a monster, ally or summon only its name, how to
build it again (FROM_KEY: its DefinitionKind and what that kind needs) and
its fight state (FIGHT_STATE_KEYS), never its stat block. Reopening the
fight builds it from its definition as the code has it now
(combatant_from_definition), brings it to what it started the fight with
when that isn't its definition's (FROM_KEY's "start": Hit Points carried
over from an earlier fight, or set on the initiative screen), replays the
log's events onto it as the party's are replayed (replay_log_onto: Hit
Points, conditions, death saves, spell slots, statistics), and lays its
fight state on top (lay_fight_state). One handed to the combat window whole
(as tests do) has no FROM_KEY: its log keeps its name and fight state, and
it can't be built again (MissingDefinition)."""

import copy
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import combat.encounters.party_allies as PartyAllies
from combat.logged_actions import Action
from combat.encounters.config import CombatantSpec
from combat.logs.files import read_json
from combat.fight.new_combatant import combatant_from_stat_block
from combat.logs.player_log import has_round_events, round_events
from combat.encounters.scenario import CombatScenario
from combat.fight.summoning import (
    SLOT_KEY,
    SOURCE_KEY,
    SPEC_KEY,
    create,
    is_summon_event,
    source_for,
)
from engine.character.character import Character
from engine.spells.summons import SummonContext

from combat.logs.combatant_origin import FROM_KEY, START_KEY, DefinitionKind

from .combatant import FIGHT_STATE_KEYS
from .health import resync_bloodied
from .replay import apply_replay_action, slots_by_level
from .stats import _default_stats, credit_source, event_source_name


class MissingDefinition(LookupError):
    """A log's combatant whose definition the code no longer has (a monster
    class renamed, an encounter's entry or a party ally removed, a summon
    its owner's sheet no longer makes). args[0] is the message, naming it."""


@dataclass
class Definitions:
    """Where the combatants of a log are defined: the encounter it's of
    (None for a between-encounters log), the party's allies (PartySpec
    allies) and the players' sheets, by character name (whose summons they
    make)."""

    scenario: CombatScenario | None = None
    party_allies: list[CombatantSpec] = field(default_factory=list)
    sheets: dict[str, Character] = field(default_factory=dict)

    @classmethod
    def of(
        cls,
        characters: list[dict],
        scenario: CombatScenario | None = None,
        party_allies: list[CombatantSpec] | None = None,
    ) -> "Definitions":
        """The definitions for a log played with `characters` (the fight's:
        the players' sheets are theirs)."""
        sheets = {
            c["name"]: c["_stat_block"]
            for c in characters
            if c.get("_is_player") and isinstance(c.get("_stat_block"), Character)
        }
        allies = list(party_allies or [])
        if not allies and scenario is not None:
            allies = list(scenario.party_allies)
        return cls(scenario, allies, sheets)

    def read_log(self, path: Path) -> dict:
        """The log at `path` with its party allies and summons as it left
        them (expanded): what carrying them over to the next fight reads."""
        return expanded(read_json(path), self)


def ad_hoc_combatant(name: str, hp: int, ac: int) -> dict:
    """A combatant the GM adds by hand: a name, Hit Points and an AC, which
    are all its definition."""
    return {
        "name": name,
        "create_name": name,
        "hp": hp,
        "max_hp": hp,
        "ac": ac,
        "temp_hp": 0,
        "conditions": [],
        "visibility_states": [],
        "death_saves_fail": 0,
        "death_saves_success": 0,
        "stats": _default_stats(),
        "spell_slots": {},
        "Ability Scores": {},
        "Saving Throws": {},
        FROM_KEY: {"kind": DefinitionKind.AD_HOC.value, "hp": hp, "ac": ac},
    }


def note_start(char: dict, keys: tuple[str, ...]):
    """char (with FROM_KEY) starts the fight with its `keys` as they are now,
    not as its definition has them: rebuilding it starts it there too."""
    if FROM_KEY not in char:
        return
    start = char[FROM_KEY].setdefault(START_KEY, {})
    for key in keys:
        if key in char:
            start[key] = copy.deepcopy(char[key])


def combatant_from_definition(entry: dict, definitions: Definitions) -> dict:
    """The combatant of the log entry `entry` (one with FROM_KEY) as its
    definition makes it now, at what it started the fight with. Raises
    MissingDefinition when the code no longer has it."""
    origin = entry[FROM_KEY]
    kind = origin.get("kind")
    name = entry["name"]
    if kind == DefinitionKind.ENCOUNTER:
        char = _encounter_combatant(name, definitions.scenario)
    elif kind == DefinitionKind.PARTY_ALLY:
        char = _party_ally(name, definitions.party_allies)
    elif kind == DefinitionKind.SUMMON:
        char = _summon(name, origin, definitions.sheets)
    elif kind == DefinitionKind.AD_HOC:
        char = ad_hoc_combatant(name, origin["hp"], origin["ac"])
    else:
        raise MissingDefinition(f"{name}: no definition of the kind {kind!r}")
    char[FROM_KEY] = copy.deepcopy(origin)
    char["stats"] = _default_stats()
    start = origin.get(START_KEY)
    if start:
        for key, value in start.items():
            char[key] = copy.deepcopy(value)
        # As the window resyncs it after carrying one over.
        resync_bloodied(char)
    # Their levels as numbers, as the events name them.
    char["spell_slots"] = slots_by_level(char.get("spell_slots"))
    return char


def _encounter_combatant(name: str, scenario: CombatScenario | None) -> dict:
    if scenario is None:
        raise MissingDefinition(f"{name}: the log's encounter isn't known")
    for stat_block in scenario.build_combatants():
        char = combatant_from_stat_block(stat_block)
        if char["name"] == name:
            return char
    for stat_block in scenario.allies():
        char = combatant_from_stat_block(stat_block)
        if char["name"] == name:
            return PartyAllies.mark_encounter_ally(char)
    raise MissingDefinition(
        f"{name} is no longer one of the monsters or allies of the encounter"
        f" {scenario.name} (its EncounterSpec in the campaign's encounters.py)"
    )


def _party_ally(name: str, specs: list[CombatantSpec]) -> dict:
    for spec in specs:
        for stat_block in spec.build():
            char = combatant_from_stat_block(stat_block)
            if char["name"] == name:
                return PartyAllies.mark(char)
    raise MissingDefinition(
        f"{name} is no longer one of the party's allies (PartySpec.allies in"
        " the campaign's encounters.py)"
    )


def _summon(name: str, origin: dict, sheets: dict[str, Character]) -> dict:
    owner = origin.get("owner")
    sheet = sheets.get(owner or "")
    if sheet is None:
        raise MissingDefinition(f"{name}: its owner, {owner}, isn't in the fight")
    found = source_for(
        sheet,
        {
            SOURCE_KEY: origin.get("source"),
            SPEC_KEY: origin.get("spec"),
            SLOT_KEY: origin.get("slot"),
        },
    )
    if found is None:
        raise MissingDefinition(
            f"{name}: {owner}'s sheet no longer summons {origin.get('spec')}"
            f" ({origin.get('source')})"
        )
    ctx = SummonContext(choice=origin.get("choice"), slot_level=origin.get("slot"))
    char = create(sheet, found.summoner, found.spec, ctx, set())[0]
    char["name"] = name
    return char


def replay_log_onto(chars: list[dict], data: dict):
    """Bring each of `chars` (built again, at their start) to how the events
    of the log `data` left it: what happened to it and what it did to others
    (its statistics as a source). A summon that was summoned again in the
    fight under the same name starts over at that event."""
    events = round_events(data)
    first: dict[str, int] = {}
    for at, event in enumerate(events):
        value = event.get("value")
        if event["action"] == Action.SUMMON and is_summon_event(value):
            for name in value["names"]:
                first[name] = at + 1
    for char in chars:
        name = char["name"]
        for event in events[first.get(name, 0) :]:
            action, value = event["action"], event.get("value")
            if event_source_name(action, value) == name:
                credit_source(char.setdefault("stats", _default_stats()), action, value)
            if event.get("character") == name:
                apply_replay_action(char, action, value)


def lay_fight_state(char: dict, entry: dict):
    """Give char what the log entry `entry` kept of its fight state: each of
    FIGHT_STATE_KEYS as it holds it, and none it doesn't hold."""
    for key in FIGHT_STATE_KEYS:
        if key in entry:
            char[key] = copy.deepcopy(entry[key])
        else:
            char.pop(key, None)


def fight_state(char: dict) -> dict:
    """What an encounter log keeps of the non-player combatant char: its
    name, FROM_KEY (when it has one) and its fight state."""
    record = {"name": char["name"]}
    if FROM_KEY in char:
        record[FROM_KEY] = char[FROM_KEY]
    record.update({key: char[key] for key in sorted(FIGHT_STATE_KEYS) if key in char})
    return record


def rebuilt_combatants(data: dict, definitions: Definitions) -> list[dict]:
    """The log `data`'s combatants as the fight in it left them: each one
    built again, replayed and given its fight state (one not yet in a
    fight, in a log without events, has none). Raises MissingDefinition for
    one the code no longer has, or never had (no FROM_KEY)."""

    def build(entry: dict) -> dict:
        if FROM_KEY not in entry:
            raise MissingDefinition(
                f"{entry['name']} has no definition in the log: it was handed"
                " to the combat window whole"
            )
        return combatant_from_definition(entry, definitions)

    return _rebuilt(data, build)


def expanded(data: dict, definitions: Definitions) -> dict:
    """The log `data` with its party allies and summons as it left them
    (rebuilt_combatants), for the carry-overs that read how they left an
    earlier fight (combat/encounters/party_allies.py's ally_state, carry_summons_over).
    One whose definition is gone (an ally no longer with the party, a summon
    of a player not in this fight) and the encounter's own stay as the log
    holds them: nothing carries them over."""

    def build(entry: dict) -> dict | None:
        if entry.get(FROM_KEY, {}).get("kind") not in _CARRIED_KINDS:
            return None
        try:
            return combatant_from_definition(entry, definitions)
        except MissingDefinition:
            return None

    return {**data, "combatants": _rebuilt(data, build)}


# The kinds of combatant that carry over from one fight to the next.
_CARRIED_KINDS = (DefinitionKind.PARTY_ALLY, DefinitionKind.SUMMON)


def _rebuilt(data: dict, build: Callable[[dict], dict | None]) -> list[dict]:
    """The log `data`'s combatants, each one that `build` builds again
    (None: it doesn't, and it stays as the log holds it) replayed and given
    its fight state."""
    chars = []
    lean = []
    for entry in data.get("combatants", []):
        char = build(entry)
        if char is None:
            chars.append(entry)
            continue
        lean.append((char, entry))
        chars.append(char)
    replay_log_onto([char for char, _ in lean], data)
    if has_round_events(data):
        for char, entry in lean:
            lay_fight_state(char, entry)
    return chars
