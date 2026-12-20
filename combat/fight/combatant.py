"""Combatant: every key a combatant dict may hold in a fight, with its type
and what it means (Notes/combat-ui-refactor-plan.md, step 2).

The combat UI keeps each combatant (monster, player, summon, ally) as a plain
dict: combat/fight/new_combatant.py builds it, the fight adds to it, and the
encounter log saves it. One dict holds several shapes at once (a player's has
"_stat_block" and class levels, a monster's its actions and speeds), so most
keys are optional; the required ones are those both builders always set.

How the keys work:

- A key starting with "_" is fixed for the fight (the Character, feature
  objects, ...). Undo doesn't copy it and the encounter log doesn't save it
  (combat/combat_ui_qt/undo.py). Every other key is undone.
- A stat block's values (enums, abilities, damage entries) are as it
  builds them, in a reopened fight too: that is built again from the code,
  not read from the log. What the log keeps of a fight is plain JSON.
- The schema is in sections, each a TypedDict of its own, and Combatant is
  all of them. What an encounter log saves of a non-player combatant
  (Notes/lean-encounter-logs-plan.md) follows from them: how to build it
  again (FROM_KEY), and its FightState keys (FIGHT_STATE_KEYS). Everything
  else is its definition's (the stat block, rebuilt from the code) or is
  replayed from the log's events (REPLAYED_KEYS).

This TypedDict is the schema; tests check the code against it
(tests/combat/fight/test_combatant_keys.py): the builders' keys, the keys a fight saves,
and every literal key the combat code reads or writes on a combatant must be
declared here. Signatures still say `dict`: a TypedDict isn't assignable to
or from a plain `dict`, so they switch to Combatant module by module as step
5 moves the fight's code into combat/fight/.
"""

from dataclasses import dataclass
from enum import StrEnum
from typing import Any, Required, TypedDict

from core.definitions import Ability, CreatureSize
from model.character import Character
from model.creatures.combatants import Alignment, DamageTypeEntry, MonsterType
from model.creatures.monster_abilities import MonsterAbility

# How a non-player combatant is built again when its fight is reopened: a
# dict with its DefinitionKind ("kind") and what that kind needs (see
# combat/fight/rebuild.py), and, under "start", what it started the fight
# with when that isn't its definition's (Hit Points carried over from an
# earlier fight, or set on the initiative screen).
FROM_KEY = "from"
# What a combatant adds to its initiative roll beyond its Dexterity modifier
# (Alert's Proficiency Bonus, a stat block's stated Initiative); absent: none.
INITIATIVE_EXTRA_KEY = "initiative_extra"
# FROM_KEY's part for what it started the fight with.
START_KEY = "start"


class DefinitionKind(StrEnum):
    """Where a non-player combatant's definition is: one for each way one
    joins a fight (FROM_KEY's "kind")."""

    # The encounter's own monsters and allies (its EncounterSpec), by name.
    ENCOUNTER = "encounter"
    # The party's allies (PartySpec.allies), by name.
    PARTY_ALLY = "party ally"
    # A player's summon: their sheet's feature and SummonSpec, with the
    # choice and slot level it was summoned with.
    SUMMON = "summon"
    # One the GM added by hand: its name, Hit Points and AC are all it is.
    AD_HOC = "ad hoc"


Built = TypedDict(
    "Built",
    {
        # ---- Set by both builders (combat/fight/new_combatant.py) ----
        # What the fight calls it: "Goblin 2", "Hanna's Drake Companion".
        "name": Required[str],
        # The name it was made under, before numbering.
        "create_name": Required[str],
        "hp": Required[int],
        # The stored maximum; badges change it (hit_point_maximum).
        "max_hp": Required[int],
        # Its AC before effects and cover (a player's while wielding their
        # Shield; AC_WITHOUT_SHIELD_KEY has it without).
        "ac": Required[int | None],
        "temp_hp": Required[int],
        # Rules conditions and statuses, by name.
        "conditions": Required[list[str]],
        "death_saves_fail": Required[int],
        "death_saves_success": Required[int],
        # Slots left by level.
        "spell_slots": Required[dict],
        # By ability short name ("STR").
        "Ability Scores": Required[dict],
        "Saving Throws": Required[dict],
        # INITIATIVE_EXTRA_KEY: what it adds to initiative beyond Dexterity.
        "initiative_extra": int,
    },
    total=False,
)

StatBlock = TypedDict(
    "StatBlock",
    {
        # ---- A monster's stat block (combatant_from_stat_block) ----
        "combatant_type": str,
        "initiative_group": str,
        "cr": str,
        "monster_type": MonsterType | None,
        "monster_type_note": str,
        "alignment": Alignment | None,
        "size": CreatureSize,
        "ac_note": str,
        "hp_formula": str,
        "speed_ground_ft": int | None,
        "speed_fly_ft": int | None,
        "speed_climb_ft": int | None,
        "speed_swim_ft": int | None,
        "speed_burrow_ft": int | None,
        "speed_special_rules": str,
        "hover": bool,
        "skills": dict,
        "damage_vulnerabilities": list[DamageTypeEntry],
        "damage_resistances": list[DamageTypeEntry],
        "damage_immunities": list[DamageTypeEntry],
        "condition_immunities": list,
        "senses": str,
        "darkvision_ft": int | None,
        "blindsight_ft": int | None,
        "blind_beyond": bool,
        "truesight_ft": int | None,
        "tremorsense_ft": int | None,
        "passive_perception": int,
        "spell_save_dc": int | None,
        "spell_attack_bonus": int | None,
        "languages": str,
        "description": str,
        # Stat-block abilities (a log never holds them: combat/fight/rebuild.py).
        "traits": list[MonsterAbility],
        "actions": list[MonsterAbility],
        "bonus_actions": list[MonsterAbility],
        "reactions": list[MonsterAbility],
        "legendary_actions": list[MonsterAbility],
        "lair_actions": list[MonsterAbility],
        "mythic_actions": list[MonsterAbility],
        "legendary_resistances": int,
        # Makes death saving throws like a player (an NPC ally).
        "death_saves": bool,
    },
    total=False,
)


