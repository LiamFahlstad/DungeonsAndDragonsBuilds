"""Each encounter's log, campaigns/<C>/combat_logs/<encounter id>.json:
setting it up, how far the fight in it got, and starting it over.

The encounter is set up by its EncounterSpec in the campaign's encounters.py
(campaigns/ENCOUNTERS.md), not by its log. Until the combat window
opens the encounter, its log is an empty JSON file, {} (or missing):
`python -m tools.prepare_encounters` checks the config and empties
every log whose fight hasn't started (empty_log). Opening the encounter sets
the log up from the config (prepare_log), as

    {"encounter": <id>, "title": ..., "players": [<who takes part>],
     "round_number": 1, "combatants": [<allies, monsters: name and "from">]}

and the combat window then adds one "round_<n>" list of events per round
played, keeping "combatants" and "round_number" current, and once combat has started ORDER_KEY (everyone's names, players
too, in turn order) and TURN_KEY (whose turn it is), which continuing the
fight starts from. Each event is {"text": ..., "character": ..., "action": ...,
"value": ...}; the last three are there when the event changed someone's
state (damage, a spell slot, a condition, ...), which is what the party's
state is replayed from (see combat/logs/player_log.py). Logs written before that
hold plain text strings. An event players may read on the player link also has
PUBLIC_KEY, set when it was logged; without it, it stays the GM's.

A combatant in "combatants" is its name, how to build it again from the code
(combat/fight/combatant.py's FROM_KEY) and, once the fight is going, its fight
state; its Hit Points, conditions, death saves, spell slots and statistics
are replayed from the events, like the party's (combat/fight/rebuild.py).

A log without any events is a fight that never got going, so there is
nothing in it to continue. A fight the GM ended (End Encounter) has ENDED_KEY,
the time it ended; continuing it takes that back out."""

import dataclasses
import json
import os
import re
from dataclasses import dataclass
from datetime import datetime
from enum import Enum, StrEnum
from pathlib import Path

import attr

from combat.arena.arena import POSITION_KEY
from combat.arena.grapples import GRAPPLER_KEY
from combat.arena.lasting import ACTIVE_SPELLS_KEY
from combat.arena.movement import DASHES_KEY, MOVED_KEY
from combat.arena.speeds import ALTITUDE_KEY, MODE_KEY
from combat.logged_actions import Action
from combat.lasting_effects.active_effects import KEY as ACTIVE_EFFECTS_KEY
from combat.logs.combatant_origin import FROM_KEY, START_KEY, DefinitionKind
from combat.logs.files import read_json, write_json
from combat.encounters.scenario import CombatScenario
from combat.fight.new_combatant import combatant_name, create_name
from combat.fight.summoning import is_summon_event
from combat.logs.player_log import (
    SessionType,
    has_round_events,
    log_ref,
    round_events,
)
from rules.dice import Dice

