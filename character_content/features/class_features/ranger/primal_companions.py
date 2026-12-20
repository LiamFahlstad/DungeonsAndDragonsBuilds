from enum import Enum
from typing import Optional

from core.definitions import Condition, CreatureSize, Die
from core.dice import Dice
from model.content.combat_effect import (
    CombatCondition,
    CombatDamage,
    CombatEffect,
    EffectRoll,
)
from model.content.combat_triggers import CombatTrigger, TriggerEvent
from model.creatures.combatants import Alignment, ExtendedCombatantData, MonsterType
from model.creatures.monster_abilities import MonsterAbility
from core.definitions import Ability, CharacterClass, DamageType
from presentation.creature_stat_blocks import format_creature_stat_block
from model.view import CharacterView

_PRIMAL_BOND_TRAIT = MonsterAbility(
    name="Primal Bond",
    description="Add your Proficiency Bonus to any ability check or saving throw the beast makes.",
)


class CompanionType(str, Enum):
    BEAST_OF_THE_LAND = "Beast of the Land"
    BEAST_OF_THE_SEA = "Beast of the Sea"
    BEAST_OF_THE_SKY = "Beast of the Sky"


# Damage types the player may choose from when summoning each companion stat block.
ALLOWED_STRIKE_DAMAGE_TYPES: dict[CompanionType, tuple[DamageType, ...]] = {
    CompanionType.BEAST_OF_THE_LAND: (
        DamageType.BLUDGEONING,
        DamageType.PIERCING,
        DamageType.SLASHING,
    ),
    CompanionType.BEAST_OF_THE_SEA: (
        DamageType.BLUDGEONING,
        DamageType.PIERCING,
    ),
    # Beast of the Sky's Strike is fixed to Slashing damage; no choice offered.
    CompanionType.BEAST_OF_THE_SKY: (DamageType.SLASHING,),
}


def _strike_action(
    damage_die: Dice,
    flat_bonus: int,
    spell_attack_modifier: int,
    damage_type: DamageType,
    extra: str = "",
    conditions: tuple[CombatCondition, ...] = (),
    notes: tuple[str, ...] = (),
    on_hit: tuple[CombatEffect, ...] = (),
) -> MonsterAbility:
    """The beast's Beast's Strike, with its combat effects: the attack, the
    `conditions` every hit gives, and rows applied as it hits (`on_hit`)."""
    strike = CombatEffect(
        roll=EffectRoll.ATTACK,
        attack_bonus=spell_attack_modifier,
        reach_ft=5,
        damage=(CombatDamage(damage_die + flat_bonus, damage_type),),
        conditions=conditions,
        notes=notes,
    )
    return MonsterAbility(
        name="Beast's Strike",
        description=(
            f"Melee Attack Roll: {spell_attack_modifier:+}, reach 5 ft. "
            f"Hit: {damage_die + flat_bonus} {damage_type.value} damage{extra}"
        ),
        combat_effects=(strike, *on_hit),
    )


