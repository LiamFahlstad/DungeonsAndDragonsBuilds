"""Features and level builders of the 2014 subclass in
content/classes/cleric/subclasses_2014/cleric_twilight.py.
Like every subclass here, it starts at level 3 (house rule).

Expected values come from its 2014 text (PHB, Xanathar's, Tasha's;
SourceTexts/SubclassTexts2014/), never from the engine's own output."""

from engine.character.character import Character
from content.classes.cleric.subclasses_2014.cleric_twilight import ClericTwilightLevel3
from content.classes.cleric.subclasses_2014 import cleric_twilight
from rules.weapons import WeaponProficiency
from rules.armor import ArmorType
from rules.classes import CharacterClass
from rules.creatures import Sense
from tests._grants import features_at, granted


class TestClericDomainBonusProficiencies:
    """Every 2014 Cleric domain below grants a proficiency as its very first
    feature ("You gain proficiency with heavy armor[...]"). The feature itself
    grants it (Feature.apply), so it reaches the stat block's proficiencies."""

    def test_twilight_domain_heavy_armor_and_martial_weapons(self, make_character):
        character = granted(
            features_at(ClericTwilightLevel3, CharacterClass.CLERIC, 3), make_character
        )
        assert ArmorType.HEAVY in character.armor_training()
        assert WeaponProficiency.MARTIAL in character.weapon_proficiencies()


class TestPromisedPassiveBenefits:
    """Always-on benefits in the feature text that used to be description-only."""

    def test_eyes_of_night_darkvision(self, make_sources):
        # "You have darkvision out to a range of 300 feet."
        sources = make_sources()
        sources.add_effect(cleric_twilight.EyesOfNight())
        character = Character(sources)
        assert character.get_sense_range(Sense.DARKVISION) == 300
