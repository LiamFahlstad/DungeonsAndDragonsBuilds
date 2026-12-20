"""content/classes/monk/monk_features.py: the Monk's class features.

Expected values come from the 2024 PHB class table and feature text,
never from the engine's own output."""

import pytest
from content.classes.monk.monk_features import BodyAndMind
from rules.abilities import Ability
from engine.character.character import Character
from content.classes.monk import monk_features
from content.items import armor as armor_types
from rules.classes import CharacterClass
from run_character_creator import BuildSelector
from tests._grants import apply_features

# 2024 Monk table: Unarmored Movement bonus by Monk level.
PHB_UNARMORED_MOVEMENT = {1: 0, 2: 10, 5: 10, 6: 15, 9: 15, 10: 20, 14: 25, 18: 30}


class TestUnarmoredDefense:
    def test_monk_dex_plus_wis(self, make_character):
        character = make_character(dexterity=16, wisdom=14)
        character = apply_features(character, [monk_features.UnarmoredDefense()])
        assert character.calculate_armor_class() == 10 + 3 + 2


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


class TestOtherFeatures:
    def test_disciplined_survivor_all_saves(self, make_character):
        character = make_character()
        character = apply_features(
            character, [monk_features.DisciplinedSurvivorSavingThrows()]
        )
        assert all(character.is_proficient_in_saving_throw(a) for a in Ability)


STR, DEX, CON, WIS, CHA = (
    Ability.STRENGTH,
    Ability.DEXTERITY,
    Ability.CONSTITUTION,
    Ability.WISDOM,
    Ability.CHARISMA,
)


class TestCapstones:
    def test_body_and_mind_max_25(self, make_sources):
        sources = make_sources(dexterity=22, wisdom=20)
        sources.add_effect(BodyAndMind())
        character = Character(sources)
        assert character.get_ability_score(DEX) == 25
        assert character.get_ability_score(WIS) == 24
