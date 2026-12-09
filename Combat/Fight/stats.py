"""Battle statistics configuration."""

from pathlib import Path

import Combat.Logs.player_log as PlayerLog
from Combat.Definitions import Action
from Combat.Logs.files import read_json
from Core.Definitions import DamageType

SPELL_SLOT_LEVELS = range(1, 10)

# A long rest archives the player log to a sibling named
# "<stem>_long_rest_<YYYYmmdd_HHMMSS><suffix>" and then empties it.
LONG_REST_ARCHIVE_SUFFIX = "long_rest"

STAT_KEYS = (
    (
        "damage_dealt",
        "damage_taken",
        "healing_done",
        "healing_received",
        "temp_hp_granted",
        "temp_hp_received",
        "conditions_given",
        "conditions_received",
        "spell_slots_used",
        "spells_cast",
        "features_enabled",
        "knockouts",
        "times_downed",
        "deaths",
    )
    + tuple(f"damage_dealt_{dtype.name.lower()}" for dtype in DamageType)
    + tuple(f"damage_taken_{dtype.name.lower()}" for dtype in DamageType)
    + tuple(f"spell_slots_used_{level}" for level in SPELL_SLOT_LEVELS)
)

# Per-condition and per-spell breakdowns are open-ended (spells can apply custom
# pseudo-conditions by name, and the spell list isn't a fixed enum), so they're
# tracked as name -> count dicts instead of flat STAT_KEYS entries.
DICT_STAT_KEYS = (
    "conditions_given_by_name",
    "conditions_received_by_name",
    "spells_cast_by_name",
    "features_enabled_by_name",
)


def _default_stats() -> dict:
    stats: dict = {key: 0 for key in STAT_KEYS}
    for key in DICT_STAT_KEYS:
        stats[key] = {}
    return stats


def damage_dealt_key(damage_type: str) -> str:
    """Stat key tracking damage dealt of one specific damage type (e.g. "Fire")."""
    return f"damage_dealt_{damage_type.lower()}"


def damage_taken_key(damage_type: str) -> str:
    """Stat key tracking damage taken of one specific damage type (e.g. "Fire")."""
    return f"damage_taken_{damage_type.lower()}"


def spell_slots_used_key(level: int) -> str:
    """Stat key tracking spell slots used at one specific level (1-9)."""
    return f"spell_slots_used_{level}"


def increment_named_stat(stats: dict, dict_key: str, name: str):
    """Increment stats[dict_key][name], creating the nested dict/entry as needed."""
    by_name = stats.setdefault(dict_key, {})
    by_name[name] = by_name.get(name, 0) + 1


def _add_stat(stats: dict, key: str, amount: int):
    stats[key] = stats.get(key, 0) + amount


def is_counted_condition(value) -> bool:
    """Whether a logged ADD_CONDITION counts in the stats: a spell's badge
    beside the conditions it gave (Hold Person beside Paralyzed) is logged
    with "counted": False and doesn't. Older logs, without it, count."""
    return not (isinstance(value, dict) and value.get("counted") is False)


def death_save_fail_kills(value) -> bool:
    """Whether a logged DEATH_SAVE_FAIL is the one the creature dies of: its
    value is that bool, or, for damage taken at 0 Hit Points, a dict with
    "newly_dead" (damage.py's take_damage_at_zero_hp)."""
    if isinstance(value, dict):
        return bool(value.get("newly_dead"))
    return bool(value)


# The logged events that credit their "source_name" with a stat.
_SOURCE_ACTIONS = (Action.DAMAGE, Action.HEAL, Action.ADD_TEMP_HP, Action.ADD_CONDITION)


def event_source_name(action: str, value) -> str | None:
    """Who the logged event (action, value) credits as its source, if anyone:
    the one who dealt the damage, healed, granted the temporary Hit Points or
    gave the condition."""
    if action in _SOURCE_ACTIONS and isinstance(value, dict):
        return value.get("source_name") or None
    return None


def credit_source(stats: dict, action: str, value):
    """Add to `stats`, its source's, what the logged event (action, value)
    credits the source with, as the fight did when it happened."""
    if action == Action.DAMAGE:
        _add_stat(stats, "damage_dealt", value["dmg"])
        if value.get("damage_type"):
            _add_stat(stats, damage_dealt_key(value["damage_type"]), value["dmg"])
        if value.get("knockout"):
            _add_stat(stats, "knockouts", 1)
    elif action == Action.HEAL:
        _add_stat(stats, "healing_done", value["heal"])
    elif action == Action.ADD_TEMP_HP:
        _add_stat(stats, "temp_hp_granted", value["amount"])
    elif action == Action.ADD_CONDITION and is_counted_condition(value):
        _add_stat(stats, "conditions_given", 1)
        increment_named_stat(stats, "conditions_given_by_name", value["condition"])


