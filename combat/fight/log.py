"""The fight and its logs, Qt-free (Notes/combat-ui-refactor-plan.md, step
5.3, the log): what an encounter log saves of a fight, a log's combatants
taken back into one, a saved fight continued in its turn order, and the
party's state replayed from the player log's recorded actions (see
combat/logs/player_log.py). Reading and writing the files, the party's journal
entry and appending events stay the combat window's (LoggingMixin)."""

from character_content.spells.spell_factory import SpellFactory
from combat.arena.arena import ArenaSettings
from combat.arena.lasting import ACTIVE_SPELLS_KEY, AREA_KEY
from combat.definitions import Phase
from combat.fight.encounter_log import (
    ARENA_KEY,
    ORDER_KEY,
    PLAYER_FIGHT_KEYS,
    PLAYER_FIGHT_STATE_KEY,
    TURN_KEY,
)
from combat.effects.active_effects import upgrade_old_keys
from model.content.combat_area import CombatArea

from .fight import INITIATIVE_KEY, Fight
from .rebuild import Definitions, fight_state, rebuilt_combatants
from .replay import apply_replay_action, slots_by_level
from .stats import (
    DICT_STAT_KEYS,
    STAT_KEYS,
    _default_stats,
    credit_source,
    event_source_name,
)

# ---- An encounter log and the fight ----


def record_fight(fight: Fight, data: dict):
    """Put in `data` (an encounter log's contents) the fight as it is now:
    the round, and during combat the turn order and whose turn it is (by
    name: players aren't in "combatants", and the dicts are rebuilt when the
    fight is continued) and the map; the non-player combatants, each as how
    to build it again and its fight state (rebuild.fight_state); and what
    each player's fight state holds (PLAYER_FIGHT_KEYS), if anything."""
    data["round_number"] = fight.round_number
    if fight.phase == Phase.COMBAT and fight.initiative_order:
        data[ORDER_KEY] = [c["name"] for c in fight.initiative_order]
        data[TURN_KEY] = fight.initiative_order[fight.current_turn_idx]["name"]
        data[ARENA_KEY] = fight.arena_settings.to_dict()
    data["combatants"] = [
        fight_state(c) for c in fight.characters if not c.get("_is_player")
    ]
    player_state = {
        c["name"]: {key: c[key] for key in PLAYER_FIGHT_KEYS if c.get(key)}
        for c in fight.characters
        if c.get("_is_player")
    }
    player_state = {name: keys for name, keys in player_state.items() if keys}
    data.pop(PLAYER_FIGHT_STATE_KEY, None)
    if player_state:
        data[PLAYER_FIGHT_STATE_KEY] = player_state


def take_combatants_from(
    fight: Fight, data: dict, definitions: Definitions | None = None
):
    """Put the combatants of the log `data` in the fight next to the
    players already in it, and give the players what the log kept of them
    (PLAYER_FIGHT_STATE_KEY) in place of any they had. Each one is built
    again from `definitions` (by default, the players' sheets only) and
    brought to how the log left it (rebuild.rebuilt_combatants;
    MissingDefinition when the code no longer has it)."""
    players = [c for c in fight.characters if c.get("_is_player")]
    if definitions is None:
        definitions = Definitions.of(players)
    _join(fight, rebuilt_combatants(data, definitions), data)


def join_fight(fight: Fight, chars: list[dict]):
    """Put `chars` (non-player combatants just built: the party's allies
    between encounters) in the fight next to the players, as
    take_combatants_from puts a log's in, from a log that keeps nothing of
    the players."""
    _join(fight, chars, {})


def _join(fight: Fight, others: list[dict], data: dict):
    """Put `others` in the fight next to the players, and give the players
    what the log `data` kept of them."""
    # Logs only ever hold non-player combatants (see record_fight), so splice
    # them in alongside the players rather than replacing the characters.
    players = [c for c in fight.characters if c.get("_is_player")]
    fight.characters = players + others
    player_state = data.get(PLAYER_FIGHT_STATE_KEY, {})
    for char in fight.characters:
        # A continued fight knows its order, not the rolls behind it; a
        # player's roll may be from an earlier fight in this window.
        char.pop(INITIATIVE_KEY, None)
        char["spell_slots"] = slots_by_level(char.get("spell_slots"))
        if char.get("_is_player"):
            char["pact_slots"] = slots_by_level(char.get("pact_slots"))
            for key in PLAYER_FIGHT_KEYS:
                char.pop(key, None)
            # An older log's timers, notes and repeat saves, as effects.
            saved = upgrade_old_keys(dict(player_state.get(char["name"], {})))
            char.update(saved)
        upgrade_kept_areas(char)
        _fill_stats(char)