class BeastOfTheLand(ExtendedCombatantData):
    def __init__(
        self,
        ranger_level: int,
        wisdom_modifier: int,
        proficiency_bonus: int,
        spell_attack_modifier: int,
        damage_type: DamageType,
    ):
        super().__init__(
            combatant_type="Beast of the Land",
            hp=5 + (5 * ranger_level),
            ac=13 + wisdom_modifier,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 14,
                Ability.DEXTERITY: 14,
                Ability.CONSTITUTION: 15,
                Ability.INTELLIGENCE: 8,
                Ability.WISDOM: 14,
                Ability.CHARISMA: 11,
            },
            saving_throws={},
            spell_slots={},
            cr="None",
            monster_type=MonsterType.BEAST,
            alignment=Alignment.NEUTRAL,
            size=CreatureSize.MEDIUM,
            ac_note="13 plus your Wisdom modifier",
            hp_formula=f"5 + five times your Ranger level ({ranger_level} d8 Hit Dice)",
            speed_ground_ft=40,
            speed_climb_ft=40,
            skills={},
            damage_vulnerabilities=[],
            damage_resistances=[],
            damage_immunities=[],
            condition_immunities=[],
            senses="Darkvision 60 ft., Passive Perception 12",
            darkvision_ft=60,
            passive_perception=12,
            languages="Understands the languages you know but can't speak",
            traits=[_PRIMAL_BOND_TRAIT],
            actions=[
                _strike_action(
                    Dice(1, Die.D8),
                    2 + wisdom_modifier,
                    spell_attack_modifier,
                    damage_type,
                    extra=(
                        " (your choice of Bludgeoning, Piercing, or Slashing when summoned). "
                        "If the beast moved at least 20 feet straight toward the target before "
                        "the hit, the target takes an extra 1d6 damage of the same type, and the "
                        "target has the Prone condition if it is a Large or smaller creature."
                    ),
                    on_hit=(
                        CombatEffect(
                            name="Beast's Strike: Charge",
                            damage=(CombatDamage("1d6", damage_type),),
                            conditions=(CombatCondition(Condition.PRONE),),
                            spends_use=False,
                            notes=("Prone only if Large or smaller.",),
                            trigger=CombatTrigger(
                                TriggerEvent.HIT,
                                optional=False,
                                after="Beast's Strike",
                                when=(
                                    "the beast moved at least 20 feet straight"
                                    " toward the target before the hit"
                                ),
                            ),
                        ),
                    ),
                )
            ],
            bonus_actions=[],
            reactions=[],
            legendary_actions=[],
            legendary_resistances=0,
            lair_actions=[],
            mythic_actions=[],
        )


class BeastOfTheSea(ExtendedCombatantData):
    def __init__(
        self,
        ranger_level: int,
        wisdom_modifier: int,
        proficiency_bonus: int,
        spell_attack_modifier: int,
        damage_type: DamageType,
        spell_save_dc: int,
    ):
        super().__init__(
            combatant_type="Beast of the Sea",
            hp=5 + (5 * ranger_level),
            ac=13 + wisdom_modifier,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 14,
                Ability.DEXTERITY: 14,
                Ability.CONSTITUTION: 15,
                Ability.INTELLIGENCE: 8,
                Ability.WISDOM: 14,
                Ability.CHARISMA: 11,
            },
            saving_throws={},
            spell_slots={},
            cr="None",
            monster_type=MonsterType.BEAST,
            alignment=Alignment.NEUTRAL,
            size=CreatureSize.MEDIUM,
            ac_note="13 plus your Wisdom modifier",
            hp_formula=f"5 + five times your Ranger level ({ranger_level} d8 Hit Dice)",
            speed_ground_ft=5,
            speed_special_rules="swim 60 ft.",
            speed_swim_ft=60,
            skills={},
            damage_vulnerabilities=[],
            damage_resistances=[],
            damage_immunities=[],
            condition_immunities=[],
            senses="Darkvision 90 ft., Passive Perception 12",
            darkvision_ft=90,
            passive_perception=12,
            languages="Understands the languages you know but can't speak",
            traits=[
                MonsterAbility(
                    name="Amphibious",
                    description="The beast can breathe air and water.",
                ),
                _PRIMAL_BOND_TRAIT,
            ],
            actions=[
                _strike_action(
                    Dice(1, Die.D6),
                    2 + wisdom_modifier,
                    spell_attack_modifier,
                    damage_type,
                    extra=(
                        " (your choice of Bludgeoning or Piercing when summoned), and the target "
                        f"has the Grappled condition (escape DC {spell_save_dc})."
                    ),
                    conditions=(CombatCondition(Condition.GRAPPLED),),
                    notes=(f"Escape DC {spell_save_dc}.",),
                )
            ],
            bonus_actions=[],
            reactions=[],
            legendary_actions=[],
            legendary_resistances=0,
            lair_actions=[],
            mythic_actions=[],
        )