# When the fight was ended, in an encounter log and in its player-log entry.
ENDED_KEY = "ended_at"
# In a restarted log's backup: the player-log entries the restart took out.
UNDONE_SESSIONS_KEY = "undone_player_log_entries"
# The keys a prepared log starts with, before "round_number" and "combatants".
# The turn order, by name, and whose turn it is (the first of a group's).
ORDER_KEY = "initiative_order"
TURN_KEY = "turn"
# What a fight in progress keeps on each player, by name: players aren't in
# "combatants", and replaying their log doesn't bring these back. Logs from
# before active_effects kept its parts in keys of their own
# (combat/lasting_effects/active_effects.py's OLD_KEYS, read by upgrade_old_keys).
PLAYER_FIGHT_STATE_KEY = "player_fight_state"
PLAYER_FIGHT_KEYS = (
    ACTIVE_SPELLS_KEY,
    "concentration_checks",
    ACTIVE_EFFECTS_KEY,
    # Where a player is on the battle map, how far they moved this turn and
    # how many times they took the Dash action in it.
    POSITION_KEY,
    MOVED_KEY,
    DASHES_KEY,
    # Who has them Grappled, by name.
    GRAPPLER_KEY,
    # The speed they move by and how high they fly.
    MODE_KEY,
    ALTITUDE_KEY,
    # What they've spent of their turn (an Action, their Reaction), and what
    # the attack rolls against them tell of their AC (attack_rolls.py).
    # Their in-fight "stats" aren't kept here: replaying the party's history
    # rebuilds them, the ones they earn as the source too.
    "action_uses",
    # Whether they've spent a slot on a spell this turn, whoever's it is.
    "slot_spent_this_turn",
    # The consumables they used up in this fight, by item name: only this
    # one's, as the count they carry stays on their sheet.
    "items_used",
    "ac_above",
    "ac_at_most",
)
# The fight's battle map settings (combat/arena/arena.py, ArenaSettings).
ARENA_KEY = "arena"
HEADER_KEYS = ("encounter", "title", "players")
# Marks an event players may read (combat/fight/player_knowledge.py's may_read_log_line).
PUBLIC_KEY = "public"
# The "[Goblin's turn] " an event's line starts with during a turn.
TURN_PREFIX = re.compile(r"\[(.+?)'s turn\] (.*)", re.DOTALL)


class LogJSONEncoder(json.JSONEncoder):
    """The combat model (CombatEffect, its modifiers) is attrs classes and
    dataclasses, not natively JSON-serializable: encode them as dicts."""

    def default(self, o):
        if isinstance(o, Dice):
            return str(o)
        if isinstance(o, Enum):
            # One that isn't a str or int (HALF_DAMAGE): its value.
            return o.value
        if _is_record(o):
            return _encode(o)
        return super().default(o)


def _is_record(value) -> bool:
    """A dataclass or attrs instance, which _encode writes field by field.
    A Dice is an attrs class too: callers check it first, to write its text."""
    if isinstance(value, type):
        return False
    return dataclasses.is_dataclass(value) or attr.has(type(value))


def _encode(value):
    """`dataclasses.asdict`, for attrs classes too, with a Dice as its
    text."""
    if isinstance(value, Dice):
        # Its text, as from_dict reads it back: not asdict's terms and bonus.
        return str(value)
    if _is_record(value):
        names = (
            [a.name for a in attr.fields(type(value))]
            if attr.has(type(value))
            else [f.name for f in dataclasses.fields(value)]
        )
        return {name: _encode(getattr(value, name)) for name in names}
    if isinstance(value, (list, tuple)):
        return [_encode(v) for v in value]
    if isinstance(value, dict):
        return {k: _encode(v) for k, v in value.items()}
    return value


def scenario_log_path(combat_log_dir: str | Path, scenario_name: str) -> Path:
    return Path(combat_log_dir) / f"{scenario_name}.json"


def event_text(event) -> str:
    """The line an event shows as; old logs store just that line."""
    return event["text"] if isinstance(event, dict) else event


def write_log(path: str | Path, data: dict):
    """Write the encounter log at `path` all at once (combat/logs/files.py)."""
    write_json(path, data, LogJSONEncoder)


def _plain(data: dict) -> dict:
    """`data` as it reads back from a file (dataclasses as dicts, ...)."""
    return json.loads(json.dumps(data, cls=LogJSONEncoder))