def long_rest_archives(player_log_path: str | Path) -> list[Path]:
    """The files long rests archived this player log to, oldest first (the
    timestamp in the name sorts chronologically)."""
    path = Path(player_log_path)
    pattern = f"{path.stem}_{LONG_REST_ARCHIVE_SUFFIX}_*{path.suffix}"
    return sorted(path.parent.glob(pattern))


def long_rest_archive_sessions(player_log_path: str | Path) -> list[dict]:
    """The sessions each long rest archived out of this player log, oldest
    first. Every archive holds only the sessions since the rest before it
    (the log is emptied after archiving), so these plus the current log's
    sessions are the party's whole history, each session exactly once."""
    sessions: list[dict] = []
    for archive in long_rest_archives(player_log_path):
        data = read_json(archive)
        sessions.extend(data.get("sessions", []))
    return sessions


def player_log_history(player_log_path: str | Path) -> dict:
    """The player log's entries, each with its encounter log's events filled
    in (Combat/Logs/player_log.py), with the sessions older long rests archived in
    front: everything compute_player_log_stats needs for lifetime stats."""
    path = Path(player_log_path)
    sessions = PlayerLog.with_events(PlayerLog.load(path)["sessions"], path)
    return {"sessions": long_rest_archive_sessions(path) + sessions}


def compute_player_log_stats(player_log_data: dict) -> dict[str, dict]:
    """Aggregate lifetime stats per character name from every session in a
    player log dict (as loaded from a Combat/Campaigns/<Campaign>/PlayerLogs/*.json file). Mirrors
    the forward-apply logic in logging_mixin.py's _apply_replay_action, but
    accumulates into plain stat dicts instead of mutating character objects.
    What a source is credited with comes from credit_source, as there."""
    stats_by_name: dict[str, dict] = {}

    def stats_for(name: str) -> dict:
        return stats_by_name.setdefault(name, _default_stats())

    for session in player_log_data.get("sessions", []):
        round_keys = sorted(
            (
                k
                for k in session
                if k.startswith("round_") and k.split("_", 1)[1].isdigit()
            ),
            key=lambda k: int(k.split("_", 1)[1]),
        )
        for key in round_keys:
            for entry in session[key]:
                if not isinstance(entry, dict) or "action" not in entry:
                    continue
                action = entry["action"]
                value = entry["value"]
                character = entry.get("character")
                if character:
                    source_name = event_source_name(action, value)
                    if source_name:
                        credit_source(stats_for(source_name), action, value)
                if action == Action.DAMAGE and character:
                    s = stats_for(character)
                    s["damage_taken"] += value["dmg"]
                    if value.get("damage_type"):
                        s[damage_taken_key(value["damage_type"])] += value["dmg"]
                    if value.get("knockout"):
                        s["times_downed"] += 1
                elif action == Action.HEAL and character:
                    stats_for(character)["healing_received"] += value["heal"]
                elif (
                    action == Action.DEATH_SAVE_FAIL
                    and character
                    and death_save_fail_kills(value)
                ):
                    stats_for(character)["deaths"] += 1
                elif action == Action.ADD_TEMP_HP and character:
                    amount = value["amount"] if isinstance(value, dict) else value
                    stats_for(character)["temp_hp_received"] += amount
                elif (
                    action == Action.ADD_CONDITION
                    and character
                    and is_counted_condition(value)
                ):
                    cond = value["condition"] if isinstance(value, dict) else value
                    target_stats = stats_for(character)
                    target_stats["conditions_received"] += 1
                    increment_named_stat(
                        target_stats, "conditions_received_by_name", cond
                    )
                elif (
                    action in (Action.REMOVE_SPELL_SLOT, Action.REMOVE_PACT_SLOT)
                    and character
                ):
                    s = stats_for(character)
                    s["spell_slots_used"] += 1
                    level = value if isinstance(value, int) else None
                    if level is not None:
                        s[spell_slots_used_key(level)] += 1
                elif action == Action.CAST_SPELL and character:
                    spell_name = (
                        value["spell_name"] if isinstance(value, dict) else value
                    )
                    s = stats_for(character)
                    s["spells_cast"] += 1
                    increment_named_stat(s, "spells_cast_by_name", spell_name)
    return stats_by_name
