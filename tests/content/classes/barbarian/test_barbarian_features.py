"""content/classes/barbarian/barbarian_features.py: the Barbarian's class features.

Expected values come from the 2024 PHB class table and feature text,
never from the engine's own output."""

import pytest
from content.classes.barbarian.barbarian_features import PrimalChampion
from rules.abilities import Ability, Skill
from engine.character.character import Character
from content.classes.barbarian import barbarian_features
from content.items import armor as armor_types
from rules.armor import ArmorType
from rules.dice import DiceRollCondition
from tests._grants import apply_features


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
    def test_danger_sense_dex_save_advantage(self, make_character):
        character = make_character()
        character = apply_features(character, [barbarian_features.DangerSense()])
        assert character.has_advantage_in_saving_throw(Ability.DEXTERITY)
        assert not character.has_advantage_in_saving_throw(Ability.WISDOM)

    def test_feral_instinct_initiative_advantage(self, make_character):
        character = make_character()
        character = apply_features(character, [barbarian_features.FeralInstinct()])
        assert character.initiative_roll_condition == DiceRollCondition.ADVANTAGE


STR, DEX, CON, WIS, CHA = (
    Ability.STRENGTH,
    Ability.DEXTERITY,
    Ability.CONSTITUTION,
    Ability.WISDOM,
    Ability.CHARISMA,
)


class TestCapstones:
    def test_primal_champion_plus_four(self, make_sources):
        sources = make_sources(strength=20, constitution=18)
        sources.add_effect(PrimalChampion())
        character = Character(sources)
        assert character.get_ability_score(STR) == 24
        assert character.get_ability_score(CON) == 22

    def test_primal_champion_max_25(self, make_sources):
        sources = make_sources(strength=23)
        sources.add_effect(PrimalChampion())
        character = Character(sources)
        assert character.get_ability_score(STR) == 25