def prepared_log(scenario: CombatScenario, players: list[str]) -> dict:
    """What the log of `scenario` (a CombatScenario) starts as: its header,
    round 1, and its allies and monsters, each as its name and how to build
    it (FROM_KEY), never its stat block:
    opening the encounter builds them from the code, at full HP. `players`
    are the character names of the party members taking part. The party's
    allies taking part come first (combat/encounters/party_allies.py), so opening the
    encounter can bring them to how they are now; then the encounter's own
    allies, on the party's side. Players' summons aren't in it: they join
    when they're summoned, or when one is still out from an earlier
    encounter (combat/fight/summoning.py); older logs were prepared with a
    hidden companion for each player."""
    return {
        "encounter": scenario.name,
        "title": scenario.display_title,
        "players": list(players),
        "round_number": 1,
        "combatants": [
            _definition_of(c, DefinitionKind.PARTY_ALLY)
            for c in scenario.build_party_allies()
        ]
        + [_definition_of(c, DefinitionKind.ENCOUNTER) for c in scenario.allies()]
        + [
            _definition_of(c, DefinitionKind.ENCOUNTER)
            for c in scenario.build_combatants()
        ],
    }


def _definition_of(stat_block, kind: DefinitionKind) -> dict:
    """A prepared log's entry for the combatant `stat_block` makes: its name
    and how to build it again."""
    origin: dict[str, str] = {"kind": kind.value}
    if kind is DefinitionKind.ENCOUNTER:
        origin["create_name"] = create_name(stat_block)
    return {"name": combatant_name(stat_block), FROM_KEY: origin}


def encounter_ally_names(scenario: CombatScenario) -> list[str]:
    """The names the combatants of `scenario`'s own allies (a CombatScenario's
    `allies`) have in its log."""
    return [combatant_name(c) for c in scenario.allies()]


def is_prepared(path: str | Path) -> bool:
    """Whether the log at `path` was prepared for its encounter (and so can be
    played)."""
    path = Path(path)
    if not path.exists():
        return False
    return "encounter" in read_json(path)


def prepare_log(
    path: str | Path,
    scenario: CombatScenario,
    players: list[str],
    write: bool = True,
) -> str:
    """Set up the log of `scenario` at `path` from its config (unless `write`
    is False), and say what happened:
    "prepared" (it was missing or empty, {}), "updated" (not started, but the
    config changed), "unchanged", or "in progress" for a fight that got
    going, which is left as it is except for a header it didn't have yet
    ("in progress, header added"; its last-played time is kept)."""
    path = Path(path)
    fresh = _plain(prepared_log(scenario, players))
    data = read_json(path) if path.exists() else {}
    if not data:
        if write:
            write_log(path, fresh)
        return "prepared"
    if has_round_events(data):
        missing = {k: fresh[k] for k in HEADER_KEYS if k not in data}
        if not missing:
            return "in progress"
        if write:
            times = (path.stat().st_atime, path.stat().st_mtime)
            write_log(path, {**missing, **data})
            os.utime(path, times)
        return "in progress, header added"
    if data == fresh:
        return "unchanged"
    if write:
        write_log(path, fresh)
    return "updated"


class LogPreparation(StrEnum):
    """What empty_log did to an encounter's log, as the prepare tool says it."""

    # It was missing.
    CREATED_EMPTY = "created empty"
    # It already was.
    EMPTY = "empty"
    # Set up, but not started: the config sets it up again when it's opened.
    EMPTIED = "emptied"
    # A fight that got going, left as it is.
    IN_PROGRESS = "in progress"
    ENDED = "ended"


def empty_log(path: str | Path, write: bool = True) -> LogPreparation:
    """Make the log at `path` an empty {} until its encounter is opened,
    unless its fight started (unless `write` is False), and say what
    happened."""
    path = Path(path)
    if not path.exists():
        if write:
            write_log(path, {})
        return LogPreparation.CREATED_EMPTY
    data = read_json(path)
    if not data:
        return LogPreparation.EMPTY
    if has_round_events(data):
        if ENDED_KEY in data:
            return LogPreparation.ENDED
        return LogPreparation.IN_PROGRESS
    if write:
        write_log(path, {})
    return LogPreparation.EMPTIED


