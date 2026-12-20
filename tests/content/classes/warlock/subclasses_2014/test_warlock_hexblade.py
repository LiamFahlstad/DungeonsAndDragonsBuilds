"""Features and level builders of the 2014 subclass in
content/classes/warlock/subclasses_2014/warlock_hexblade.py.
Like every subclass here, it starts at level 3 (house rule).

Expected values come from its 2014 text (PHB, Xanathar's, Tasha's;
SourceTexts/SubclassTexts2014/), never from the engine's own output."""

from content.classes.warlock.subclasses_2014.warlock_hexblade import (
    WarlockHexbladeLevel3,
)
from rules.weapons import WeaponProficiency
from rules.armor import ArmorType
from rules.classes import CharacterClass
from tests._grants import features_at, granted


class TestPromisedProficienciesGranted:
    def test_hexblade_hex_warrior(self, make_character):
        # "You gain proficiency with Medium Armor, Shields, and Martial weapons."
        character = granted(
            features_at(WarlockHexbladeLevel3, CharacterClass.WARLOCK, 3),
            make_character,
        )
        assert ArmorType.MEDIUM in character.armor_training()
        assert ArmorType.SHIELD in character.armor_training()
        assert WeaponProficiency.MARTIAL in character.weapon_proficiencies()
