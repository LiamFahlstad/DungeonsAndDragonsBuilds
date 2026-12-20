"""
Class features with mechanical effects (character_content/features/class_features),
checked against the 2024 PHB feature text.

character = apply_features() mirrors Character evaluation: every effect (feature or
armor) applies, in no particular order, then requirements are validated.
"""

import pytest

from character_content.features.class_features.barbarian import barbarian_features
from character_content.features.class_features.bard import bard_features
from character_content.features.class_features.cleric import cleric_features
from character_content.features.class_features.monk import monk_features
from character_content.features.class_features.paladin import paladin_features
from character_content.features.class_features.ranger import ranger_features
from engine.features.improvements import SkillProficiency
from character_content.items import armor as armor_types
from rules.abilities import Ability, Skill
from rules.armor import ArmorType
from rules.classes import CharacterClass
from rules.dice import DiceRollCondition
from run_character_creator import BuildSelector
from engine.character.character import Character
from character_content.spells import spell_classes as Spells


def apply_features(character, features, armors=()):
    """`character` with `features` (and `armors`) granted, validated."""
    sources = character.sources
    # Armor first on purpose: effects may apply in any order.
    for effect in [*armors, *features]:
        sources.add_effect(effect)
    return Character(sources).validate()


class TestUnarmoredDefense:
    def test_barbarian_dex_plus_con(self, make_character):
        character = make_character(dexterity=14, constitution=16)
        character = apply_features(character, [barbarian_features.UnarmoredDefense()])
        assert character.calculate_armor_class() == 10 + 2 + 3

    def test_barbarian_keeps_it_with_shield(self, make_character):
        character = make_character(
            dexterity=14, constitution=16, armor_training=[ArmorType.SHIELD]
        )
        character = apply_features(
            character,
            [barbarian_features.UnarmoredDefense()],
            [armor_types.ShieldArmor()],
        )
        assert character.calculate_armor_class() == 10 + 2 + 3 + 2

    def test_armor_replaces_it(self, make_character):
        character = make_character(dexterity=14, constitution=16, strength=15)
        character = apply_features(
            character,
            [barbarian_features.UnarmoredDefense()],
            [armor_types.PlateArmor()],
        )
        assert character.calculate_armor_class() == 18

    def test_monk_dex_plus_wis(self, make_character):
        character = make_character(dexterity=16, wisdom=14)
        character = apply_features(character, [monk_features.UnarmoredDefense()])
        assert character.calculate_armor_class() == 10 + 3 + 2


# 2024 Monk table: Unarmored Movement bonus by Monk level.
PHB_UNARMORED_MOVEMENT = {1: 0, 2: 10, 5: 10, 6: 15, 9: 15, 10: 20, 14: 25, 18: 30}


class TestUnarmoredMovement:
    @pytest.mark.parametrize("level,bonus", PHB_UNARMORED_MOVEMENT.items())
    def test_bonus_by_level(self, make_character, level, bonus):
        character = make_character(levels={CharacterClass.MONK: level})
        character = apply_features(character, [monk_features.UnarmoredMovement()])
        assert character.calculate_speed() == 30 + bonus

    def test_lost_in_armor(self, make_character):
        character = make_character(levels={CharacterClass.MONK: 10})
        character = apply_features(
            character, [monk_features.UnarmoredMovement()], [armor_types.LeatherArmor()]
        )
        assert character.calculate_speed() == 30

    def test_lost_with_shield(self, make_character):
        character = make_character(levels={CharacterClass.MONK: 10})
        character = apply_features(
            character, [monk_features.UnarmoredMovement()], [armor_types.ShieldArmor()]
        )
        assert character.calculate_speed() == 30

    def test_armored_monk_build_regression(self):
        # Kagen (Rogue 1 / Monk 19) wears Leather Armor: no Unarmored Movement.
        data = BuildSelector.get_build("Y2024_Rogue_ShadowMonk_KagenVoidstep").build()
        assert data.validate().calculate_speed() == 30


