"""Combatants as the combat UI holds them.

The combat UI keeps every combatant - monster or player - as a dict of what it
shows and what changes during a fight (HP, conditions, ...).
combatant_from_stat_block() builds a monster's from its stat block, which is
also how a prepared encounter log stores its starting combatants
(combat/fight/encounter_log.py) and a player's summon starts as
(combat/fight/summoning.py). combatant_from_character() builds a player's from their
Character. The Character itself rides along under "_stat_block", so anything
the dict doesn't hold is asked of it. Nothing here imports Qt, so it can be tested and
snapshotted (tests/combat/fight/test_combatant_snapshots.py).

Combat state (current HP, conditions, spent slots) lives in the dict, never
on the Character, which doesn't change.

Every key the dicts may hold is declared, typed and explained in
combat/fight/combatant.py (Combatant); a new key is declared there first
(tests/combat/fight/test_combatant_keys.py checks).
"""

from rules.abilities import Ability
from combat.lasting_effects.ability_scores import ability_modifier_of
from combat.fight.combatant import INITIATIVE_EXTRA_KEY, KnownSpell
from engine.character.character import Character
from engine.spells.spell import Spell
from engine.items.weapon import AbstractWeapon
from engine.creatures.combatants import (
    BasicCombatantData,
    DamageTypeEntry,
    ExtendedCombatantData,
)

# A player's AC without the Shield they wield (None: they wield none), for
# the Custom Effect dialog's Shield box (attack_rolls.armor_without_shield).
AC_WITHOUT_SHIELD_KEY = "ac_without_shield"


def combatant_name(combatant: BasicCombatantData) -> str:
    """The name a stat-block combatant has in a fight: "<name> (<type>)"
    when it has a name of its own ("Greypaw (Wolf)"), else its type."""
    if combatant.name and combatant.name != combatant.combatant_type:
        return f"{combatant.name} ({combatant.combatant_type})"
    return combatant.combatant_type


def create_name(combatant: BasicCombatantData) -> str:
    """The name a stat-block combatant is built again by: its create_name,
    else its type."""
    if combatant.create_name is not None:
        return combatant.create_name
    return combatant.combatant_type


def stat_block_statistics(block: ExtendedCombatantData) -> dict:
    """The dict entries a stat block gives as written, both to a monster's
    combatant and to a Druid in its Wild Shape form (combat/fight/wild_shape.py):
    the AC's note, speeds, senses and their ranges, vulnerabilities,
    condition immunities, traits, actions, bonus actions, reactions and CR.
    What a form works out with the Druid's own (AC, size, ability scores,
    saves, skills, resistances and immunities) each builder writes itself."""
    return {
        "ac_note": block.ac_note,
        "speed_ground_ft": block.speed_ground_ft,
        "speed_fly_ft": block.speed_fly_ft,
        "speed_climb_ft": block.speed_climb_ft,
        "speed_special_rules": block.speed_special_rules,
        "speed_swim_ft": block.speed_swim_ft,
        "speed_burrow_ft": block.speed_burrow_ft,
        "hover": block.hover,
        "senses": block.senses,
        "darkvision_ft": block.darkvision_ft,
        "blindsight_ft": block.blindsight_ft,
        "blind_beyond": block.blind_beyond,
        "truesight_ft": block.truesight_ft,
        "tremorsense_ft": block.tremorsense_ft,
        "damage_vulnerabilities": block.damage_vulnerabilities,
        "condition_immunities": block.condition_immunities,
        "traits": block.traits,
        "actions": block.actions,
        "bonus_actions": block.bonus_actions,
        "reactions": block.reactions,
        "cr": block.cr,
    }


def combatant_from_stat_block(combatant: BasicCombatantData) -> dict:
    """The combat UI's dict for a monster, NPC or other stat-block combatant,
    named by combatant_name. The battle statistics ("stats") are the UI's
    own and aren't included."""
    char = {
        "name": combatant_name(combatant),
        "create_name": create_name(combatant),
        "combatant_type": combatant.combatant_type,
        "hp": combatant.hp,
        "max_hp": combatant.max_hp,
        "ac": combatant.ac,
        "temp_hp": combatant.temp_hp,
        "conditions": [cond.value for cond in combatant.conditions],
        "visibility_states": [vis.value for vis in (combatant.visibility_states or [])],
        "death_saves_fail": 0,
        "death_saves_success": 0,
        "spell_slots": combatant.spell_slots,
        "Ability Scores": combatant.ability_scores,
        "Saving Throws": combatant.saving_throws,
    }
    if combatant.initiative_group:
        # Shares one initiative roll and one turn with the rest of its group.
        char["initiative_group"] = combatant.initiative_group
    if combatant.hidden_from_players:
        # Off the players' screen until the GM reveals it (player_view.py).
        char["hidden_from_players"] = True
    if combatant.summon_of:
        # A player's summon, which acts after them (combat/fight/summoning.py).
        char["summon_of"] = combatant.summon_of
    if isinstance(combatant, ExtendedCombatantData):
        char.update(stat_block_statistics(combatant))
        char.update(
            {
                "monster_type": combatant.monster_type,
                "monster_type_note": combatant.monster_type_note,
                "alignment": combatant.alignment,
                "size": combatant.size,
                "hp_formula": combatant.hp_formula,
                "skills": combatant.skills,
                "damage_resistances": combatant.damage_resistances,
                "damage_immunities": combatant.damage_immunities,
                "passive_perception": combatant.passive_perception,
                "spell_save_dc": combatant.spell_save_dc,
                "spell_attack_bonus": combatant.spell_attack_bonus,
                "languages": combatant.languages,
                "description": combatant.description,
                "legendary_actions": combatant.legendary_actions,
                "legendary_resistances": combatant.legendary_resistances,
                "lair_actions": combatant.lair_actions,
                "mythic_actions": combatant.mythic_actions,
                "death_saves": combatant.death_saves,
            }
        )
        if combatant.initiative_bonus is not None:
            # The stat block's Initiative, which can be more than its Dexterity.
            char[INITIATIVE_EXTRA_KEY] = combatant.initiative_bonus - (
                ability_modifier_of(char, "DEX")
            )
    return char