def upgrade_kept_areas(char: dict):
    """Give each area char's active spells keep on the map what a record
    saved before they were kept lacks (combat/arena/lasting.py's
    AreaRecord): a "key" from its caster's and its own name, an empty
    "pick" and "about", and the "rules" of the spell it was picked as (its
    pick, else its active spell's name), or None."""
    for entry in char.get(ACTIVE_SPELLS_KEY) or []:
        record = entry.get(AREA_KEY)
        if not record:
            continue
        if not record.get("key"):
            record["key"] = f"{char['name']}/{entry['name']}"
        record.setdefault("pick", "")
        record.setdefault("about", "")
        if "rules" not in record:
            rules = _spell_area(record["pick"], entry["name"])
            record["rules"] = rules.to_dict() if rules is not None else None


def _spell_area(*names: str) -> CombatArea | None:
    """The CombatArea of the first of `names` that is a spell (None when
    that spell has none, or none of them is one)."""
    for name in names:
        if not name:
            continue
        try:
            spell = SpellFactory.create(name)
        except ValueError:
            continue
        return spell.combat_area
    return None


def _fill_stats(char: dict):
    """Every statistic on char, at 0 where it has none."""
    stats = char.setdefault("stats", {})
    for key in STAT_KEYS:
        stats.setdefault(key, 0)
    for key in DICT_STAT_KEYS:
        stats.setdefault(key, {})


def saved_map(data: dict) -> ArenaSettings | None:
    """The map a fight the log `data` holds was saved with, if it was."""
    if ARENA_KEY in data:
        return ArenaSettings.from_dict(data.get(ARENA_KEY))
    return None


def saved_initiative_order(characters: list[dict], data: dict) -> list[dict]:
    """`characters` in the turn order the log `data` saved. Anyone it
    doesn't name (all of them in a log from before the order was saved)
    goes last, in their current order."""
    saved = data.get(ORDER_KEY) or []
    rank = {name: i for i, name in enumerate(saved)}
    return sorted(characters, key=lambda c: rank.get(c["name"], len(saved)))


def continue_fight(fight: Fight, data: dict):
    """Continue the fight the log `data` saved: in combat, in the turn order
    it was saved with (record_fight) and on the turn it stopped at."""
    fight.phase = Phase.COMBAT
    fight.characters[:] = saved_initiative_order(fight.characters, data)
    fight.initiative_order = list(fight.characters)
    turn = data.get(TURN_KEY)
    fight.current_turn_idx = next(
        (i for i, c in enumerate(fight.initiative_order) if c["name"] == turn), 0
    )


# ---- The party's state, replayed from the player log ----


def replay_player_log(characters: list[dict], sessions: list[dict]):
    """Reconstruct the players' (among `characters`) current state from the
    log history. Older sessions (pre-dating this action-log format) stored a
    full character snapshot per session instead — apply those as a coarse
    state overwrite for backward compatibility, then replay any structured
    actions on top."""
    players_by_name = {c["name"]: c for c in characters if c.get("_is_player")}
    if not players_by_name:
        return
    mutable_keys = (
        "hp",
        "temp_hp",
        "conditions",
        "visibility_states",
        "death_saves_fail",
        "death_saves_success",
        "stats",
        "spell_slots",
    )
    for session in sessions:
        for snapshot in session.get("combatants", []):
            char = players_by_name.get(snapshot.get("name"))
            if char is None:
                continue
            for key in mutable_keys:
                if key in snapshot:
                    char[key] = snapshot[key]
            char["spell_slots"] = slots_by_level(char.get("spell_slots"))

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
                action, value = entry["action"], entry["value"]
                # What a player earns as its source (the damage they
                # dealt), whoever it's on. A monster's own stats come
                # back with it from its encounter log's "combatants".
                source = players_by_name.get(event_source_name(action, value))
                if source is not None:
                    stats = source.setdefault("stats", _default_stats())
                    credit_source(stats, action, value)
                char = players_by_name.get(entry.get("character"))
                if char is not None:
                    apply_replay_action(char, action, value)
