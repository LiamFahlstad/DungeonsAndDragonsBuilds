"""content/classes/druid/druid_features.py: the Druid's class features.

Expected values come from the 2024 PHB class table and feature text,
never from the engine's own output."""

import pytest
from content.classes.druid import druid_features
from engine.features.feature import RegainedOn
from rules.abilities import Ability, Skill
from rules.classes import CharacterClass
from tests._grants import apply_features

# ---------------------------------------------------------------------------
# Druid (2024 PHB)
# ---------------------------------------------------------------------------

# Wild Shape "Uses" column, transcribed from the 2024 PHB Druid table.
PHB_2024_WILD_SHAPE_USES = {2: 2, 5: 2, 6: 3, 16: 3, 17: 4, 20: 4}


class TestWildShape:
    @pytest.mark.parametrize("level,expected", PHB_2024_WILD_SHAPE_USES.items())
    def test_uses_progression(self, make_character, level, expected):
        character = make_character(levels={CharacterClass.DRUID: level})
        feature = druid_features.WildShape(known_forms=[])
        assert feature.number_of_uses(character) == expected

    def test_regained_on_short_or_long_rest(self, make_character):
        character = make_character(levels={CharacterClass.DRUID: 2})
        feature = druid_features.WildShape(known_forms=[])
        assert feature.regained_on(character) == RegainedOn.SHORT_OR_LONG_REST


class TestDruidMulticlassResourceBug:
    """Contrast with TestFighterMulticlassResourceBug: Wild Shape correctly
    keys off get_class_level(DRUID), so multiclassing doesn't distort it."""

    def test_wild_shape_uses_druid_level_not_character_level(self, make_character):
        character = make_character(
            levels={CharacterClass.DRUID: 6, CharacterClass.FIGHTER: 10}
        )  # Druid level 6 (tier: 3 uses), character level 16
        feature = druid_features.WildShape(known_forms=[])
        assert feature.number_of_uses(character) == 3


class TestArchdruid:
    def test_regained_on_initiative_roll(self, make_character):
        character = make_character(levels={CharacterClass.DRUID: 20})
        assert (
            druid_features.Archdruid().regained_on(character)
            == RegainedOn.INITIATIVE_ROLL
        )


class TestPrimalOrderMagician:
    def test_magician_grants_wisdom_based_arcana_and_nature_bonus(self, make_character):
        character = make_character(
            wisdom=16, intelligence=10, levels={CharacterClass.DRUID: 1}
        )  # WIS mod +3, INT mod +0
        character = apply_features(
            character,
            [druid_features.PrimalOrder(druid_features.PrimalOrderType.MAGICIAN)],
        )
        int_mod = character.get_ability_modifier(Ability.INTELLIGENCE)
        assert character.get_skill_modifier(Skill.ARCANA) == int_mod + 3
        assert character.get_skill_modifier(Skill.NATURE) == int_mod + 3
