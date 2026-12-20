"""Class features of several classes checked together, where one test covers
them all (content/classes/<class>/<class>_features.py). A feature of one
class is tested in tests/content/classes/<class>/.

Expected values come from the 2024 PHB feature text."""

import pytest
from content.classes.barbarian import barbarian_features
from content.classes.ranger import ranger_features
from content.items import armor as armor_types
from tests._grants import apply_features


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