class BeastOfTheSky(ExtendedCombatantData):
    def __init__(
        self,
        ranger_level: int,
        wisdom_modifier: int,
        proficiency_bonus: int,
        spell_attack_modifier: int,
    ):
        super().__init__(
            combatant_type="Beast of the Sky",
            hp=4 + (4 * ranger_level),
            ac=13 + wisdom_modifier,
            temp_hp=0,
            conditions=[],
            ability_scores={
                Ability.STRENGTH: 6,
                Ability.DEXTERITY: 16,
                Ability.CONSTITUTION: 13,
                Ability.INTELLIGENCE: 8,
                Ability.WISDOM: 14,
                Ability.CHARISMA: 11,
            },
            saving_throws={},
            spell_slots={},
            cr="None",
            monster_type=MonsterType.BEAST,
            alignment=Alignment.NEUTRAL,
            size=CreatureSize.SMALL,
            ac_note="13 plus your Wisdom modifier",
            hp_formula=f"4 + four times your Ranger level ({ranger_level} d6 Hit Dice)",
            speed_ground_ft=10,
            speed_fly_ft=60,
            skills={},
            damage_vulnerabilities=[],
            damage_resistances=[],
            damage_immunities=[],
            condition_immunities=[],
            senses="Darkvision 60 ft., Passive Perception 12",
            darkvision_ft=60,
            passive_perception=12,
            languages="Understands the languages you know but can't speak",
            traits=[
                MonsterAbility(
                    name="Flyby",
                    description="The beast doesn't provoke Opportunity Attacks when it flies out of an enemy's reach.",
                ),
                _PRIMAL_BOND_TRAIT,
            ],
            actions=[
                _strike_action(
                    Dice(1, Die.D4),
                    3 + wisdom_modifier,
                    spell_attack_modifier,
                    DamageType.SLASHING,
                )
            ],
            bonus_actions=[],
            reactions=[],
            legendary_actions=[],
            legendary_resistances=0,
            lair_actions=[],
            mythic_actions=[],
        )


def build_primal_companion(
    companion_type: CompanionType,
    character: CharacterView,
    damage_type: Optional[DamageType] = None,
) -> ExtendedCombatantData:
    ranger_level = character.get_class_level(CharacterClass.RANGER)
    wisdom_modifier = character.get_wisdom_modifier()
    proficiency_bonus = character.get_proficiency_bonus()
    spell_attack_modifier = character.calculate_attack_bonus_for_ability(Ability.WISDOM)

    allowed_damage_types = ALLOWED_STRIKE_DAMAGE_TYPES[companion_type]
    if damage_type is None:
        damage_type = allowed_damage_types[0]
    elif damage_type not in allowed_damage_types:
        allowed_names = ", ".join(d.value for d in allowed_damage_types)
        raise ValueError(
            f"{companion_type.value}'s Strike damage type must be one of: {allowed_names}."
        )

    if companion_type is CompanionType.BEAST_OF_THE_LAND:
        return BeastOfTheLand(
            ranger_level=ranger_level,
            wisdom_modifier=wisdom_modifier,
            proficiency_bonus=proficiency_bonus,
            spell_attack_modifier=spell_attack_modifier,
            damage_type=damage_type,
        )
    if companion_type is CompanionType.BEAST_OF_THE_SEA:
        return BeastOfTheSea(
            ranger_level=ranger_level,
            wisdom_modifier=wisdom_modifier,
            proficiency_bonus=proficiency_bonus,
            spell_attack_modifier=spell_attack_modifier,
            damage_type=damage_type,
            spell_save_dc=character.calculate_difficulty_class_for_ability(
                Ability.WISDOM
            ),
        )
    return BeastOfTheSky(
        ranger_level=ranger_level,
        wisdom_modifier=wisdom_modifier,
        proficiency_bonus=proficiency_bonus,
        spell_attack_modifier=spell_attack_modifier,
    )


def format_primal_companion(
    companion_type: CompanionType,
    character: CharacterView,
    damage_type: Optional[DamageType] = None,
) -> str:
    companion = build_primal_companion(companion_type, character, damage_type)
    return format_creature_stat_block(companion, retain_mental_abilities=False)


def format_all_primal_companions(
    character: CharacterView,
    selected_type: Optional[CompanionType] = None,
    selected_damage_type: Optional[DamageType] = None,
) -> str:
    """Render all three Beast stat blocks so the player can pick (or switch on a
    Long Rest, per the rules) without needing to regenerate the character sheet."""
    blocks = []
    for companion_type in CompanionType:
        is_selected = companion_type is selected_type
        damage_type = selected_damage_type if is_selected else None
        companion = build_primal_companion(companion_type, character, damage_type)
        if is_selected:
            companion.combatant_type += " (Currently Summoned)"
        blocks.append(
            format_creature_stat_block(companion, retain_mental_abilities=False)
        )
    return "".join(blocks)
