"""Features and level builders of the 2014 subclass in
content/classes/cleric/subclasses_2014/cleric_tempest.py.
Like every subclass here, it starts at level 3 (house rule).

Expected values come from its 2014 text (PHB, Xanathar's, Tasha's;
SourceTexts/SubclassTexts2014/), never from the engine's own output."""

from content.classes.cleric.subclasses_2014.cleric_tempest import ClericTempestLevel3
from rules.weapons import WeaponProficiency
from rules.armor import ArmorType
from rules.classes import CharacterClass
from tests._grants import features_at, granted


class TestClericDomainBonusProficiencies:
    """Every 2014 Cleric domain below grants a proficiency as its very first
    feature ("You gain proficiency with heavy armor[...]"). The feature itself
    grants it (Feature.apply), so it reaches the stat block's proficiencies."""

    def test_tempest_domain_heavy_armor_and_martial_weapons(self, make_character):
        character = granted(
            features_at(ClericTempestLevel3, CharacterClass.CLERIC, 3), make_character
        )
        assert ArmorType.HEAVY in character.armor_training()
        assert WeaponProficiency.MARTIAL in character.weapon_proficiencies()
