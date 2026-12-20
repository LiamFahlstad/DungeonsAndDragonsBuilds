"""Features and level builders of the 2014 subclass in
content/classes/sorcerer/subclasses_2014/sorcerer_storm_sorcery.py.
Like every subclass here, it starts at level 3 (house rule).

Expected values come from its 2014 text (PHB, Xanathar's, Tasha's;
SourceTexts/SubclassTexts2014/), never from the engine's own output."""

from engine.character.character import Character
from content.classes.sorcerer.subclasses_2014 import sorcerer_storm_sorcery
from rules.classes import CharacterClass
from rules.damage import DamageType


class TestOtherCorrectlyWiredEffects:
    def test_heart_of_the_storm_grants_lightning_and_thunder_resistance(
        self, make_sources
    ):
        # Storm Sorcery (Sorcerer 6) text: "You gain resistance to lightning
        # and thunder damage."
        sources = make_sources(levels={CharacterClass.SORCERER: 6})
        feature = sorcerer_storm_sorcery.HeartOfTheStorm()
        sources.add_effect(feature)
        character = Character(sources)
        assert character.is_resistant_to_damage(DamageType.LIGHTNING)
        assert character.is_resistant_to_damage(DamageType.THUNDER)
        assert not character.is_resistant_to_damage(DamageType.FIRE)
