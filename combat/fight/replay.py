"""One logged event replayed onto the combatant it's on, Qt-free: what the
party's history (combat/fight/log.py's replay_player_log) and a reopened
fight's non-player combatants (combat/fight/rebuild.py) are brought to their
state with. It imports nothing that reads or writes a log, so the modules
that do can all use it."""

from combat.logged_actions import Action
from combat.lasting_effects.always_on import feature_named
from combat.fight.wild_shape import assume_form, leave_form

from .picker.feature_rows import row_uses_most
from .health import ALIVE, death_state, resync_bloodied
from .stats import (
    _default_stats,
    damage_taken_key,
    increment_named_stat,
    is_counted_condition,
    spell_slots_used_key,
)

# The combatant key of the slots each slot action changes.
SLOT_POOLS = {
    Action.ADD_SPELL_SLOT: "spell_slots",
    Action.REMOVE_SPELL_SLOT: "spell_slots",
    Action.ADD_PACT_SLOT: "pact_slots",
    Action.REMOVE_PACT_SLOT: "pact_slots",
}


def slots_by_level(slots: dict | None) -> dict[int, int]:
    """Spell slots with their levels as numbers, which JSON makes strings."""
    return {int(level): count for level, count in (slots or {}).items()}


def apply_replay_action(char: dict, action: str, value):
    """Forward-apply one recorded action to the character it's on. What it
    credits its source with is stats.credit_source's."""
    if action == Action.DAMAGE:
        char["hp"] += value["hp_delta"]
        char["temp_hp"] += value["temp_delta"]
        char.setdefault("stats", _default_stats())
        char["stats"]["damage_taken"] = (
            char["stats"].get("damage_taken", 0) + value["dmg"]
        )
        if value.get("damage_type"):
            taken_type_key = damage_taken_key(value["damage_type"])
            char["stats"][taken_type_key] = (
                char["stats"].get(taken_type_key, 0) + value["dmg"]
            )
        if value.get("knockout"):
            char["stats"]["times_downed"] = char["stats"].get("times_downed", 0) + 1
        resync_bloodied(char)
    elif action == Action.HEAL:
        was_downed = death_state(char) != ALIVE
        char["hp"] += value["heal"]
        char.setdefault("stats", _default_stats())
        char["stats"]["healing_received"] = (
            char["stats"].get("healing_received", 0) + value["heal"]
        )
        if was_downed and char["hp"] > 0:
            char["death_saves_fail"] = 0
            char["death_saves_success"] = 0
        resync_bloodied(char)
    elif action == Action.ADD_CONDITION:
        # Older logs stored the condition name as a plain string.
        cond = value["condition"] if isinstance(value, dict) else value
        if cond not in char["conditions"]:
            char["conditions"].append(cond)
        char.setdefault("stats", _default_stats())
        if is_counted_condition(value):
            char["stats"]["conditions_received"] = (
                char["stats"].get("conditions_received", 0) + 1
            )
            increment_named_stat(char["stats"], "conditions_received_by_name", cond)
    elif action == Action.REMOVE_CONDITION:
        cond = value["condition"] if isinstance(value, dict) else value
        if cond in char["conditions"]:
            char["conditions"].remove(cond)
    elif action in (Action.ADD_SPELL_SLOT, Action.ADD_PACT_SLOT):
        slots = char.setdefault(SLOT_POOLS[action], {})
        slots[value] = slots.get(value, 0) + 1
    elif action in (Action.REMOVE_SPELL_SLOT, Action.REMOVE_PACT_SLOT):
        slots = char.setdefault(SLOT_POOLS[action], {})
        slots[value] = max(slots.get(value, 0) - 1, 0)
        char.setdefault("stats", _default_stats())
        char["stats"]["spell_slots_used"] = char["stats"].get("spell_slots_used", 0) + 1
        level_key = spell_slots_used_key(value)
        char["stats"][level_key] = char["stats"].get(level_key, 0) + 1
    elif action == Action.CAST_SPELL:
        if value is None:
            return  # older logs marked a spell ended by another cast like this
        spell_name = value["spell_name"] if isinstance(value, dict) else value
        char.setdefault("stats", _default_stats())
        char["stats"]["spells_cast"] = char["stats"].get("spells_cast", 0) + 1
        increment_named_stat(char["stats"], "spells_cast_by_name", spell_name)
    elif action == Action.DEATH_SAVE_FAIL:
        if isinstance(value, dict):
            # Damage taken at 0 Hit Points (damage.py's take_damage_at_zero_hp).
            if value.get("ends_stable"):
                char["death_saves_fail"] = char["death_saves_success"] = 0
            fails = char.get("death_saves_fail", 0) + value.get("failures", 1)
            char["death_saves_fail"] = 3 if value.get("massive") else min(fails, 3)
        else:
            char["death_saves_fail"] = min(char.get("death_saves_fail", 0) + 1, 3)
        if char["death_saves_fail"] >= 3:
            char.setdefault("stats", _default_stats())
            char["stats"]["deaths"] = char["stats"].get("deaths", 0) + 1
    elif action == Action.DEATH_SAVE_SUCCESS:
        char["death_saves_success"] = min(char.get("death_saves_success", 0) + 1, 3)
    elif action == Action.ADD_TEMP_HP:
        if isinstance(value, dict):
            amount = value["amount"]
            # Temporary Hit Points don't stack: keep the higher amount.
            char["temp_hp"] = max(char.get("temp_hp", 0), amount)
            char.setdefault("stats", _default_stats())
            char["stats"]["temp_hp_received"] = (
                char["stats"].get("temp_hp_received", 0) + amount
            )
        else:
            char["temp_hp"] = max(char.get("temp_hp", 0), value)
    elif action == Action.LOSE_HIT_POINTS:
        char["hp"] = max(char["hp"] + value["hp_delta"], 0)
        # A summon dropping with its owner loses its Temporary ones too.
        char["temp_hp"] = max(char.get("temp_hp", 0) + value.get("temp_delta", 0), 0)
        resync_bloodied(char)
    elif action == Action.REVIVE:
        char["hp"] = value["hp"]
        char["death_saves_fail"] = 0
        char["death_saves_success"] = 0
        resync_bloodied(char)
    elif action == Action.ENABLE_FEATURE:
        feature_name = value["feature_name"] if isinstance(value, dict) else value
        char.setdefault("stats", _default_stats())
        char["stats"]["features_enabled"] = char["stats"].get("features_enabled", 0) + 1
        increment_named_stat(char["stats"], "features_enabled_by_name", feature_name)
        feature = feature_named(char, feature_name)
        counted = (
            feature.uses is not None
            if feature is not None
            else row_uses_most(char, feature_name) is not None
        )
        if counted:
            # A use that spends several (Elemental Burst's 2 Focus Points).
            count = value.get("count", 1) if isinstance(value, dict) else 1
            used = char.setdefault("feature_uses_used", {})
            used[feature_name] = used.get(feature_name, 0) + count
    elif action == Action.REGAIN_FEATURE_CHARGE:
        used = char.setdefault("feature_uses_used", {})
        used[value] = max(used.get(value, 0) - 1, 0)
    elif action == Action.WILD_SHAPE:
        try:
            assume_form(char, value["form"])
        except KeyError:
            pass  # a form their character sheet no longer has
    elif action == Action.LEAVE_WILD_SHAPE:
        leave_form(char)
    elif action in (Action.SUMMON, Action.DISMISS):
        # Nothing on the owner: what paid for it is logged on its own,
        # and the next encounter's carry-over reads which summons are out
        # (combat/fight/summons.py's carry_summons_over).
        pass
