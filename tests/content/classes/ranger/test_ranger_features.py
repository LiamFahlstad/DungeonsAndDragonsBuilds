"""content/classes/ranger/ranger_features.py: the Ranger's class features.

Expected values come from the 2024 PHB class table and feature text,
never from the engine's own output."""

import pytest
from content.classes.ranger import ranger_features
from rules.classes import CharacterClass
from rules.creatures import Sense
from tests._grants import apply_features


class TestClassTableResourcesUseClassLevel:
    """2024 PHB class tables key these resources off that class's own level,
    so dipping into another class must not raise them."""

    @pytest.mark.parametrize(
        "ranger_level, other_levels, expected",
        # 2024 Ranger table, Favored Enemy: 2/3/4/5/6 at levels 1/5/9/13/17
        [(1, 0, 2), (5, 0, 3), (9, 0, 4), (13, 0, 5), (17, 0, 6), (4, 10, 2)],
    )
    def test_ranger_favored_enemy(
        self, make_character, ranger_level, other_levels, expected
    ):
        levels = {CharacterClass.RANGER: ranger_level}
        if other_levels:
            levels[CharacterClass.ROGUE] = other_levels
        character = make_character(levels=levels)
        assert ranger_features.FavoredEnemy().number_of_uses(character) == expected


class TestPromisedPassiveBenefits:
    def test_feral_senses_blindsight(self, make_character):
        # "...grants you Blindsight with a range of 30 feet."
        character = apply_features(make_character(), [ranger_features.FeralSenses()])
        assert character.get_sense_range(Sense.BLINDSIGHT) == 30