def combatant_from_character(character: Character) -> dict:
    """The combat UI's dict for a player character. The battle statistics
    ("stats") are the UI's own and aren't included."""
    character = character.validate()
    hp = character.calculate_hit_points()

    spells_with_level: list[KnownSpell] = []
    spell_objects: dict[str, Spell] = {}
    for grant in character.spells:
        spell_obj = grant.spell(grant.ability, grant.ruling)
        spells_with_level.append(KnownSpell(grant.name, spell_obj.level, grant.ability))
        spell_objects[grant.name] = spell_obj

    return {
        "name": character.character_name,
        "create_name": character.character_name,
        "hp": hp,
        "max_hp": hp,
        "ac": character.calculate_armor_class(),
        AC_WITHOUT_SHIELD_KEY: _armor_class_without_shield(character),
        "temp_hp": 0,
        "conditions": [],
        "visibility_states": [],
        "death_saves_fail": 0,
        "death_saves_success": 0,
        "spell_slots": character.spell_slots,
        "pact_slots": character.pact_magic_slots,
        "Ability Scores": {
            ability.short_name: character.get_ability_score(ability)
            for ability in Ability
        },
        "Saving Throws": {
            ability.short_name: character.get_saving_throw_modifier(ability)
            for ability in Ability
        },
        "damage_resistances": _damage_entries(character.damage_resistances()),
        "damage_immunities": _damage_entries(character.damage_immunities()),
        INITIATIVE_EXTRA_KEY: character.calculate_initiative()
        - character.get_ability_modifier(Ability.DEXTERITY),
        "_is_player": True,
        "_stat_block": character,
        "_weapons_objects": list(character.weapons),
        "_weapon_masteries": list(character.weapon_masteries),
        "class_levels": {
            cls.value: lvl for cls, lvl in character.level_per_class.items()
        },
        "subclass": character.character_subclass or "",
        "proficiency_bonus": character.get_proficiency_bonus(),
        "speed": character.calculate_speed(),
        "size": character.size,
        "spells_with_level": spells_with_level,
        "_spell_objects": spell_objects,
        "features": [feature.name for feature in character.features],
        "_feature_objects": list(character.features),
        # The items it carries that say what using them does in a fight
        # (a Potion of Healing), each a picker row.
        "_item_objects": [
            item
            for item, _ in character.items
            if item.combat_effects(character) is not None
        ],
        "invocations": list(character.invocations),
    }


def max_pact_slots(char: dict) -> dict[int, int]:
    """How many Pact Magic slots of each level a player has when rested, from
    their Character (none for a monster)."""
    character = char.get("_stat_block")
    return character.pact_magic_slots if isinstance(character, Character) else {}


def max_spell_slots(char: dict) -> dict[int, int]:
    """How many spell slots of each level a player has when rested, from
    their Character (none for a monster, whose stat block isn't kept)."""
    character = char.get("_stat_block")
    return character.spell_slots if isinstance(character, Character) else {}


def _damage_entries(damage_types) -> list[DamageTypeEntry]:
    """A character's resistances or immunities as a monster's stat block
    has them, so the combat UI treats them alike."""
    return [DamageTypeEntry([damage_type]) for damage_type in damage_types]


def _armor_class_without_shield(character: Character) -> int | None:
    """The AC without the Shield the character wields (worked out by the
    rules, not as "minus 2": a +1 Shield, or Unarmored Defense that the
    Shield turns off, change it by more); None when they wield none."""
    if any(armor.is_shield and armor.is_wearing for armor in character.armors):
        return character.calculate_armor_class(ignore_shield=True)
    return None


def weapon_summary(weapon: AbstractWeapon, character: Character) -> str:
    """One line for the weapon list: name, attack roll and damage, with
    every bonus the sheet's weapon card counts (Dueling, a +1 weapon, ...)."""
    to_hit = weapon.calculate_total_attack_roll_bonus_int(character)
    damage = weapon.calculate_damage_bonus_int(character)
    return f"{weapon.name}  1d20{to_hit:+}  dmg {weapon.get_damage_roll(character).value} {damage:+}"