class TestHeavyArmorSpeedFeatures:
    @pytest.mark.parametrize(
        "feature_class",
        [barbarian_features.FastMovementBonus, ranger_features.Roving],
        ids=["FastMovement", "Roving"],
    )
    @pytest.mark.parametrize(
        "armor,expected",
        [(None, 40), (armor_types.BreastplateArmor, 40), (armor_types.PlateArmor, 30)],
        ids=["unarmored", "medium", "heavy"],
    )
    def test_plus_ten_unless_heavy(
        self, make_character, feature_class, armor, expected
    ):
        character = make_character(strength=15)
        armors = [armor()] if armor else []
        character = apply_features(character, [feature_class()], armors)
        assert character.calculate_speed() == expected


class TestPrimalKnowledge:
    def test_grants_chosen_proficiency(self, make_character):
        character = make_character()
        character = apply_features(
            character,
            [barbarian_features.PrimalKnowledgeSkillProficiency(Skill.NATURE)],
        )
        assert character.is_proficient_in_skill(Skill.NATURE)

    @pytest.mark.parametrize(
        "skill,ability",
        [
            (Skill.PERCEPTION, Ability.WISDOM),
            (Skill.NATURE, Ability.INTELLIGENCE),
            (Skill.ANIMAL_HANDLING, Ability.WISDOM),
            (Skill.INTIMIDATION, Ability.CHARISMA),
        ],
    )
    def test_skills_keep_normal_ability_outside_rage(
        self, make_character, skill, ability
    ):
        # Strength substitution is only while raging - not on the sheet.
        character = make_character()
        character = apply_features(
            character,
            [barbarian_features.PrimalKnowledgeSkillProficiency(Skill.PERCEPTION)],
        )
        assert character.get_skill_ability(skill) == ability

    def test_skill_outside_pool_rejected(self):
        with pytest.raises(ValueError):
            barbarian_features.PrimalKnowledgeSkillProficiency(Skill.ARCANA)


class TestOtherFeatures:
    def test_jack_of_all_trades_half_pb_rounded_down(self, make_sources):
        sources = make_sources(levels={CharacterClass.BARD: 5})  # PB 3
        sources.add_effect(SkillProficiency([Skill.PERFORMANCE]))
        character = Character(sources)
        character = apply_features(character, [bard_features.JackOfAllTrades()])
        assert character.get_skill_modifier(Skill.ARCANA) == 1
        assert character.get_skill_modifier(Skill.PERFORMANCE) == 3

    @pytest.mark.parametrize("cha,bonus", [(16, 3), (10, 1), (8, 1)])
    def test_aura_of_protection_min_one(self, make_character, cha, bonus):
        character = make_character(charisma=cha)
        character = apply_features(character, [paladin_features.AuraOfProtection()])
        for ability in Ability:
            base = character.get_ability_modifier(ability)
            assert character.get_saving_throw_modifier(ability) == base + bonus

    @pytest.mark.parametrize("wis,bonus", [(16, 3), (8, 1)])
    def test_thaumaturge_arcana_and_religion(self, make_character, wis, bonus):
        character = make_character(wisdom=wis)
        character = apply_features(
            character, [cleric_features.DivineOrderThaumaturge(Spells.Guidance)]
        )
        assert character.get_skill_modifier(Skill.ARCANA) == bonus
        assert character.get_skill_modifier(Skill.RELIGION) == bonus
        assert character.get_skill_modifier(Skill.HISTORY) == 0

    def test_danger_sense_dex_save_advantage(self, make_character):
        character = make_character()
        character = apply_features(character, [barbarian_features.DangerSense()])
        assert character.has_advantage_in_saving_throw(Ability.DEXTERITY)
        assert not character.has_advantage_in_saving_throw(Ability.WISDOM)

    def test_feral_instinct_initiative_advantage(self, make_character):
        character = make_character()
        character = apply_features(character, [barbarian_features.FeralInstinct()])
        assert character.initiative_roll_condition == DiceRollCondition.ADVANTAGE

    def test_disciplined_survivor_all_saves(self, make_character):
        character = make_character()
        character = apply_features(
            character, [monk_features.DisciplinedSurvivorSavingThrows()]
        )
        assert all(character.is_proficient_in_saving_throw(a) for a in Ability)
