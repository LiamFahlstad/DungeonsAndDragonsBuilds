"""content/classes/cleric/cleric_features.py: the Cleric's class features.

Expected values come from the 2024 PHB class table and feature text,
never from the engine's own output."""

import pytest
from content.classes.cleric import cleric_features
from rules.abilities import Skill
from rules.classes import CharacterClass
from content.spells import spell_classes as Spells
from tests._grants import apply_features


class TestOtherFeatures:
    @pytest.mark.parametrize("wis,bonus", [(16, 3), (8, 1)])
    def test_thaumaturge_arcana_and_religion(self, make_character, wis, bonus):
        character = make_character(wisdom=wis)
        character = apply_features(
            character, [cleric_features.DivineOrderThaumaturge(Spells.Guidance)]
        )
        assert character.get_skill_modifier(Skill.ARCANA) == bonus
        assert character.get_skill_modifier(Skill.RELIGION) == bonus
        assert character.get_skill_modifier(Skill.HISTORY) == 0


class TestClassTableResourcesUseClassLevel:
    """2024 PHB class tables key these resources off that class's own level,
    so dipping into another class must not raise them."""

    @pytest.mark.parametrize(
        "cleric_level, other_levels, expected",
        [
            (2, 0, 2),
            (6, 0, 3),
            (18, 0, 4),
            (5, 13, 2),  # Cleric 5 / Fighter 13: character level 18, still 2 uses
            (17, 3, 3),  # Cleric 17 / Fighter 3: character level 20, not yet 4
        ],
    )
    def test_cleric_channel_divinity(
        self, make_character, cleric_level, other_levels, expected
    ):
        levels = {CharacterClass.CLERIC: cleric_level}
        if other_levels:
            levels[CharacterClass.FIGHTER] = other_levels
        character = make_character(levels=levels)
        assert cleric_features.ChannelDivinity().number_of_uses(character) == expected
