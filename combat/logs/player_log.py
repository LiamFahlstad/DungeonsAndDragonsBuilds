"""The party's player log, campaigns/<C>/player_logs/main_party.json: a
short journal of where the party has been, which together with the encounter
logs it points to gives the party's current state.

The two logs split the work:

- An encounter log (combat_logs/<encounter id>.json, prepared from the
  campaign's encounters.py; see combat/fight/encounter_log.py) holds everything
  that happened in one fight, in detail: every event, players' included, with
  its structured action and value.
- A between-encounters log (combat_logs/between_encounters/<started>.json)
  holds what happened between two encounters or rests: a spell cast on the
  road, a trap's damage, a heal. It has an encounter log's shape (its events
  are all in "round_1", as there are no turns, and "combatants" holds the
  party's allies and summons as they were left), so it is replayed, counted
  and carried over like one.
- The player log holds one entry per encounter, rest or stretch between
  them, in the order the party went through them:

      {"type": "encounter", "scenario": "goblin_warband_ambush",
       "log": "../combat_logs/goblin_warband_ambush.json", "started_at": "..."}
      {"type": "between_encounters",
       "log": "../combat_logs/between_encounters/2026-11-07_14-02-11.json",
       "started_at": "..."}
      {"type": "short_rest", "started_at": "...", "events": [<heals, ...>]}
      {"type": "long_rest", "started_at": "..."}

  "log" is the log's path relative to the player log's folder. A short rest
  has no log of its own: its few events (heals, regained feature uses) are
  kept on its line.

The party's current state (HP, conditions, spell slots, ...) is their
character sheets with the player events of every log listed since the last
long rest replayed onto them. Restarting a fight drops its entry, so the
fight no longer counts.

Older player logs embedded each session's events ("round_<n>" lists) in the
entry itself instead of pointing to a log, and had "adventure" entries with
logs of their own; those entries are still read."""

import os
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from pathlib import Path

from combat.logs.files import read_json, write_json
from utils.wording import title_from_id


class SessionType(StrEnum):
    """A player-log entry's "type". The log keeps the text, which a member
    equals."""

    ENCOUNTER = "encounter"
    SHORT_REST = "short_rest"
    LONG_REST = "long_rest"
    BETWEEN_ENCOUNTERS = "between_encounters"


# What the log's feed calls each kind of entry, by its "type". An older
# log's "adventure" entries are named too.
_SESSION_LABELS: dict[str, str] = {
    SessionType.ENCOUNTER: "Encounter",
    SessionType.SHORT_REST: "Short rest",
    SessionType.LONG_REST: "Long rest",
    SessionType.BETWEEN_ENCOUNTERS: "Between encounters",
    "adventure": "Adventure",
}

# The folder, inside a campaign's combat_logs/, of its between-encounters logs.
BETWEEN_ENCOUNTERS_DIR = "between_encounters"
BETWEEN_ENCOUNTERS_TITLE = "Between encounters"


def timestamp(moment: datetime) -> str:
    """How a log writes a time: "2026-11-07T14:02:11"."""
    return moment.isoformat(timespec="seconds")


def now() -> str:
    """The time now, as a log writes it (timestamp)."""
    return timestamp(datetime.now())


def session_label(session: dict) -> str:
    """e.g. "Encounter: Wrath of Durmor", "Long rest", "Adventure";
    "Session" for an entry with no type the feed knows."""
    label = _SESSION_LABELS.get(session.get("type", ""), "Session")
    if session.get("scenario"):
        return f"{label}: {title_from_id(session['scenario'])}"
    return label


def is_round_key(key: str) -> bool:
    return key.startswith("round_") and key.split("_", 1)[1].isdigit()


@dataclass(frozen=True)
class Round:
    """One round of an encounter log: its number and its events, in order.
    Every event is a dict: an old log's plain-text line is {"text": line}."""

    number: int
    events: list[dict]


def _as_event(event: dict | str) -> dict:
    """An event as a dict, whichever way the log stored it."""
    return event if isinstance(event, dict) else {"text": event}


def rounds(data: dict) -> list[Round]:
    """The "round_<n>" lists of an encounter log (or of an old player-log
    entry that embedded its events), in round order."""
    found = []
    for key, events in data.items():
        if is_round_key(key):
            number = int(key.split("_", 1)[1])
            found.append(Round(number, [_as_event(event) for event in events]))
    return sorted(found, key=lambda each: each.number)


def round_events(data: dict) -> list[dict]:
    """The structured events (with an "action") of an encounter log, in the
    order they happened: round by round, each round's in its order."""
    return [
        event for each in rounds(data) for event in each.events if "action" in event
    ]


def has_round_events(data: dict) -> bool:
    """True if any "round_<n>" list in an encounter log or an old embedded
    player-log session has an entry."""
    return any(each.events for each in rounds(data))