@dataclass(frozen=True)
class KnownSpell:
    """A spell a player has: its name as their sheet gives it, its level (0:
    a cantrip) and the ability they cast it with."""

    name: str
    level: int
    ability: Ability


PlayerKeys = TypedDict(
    "PlayerKeys",
    {
        # ---- A player (combatant_from_character) ----
        # Their AC without the Shield they wield; None: they wield none.
        "ac_without_shield": int | None,
        "pact_slots": dict,
        "class_levels": dict,
        "subclass": str,
        "proficiency_bonus": int,
        "speed": int,
        "spells_with_level": list[KnownSpell],
        "features": list[str],
        "invocations": list,
        "_is_player": bool,
        "_stat_block": Character,
        "_weapons_objects": list,
        "_weapon_masteries": list,
        "_spell_objects": dict,
        "_feature_objects": list,
        "_item_objects": list,
    },
    total=False,
)

FightState = TypedDict(
    "FightState",
    {
        # ---- What the fight adds ----
        # How its visibility and the players' view of it stand (set by the
        # builders and the encounter config, changed by the GM).
        "visibility_states": Required[list[str]],
        "hidden_from_players": bool,
        # Battle statistics (combat/fight/stats.py).
        "stats": dict,
        # Lasting effects (combat/effects/active_effects.py, ActiveEffect).
        "active_effects": list,
        # Spells running from this caster (combat/arena/lasting.py).
        "active_spells": list,
        "active_features": list,
        "feature_uses_used": dict,
        # What it spent of its turn, by ActionCost.
        "action_uses": dict,
        "concentration_checks": list,
        # A monster's limited abilities used, and its recharges and repeat
        # saves rolled ahead (turn_panel_mixin, monster_actions).
        "spent_abilities": dict,
        "legendary_actions_left": int,
        "legendary_resistances_left": int,
        "_recharge_rolls": dict,
        "_repeat_rolls": dict,
        # What attack rolls and damage told of it (attack_rolls.py,
        # player_view.py): shown to the players, never more than they learnt.
        "ac_above": int,
        "ac_at_most": int,
        "max_hp_at_least": int,
        "max_hp_at_most": int,
        "known_resistances": list,
        "known_immunities": list,
        # A player who set their Shield down (attack_rolls.SHIELD_OFF).
        "shield_off": bool,
        # The damage type it last dealt, for the Damage field's default.
        "_last_damage_type": str,
        # Its initiative roll (fight.INITIATIVE_KEY).
        "_initiative": int,
        # ---- The battle map (combat/arena/) ----
        "position": list,
        "moved_ft": int,
        "dashes": int,
        # Who has it Grappled, by name.
        "grappled_by": str,
        # The speed it moves by, and how high it flies (speeds.py).
        "moving_by": str,
        "altitude_ft": int,
        # ---- Summons, allies and Wild Shape ----
        # Its owner, by name, and how it was made (combat/fight/summoning.py).
        "summon_of": str,
        "summon_source": str,
        "summon_spec": str,
        "summon_choice": str,
        "summon_slot": int,
        "summon_lifetime": str,
        "summon_turn": str,
        "summon_on_zero_hp": str,
        # Allies travelling with the party, or the encounter's own
        # (combat/encounters/party_allies.py).
        "party_ally": bool,
        "encounter_ally": bool,
        # The form a Druid has taken and what it replaced (combat/fight/wild_shape.py).
        "wild_shape": dict[str, Any],
        # How a non-player combatant is built again (FROM_KEY).
        "from": dict[str, Any],
    },
    total=False,
)


class Combatant(Built, StatBlock, PlayerKeys, FightState, total=False):
    """Every key a combatant dict may hold (the module docstring)."""


COMBATANT_KEYS: frozenset[str] = (
    Combatant.__required_keys__ | Combatant.__optional_keys__
)

# What a non-player combatant's state is replayed from the encounter log's
# events onto (combat/fight/replay.py's apply_replay_action), as a player's
# is from the party's history: never saved on it.
REPLAYED_KEYS: frozenset[str] = frozenset(
    {
        "hp",
        "temp_hp",
        "conditions",
        "death_saves_fail",
        "death_saves_success",
        "spell_slots",
        "stats",
    }
)

# What an encounter log saves of a non-player combatant beside its name and
# FROM_KEY: its FightState, but for what's replayed and the "_" keys, which
# a log never saves.
FIGHT_STATE_KEYS: frozenset[str] = frozenset(
    key
    for key in FightState.__required_keys__ | FightState.__optional_keys__
    if not key.startswith("_") and key not in REPLAYED_KEYS and key != FROM_KEY
)