@dataclass
class EncounterLogStatus:
    round_number: int
    # Combatants in the log, and how many of them are above 0 HP.
    total: int
    standing: int
    last_played: datetime
    # The GM ended the fight (End Encounter).
    ended: bool = False

    def describe(self) -> str:
        """e.g. "Round 4, 5 of 9 standing, last played 2026-10-20 21:14", or
        "Ended in round 4, ..." for a fight the GM ended."""
        if self.standing:
            standing = f"{self.standing} of {self.total} standing"
        elif self.total:
            standing = f"all {self.total} down"
        else:
            standing = "no monsters"
        where = (
            f"Ended in round {self.round_number}"
            if self.ended
            else f"Round {self.round_number}"
        )
        return f"{where}, {standing}, last played {self.last_played:%Y-%m-%d %H:%M}"


def read_log_status(path: str | Path | None) -> EncounterLogStatus | None:
    """How far the fight in the log at `path` got, or None when there is
    nothing to continue: no log, or no event logged yet."""
    if path is None or not Path(path).exists():
        return None
    path = Path(path)
    data = read_json(path)
    if not has_round_events(data):
        return None
    combatants = data.get("combatants") or []
    return EncounterLogStatus(
        round_number=data.get("round_number", 1),
        total=len(combatants),
        standing=sum(1 for c in combatants if _standing(c, data)),
        last_played=datetime.fromtimestamp(path.stat().st_mtime),
        ended=ENDED_KEY in data,
    )


def _standing(entry: dict, data: dict) -> bool:
    """Whether the combatant of the log entry `entry` is above 0 Hit Points
    as the log `data` left it, as its events tell: down once it's knocked
    out, up again once it regains Hit Points, is revived or is summoned
    again."""
    name = entry.get("name")
    up = entry.get(FROM_KEY, {}).get(START_KEY, {}).get("hp", 1) > 0
    for event in round_events(data):
        action, value = event["action"], event.get("value")
        if action == Action.SUMMON and is_summon_event(value):
            up = up or name in value["names"]
        if event.get("character") != name or not isinstance(value, dict):
            continue
        if action in (Action.DAMAGE, Action.LOSE_HIT_POINTS) and value.get("knockout"):
            up = False
        elif (action == Action.HEAL and value.get("heal", 0) > 0) or (
            action == Action.REVIVE
        ):
            up = True
    return up


def attempt_entries(
    path: str | Path, player_log_path: str | Path, sessions: list[dict]
) -> list[dict]:
    """The player-log entries for the fight in the encounter log at `path`:
    the one pointing to it, plus, from player logs that embedded their events,
    the encounter sessions of the same scenario."""
    ref = log_ref(player_log_path, path)
    scenario = Path(path).stem
    return [
        s
        for s in sessions
        if s.get("log") == ref
        or (
            "log" not in s
            and s.get("type") == SessionType.ENCOUNTER
            and s.get("scenario") == scenario
        )
    ]


def restart_log(
    path: str | Path,
    fresh: dict,
    player_log_data: dict | None = None,
    player_log_path: str | Path | None = None,
) -> Path | None:
    """Put the log at `path` back to `fresh` (its prepared_log) so the
    encounter starts over, as if the fight in it never happened. A fight that
    got going is first copied to a timestamped sibling,
    <encounter>_restarted_<timestamp>.json, which is returned. Its entries are
    taken out of `player_log_data` (in place), so the party is as they were
    before it, and kept in that copy under UNDONE_SESSIONS_KEY."""
    path = Path(path)
    backup = None
    if read_log_status(path) is not None:
        data = read_json(path)
        if player_log_data is not None and player_log_path is not None:
            sessions = player_log_data["sessions"]
            undone = attempt_entries(path, player_log_path, sessions)
            sessions[:] = [s for s in sessions if not any(s is u for u in undone)]
            data[UNDONE_SESSIONS_KEY] = undone
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        backup = path.with_name(f"{path.stem}_restarted_{timestamp}.json")
        write_log(backup, data)
    write_log(path, fresh)
    return backup
