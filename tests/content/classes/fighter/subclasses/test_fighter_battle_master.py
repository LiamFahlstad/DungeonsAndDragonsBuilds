"""Features and level builders of the subclass in
content/classes/fighter/subclasses/fighter_battle_master.py.

Expected values come from its 2024 text in SourceTexts/SubclassTexts2024/
(quoted beside each assertion), never from the engine's own output."""

import pytest
from engine.character.character import Character
from rules.classes import CharacterClass
from content.classes.fighter.subclasses import fighter_battle_master


class TestFighterBattleMasterSuperiorityDice:
    # SourceTexts/SubclassTexts2024/battle_master.txt, Combat Superiority:
    # "You have four Superiority Dice... You gain an additional Superiority
    # Die when you reach Fighter levels 7 (five dice total) and 15 (six dice
    # total)." Die size: d8 up to level 9, d10 at 10-17, d12 at 18+ (Improved/
    # Ultimate Combat Superiority).

    @pytest.mark.parametrize(
        "fighter_level,expected_dice",
        [
            pytest.param(3, 4),
            pytest.param(6, 4),
            pytest.param(7, 5),
            pytest.param(14, 5),
            pytest.param(15, 6),  # correct even under the bug: max_uses IS 6 here
            pytest.param(20, 6),  # correct even under the bug: max_uses IS 6 here
        ],
    )
    def test_number_of_superiority_dice_by_level(
        self, make_sources, fighter_level, expected_dice
    ):
        sources = make_sources(levels={CharacterClass.FIGHTER: fighter_level})
        feature = fighter_battle_master.SuperiorityDice()
        sources.add_effect(feature)
        character = Character(sources)
        assert feature.number_of_uses(character) == expected_dice

    def test_die_size_uses_fighter_class_level_not_character_level(
        self, make_character
    ):
        # Fighter 3 / Wizard 15 (character level 18, Fighter class level 3):
        # the die size must key off Fighter class level, not total character
        # level, or this multiclass would incorrectly show a d12.
        character = make_character(
            levels={CharacterClass.FIGHTER: 3, CharacterClass.WIZARD: 15}
        )
        description = fighter_battle_master.SuperiorityDice().get_description(character)
        assert "1d8" in description
        assert "1d12" not in description
