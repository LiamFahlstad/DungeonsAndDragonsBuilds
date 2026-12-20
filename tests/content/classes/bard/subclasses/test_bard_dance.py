"""Features and level builders of the subclass in
content/classes/bard/subclasses/bard_dance.py.

Expected values come from its 2024 text in SourceTexts/SubclassTexts2024/
(quoted beside each assertion), never from the engine's own output."""

from rules.armor import ArmorType
from content.classes.bard.subclasses import bard_dance
from content.items import armor
from tests._grants import apply_features


class TestPromisedPassiveBenefits:
    def test_dazzling_footwork_unarmored_defense_not_with_shield(self, make_character):
        # "While you aren't wearing armor or wielding a Shield... Your base
        # Armor Class equals 10 plus your Dexterity and Charisma modifiers."
        unarmored = apply_features(
            make_character(dexterity=14, charisma=16),
            [bard_dance.DazzlingFootwork()],
        )
        assert unarmored.calculate_armor_class() == 10 + 2 + 3
        with_shield = apply_features(
            make_character(
                dexterity=14, charisma=16, armor_training=[ArmorType.SHIELD]
            ),
            [bard_dance.DazzlingFootwork()],
            [armor.ShieldArmor()],
        )
        assert with_shield.calculate_armor_class() == 10 + 2 + 2
