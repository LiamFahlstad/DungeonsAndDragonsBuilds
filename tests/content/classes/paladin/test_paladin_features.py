"""content/classes/paladin/paladin_features.py: the Paladin's class features.

Expected values come from the 2024 PHB class table and feature text,
never from the engine's own output."""

import pytest
from content.classes.paladin import paladin_features
from rules.abilities import Ability
from rules.classes import CharacterClass
from tests._grants import apply_features


class TestOtherFeatures:
    @pytest.mark.parametrize("cha,bonus", [(16, 3), (10, 1), (8, 1)])
    def test_aura_of_protection_min_one(self, make_character, cha, bonus):
        character = make_character(charisma=cha)
        character = apply_features(character, [paladin_features.AuraOfProtection()])
        for ability in Ability:
            base = character.get_ability_modifier(ability)
            assert character.get_saving_throw_modifier(ability) == base + bonus


class TestClassTableResourcesUseClassLevel:
    """2024 PHB class tables key these resources off that class's own level,
    so dipping into another class must not raise them."""

    @pytest.mark.parametrize(
        "paladin_level, other_levels, expected",
        [(3, 0, 2), (11, 0, 3), (10, 5, 2)],  # Paladin 10 / Sorcerer 5: 2 uses
    )
    def test_paladin_channel_divinity(
        self, make_character, paladin_level, other_levels, expected
    ):
        levels = {CharacterClass.PALADIN: paladin_level}
        if other_levels:
            levels[CharacterClass.SORCERER] = other_levels
        character = make_character(levels=levels)
        assert paladin_features.ChannelDivinity().number_of_uses(character) == expected
