"""content/classes/fighter/fighter_features.py: the Fighter's class features.

Expected values come from the 2024 PHB class table and feature text,
never from the engine's own output."""

import pytest
from content.classes.fighter import fighter_features
from engine.features.feature import RegainedOn
from rules.classes import CharacterClass

# ---------------------------------------------------------------------------
# Fighter (2024 PHB Fighter Features table)
# ---------------------------------------------------------------------------

# "Uses" column keyed by Fighter level, transcribed from the 2024 PHB.
PHB_2024_SECOND_WIND_USES = {1: 2, 2: 2, 3: 2, 4: 3, 9: 3, 10: 4, 15: 4, 20: 4}

PHB_2024_ACTION_SURGE_USES = {2: 1, 10: 1, 16: 1, 17: 2, 20: 2}

PHB_2024_INDOMITABLE_USES = {9: 1, 12: 1, 13: 2, 16: 2, 17: 3, 20: 3}


class TestFighterResourceUses:
    @pytest.mark.parametrize("level,expected", PHB_2024_SECOND_WIND_USES.items())
    def test_second_wind_uses_single_classed(self, make_character, level, expected):
        character = make_character(levels={CharacterClass.FIGHTER: level})
        assert fighter_features.SecondWind().number_of_uses(character) == expected

    @pytest.mark.parametrize("level,expected", PHB_2024_ACTION_SURGE_USES.items())
    def test_action_surge_uses_single_classed(self, make_character, level, expected):
        character = make_character(levels={CharacterClass.FIGHTER: level})
        assert fighter_features.ActionSurge().number_of_uses(character) == expected

    @pytest.mark.parametrize("level,expected", PHB_2024_INDOMITABLE_USES.items())
    def test_indomitable_uses_single_classed(self, make_character, level, expected):
        character = make_character(levels={CharacterClass.FIGHTER: level})
        assert fighter_features.Indomitable().number_of_uses(character) == expected

    def test_second_wind_regained_on_short_or_long_rest(self, make_character):
        character = make_character(levels={CharacterClass.FIGHTER: 1})
        assert (
            fighter_features.SecondWind().regained_on(character)
            == RegainedOn.SHORT_OR_LONG_REST
        )

    def test_action_surge_regained_on_short_or_long_rest(self, make_character):
        character = make_character(levels={CharacterClass.FIGHTER: 2})
        assert (
            fighter_features.ActionSurge().regained_on(character)
            == RegainedOn.SHORT_OR_LONG_REST
        )

    def test_indomitable_regained_on_long_rest_only(self, make_character):
        character = make_character(levels={CharacterClass.FIGHTER: 9})
        assert (
            fighter_features.Indomitable().regained_on(character)
            == RegainedOn.LONG_REST
        )


class TestFighterMulticlassResourceBug:
    """These Fighter features scale by *Fighter* class level, not total
    character level (they come from the Fighter class table specifically -
    the same way Sorcerer's Font of Magic keys off get_class_level(SORCERER)
    and Druid's Wild Shape keys off get_class_level(DRUID), not
    character_level). A Fighter who multiclasses gets the wrong use count."""

    def test_second_wind_uses_fighter_level_not_character_level(self, make_character):
        character = make_character(
            levels={CharacterClass.FIGHTER: 9, CharacterClass.WIZARD: 6}
        )
        assert fighter_features.SecondWind().number_of_uses(character) == 3

    def test_action_surge_uses_fighter_level_not_character_level(self, make_character):
        character = make_character(
            levels={CharacterClass.FIGHTER: 16, CharacterClass.CLERIC: 5}
        )
        assert fighter_features.ActionSurge().number_of_uses(character) == 1

    def test_indomitable_uses_fighter_level_not_character_level(self, make_character):
        character = make_character(
            levels={CharacterClass.FIGHTER: 9, CharacterClass.ROGUE: 8}
        )
        assert fighter_features.Indomitable().number_of_uses(character) == 1
