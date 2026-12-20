"""Features and level builders of the 2014 subclass in
content/classes/cleric/subclasses_2014/cleric_forge.py.
Like every subclass here, it starts at level 3 (house rule).

Expected values come from its 2014 text (PHB, Xanathar's, Tasha's;
SourceTexts/SubclassTexts2014/), never from the engine's own output."""

from engine.character.character import Character
from content.classes.cleric.subclasses_2014.cleric_forge import ClericForgeLevel3
from content.classes.cleric.subclasses_2014 import cleric_forge
from content.items import armor
from rules.armor import ArmorType
from rules.classes import CharacterClass
from rules.damage import DamageType
from tests._grants import features_at, granted


class TestClericDomainBonusProficiencies:
    """Every 2014 Cleric domain below grants a proficiency as its very first
    feature ("You gain proficiency with heavy armor[...]"). The feature itself
    grants it (Feature.apply), so it reaches the stat block's proficiencies."""

    def test_forge_domain_heavy_armor(self, make_character):
        character = granted(
            features_at(ClericForgeLevel3, CharacterClass.CLERIC, 3), make_character
        )
        assert ArmorType.HEAVY in character.armor_training()


class TestPromisedPassiveBonusNeverApplied:
    def test_soul_of_the_forge_ac_bonus_while_wearing_heavy_armor(self, make_sources):
        sources = make_sources(strength=15, levels={CharacterClass.CLERIC: 6})
        # Armor first: the bonus must not depend on which applies first.
        sources.add_effect(armor.PlateArmor())
        sources.add_effect(cleric_forge.SoulOfTheForge())
        character = Character(sources)
        assert character.calculate_armor_class() == 19  # Plate 18 + 1

    def test_soul_of_the_forge_fire_resistance_is_applied(self, make_sources):
        # Control: the other half of the same feature IS wired correctly.
        sources = make_sources(levels={CharacterClass.CLERIC: 6})
        feature = cleric_forge.SoulOfTheForge()
        sources.add_effect(feature)
        character = Character(sources)
        assert character.is_resistant_to_damage(DamageType.FIRE)