def log_ref(player_log_path: str | Path, log_path: str | Path) -> str:
    """How the player log at `player_log_path` points to the encounter log
    at `log_path`: its path relative to the player log's folder."""
    rel = os.path.relpath(
        Path(log_path).resolve(), Path(player_log_path).resolve().parent
    )
    return rel.replace(os.sep, "/")


# A campaign's log folders before they were snake_case (2026-12-20). A player
# log written before then, or restored from a backup, still names them.
_OLD_LOG_FOLDERS = {
    "../CombatLogs/BetweenEncounters/": f"../combat_logs/{BETWEEN_ENCOUNTERS_DIR}/",
    "../CombatLogs/": "../combat_logs/",
}


def resolve_log(player_log_path: str | Path, ref: str) -> Path:
    """The encounter log a player log's entry points to (`ref`, relative to
    the player log's folder), read through the old folder names too."""
    for old, new in _OLD_LOG_FOLDERS.items():
        if ref.startswith(old):
            ref = new + ref.removeprefix(old)
            break
    return (Path(player_log_path).parent / ref).resolve()


def session_rounds(session: dict, player_log_path: str | Path) -> dict[str, list]:
    """The "round_<n>" event lists of one player-log entry: read from the
    encounter log it points to, a short rest's own "events", or embedded in
    old entries. A log that isn't on this machine contributes nothing."""
    if "events" in session:
        return {"round_1": session["events"]}
    if "log" not in session:
        return {k: v for k, v in session.items() if is_round_key(k)}
    path = resolve_log(player_log_path, session["log"])
    if not path.exists():
        return {}
    data = read_json(path)
    return {k: v for k, v in data.items() if is_round_key(k)}


def with_events(sessions: list[dict], player_log_path: str | Path) -> list[dict]:
    """Each entry with its events filled in (see session_rounds), in the
    shape replay and statistics read: the entry's keys plus its round lists."""
    return [
        {
            **{k: v for k, v in s.items() if not is_round_key(k)},
            **session_rounds(s, player_log_path),
        }
        for s in sessions
    ]


def since_long_rest(sessions: list[dict]) -> list[dict]:
    """The entries after the last long rest: what the party's current state
    is made of."""
    last_rest = max(
        (i for i, s in enumerate(sessions) if s.get("type") == SessionType.LONG_REST),
        default=-1,
    )
    return sessions[last_rest + 1 :]


def worth_keeping(session: dict, player_log_path: str | Path) -> bool:
    """False for an entry in which nothing happened: an old embedded session
    without events, or one whose encounter log exists but is empty. An entry
    whose log isn't on this machine is kept."""
    if session.get("type") == SessionType.LONG_REST or "combatants" in session:
        return True
    if "log" not in session:
        return has_round_events(session) or bool(session.get("events"))
    path = resolve_log(player_log_path, session["log"])
    return not path.exists() or has_round_events(
        session_rounds(session, player_log_path)
    )


def load(player_log_path: str | Path) -> dict:
    path = Path(player_log_path)
    if not path.exists():
        return {"sessions": []}
    data = read_json(path)
    data.setdefault("sessions", [])
    return data


def long_rest_entry() -> dict:
    """A long rest: from here on the party starts from their full character
    sheets again. Earlier entries stay for the statistics."""
    return {"type": SessionType.LONG_REST, "started_at": now()}


def between_encounters_log_path(combat_log_dir: str | Path, started: datetime) -> Path:
    """A new between-encounters log for a stretch that started at `started`:
    combat_logs/between_encounters/<its time>.json ("2026-11-07_14-02-11"),
    numbered when one of that name is already there."""
    folder = Path(combat_log_dir) / BETWEEN_ENCOUNTERS_DIR
    stem = started.strftime("%Y-%m-%d_%H-%M-%S")
    path = folder / f"{stem}.json"
    number = 2
    while path.exists():
        path = folder / f"{stem}_{number}.json"
        number += 1
    return path


def is_between_encounters_log(data: dict) -> bool:
    """Whether `data` is a between-encounters log (its header's "type")."""
    return data.get("type") == SessionType.BETWEEN_ENCOUNTERS


def current_between_encounters(sessions: list[dict]) -> dict | None:
    """The between-encounters entry the party is still in: the last entry,
    when it is one. An encounter or a rest after it ends that stretch."""
    if sessions and sessions[-1].get("type") == SessionType.BETWEEN_ENCOUNTERS:
        return sessions[-1]
    return None


def append_long_rest(player_log_path: str | Path):
    """Record a long rest (see long_rest_entry) in the player log file."""
    data = load(player_log_path)
    data["sessions"].append(long_rest_entry())
    write_json(player_log_path, data)
