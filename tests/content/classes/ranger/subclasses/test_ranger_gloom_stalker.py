"""Features and level builders of the subclass in
content/classes/ranger/subclasses/ranger_gloom_stalker.py.

Expected values come from its 2024 text in SourceTexts/SubclassTexts2024/
(quoted beside each assertion), never from the engine's own output."""

from engine.character.character import Character
from rules.creatures import Sense
from content.classes.ranger.subclasses import ranger_gloom_stalker
from engine.features.improvements import GrantSense
from tests._grants import apply_features


class TestInitiativeAndSkillRollConditionGrants:
    def test_gloom_stalker_dread_ambusher_initiative_bonus_equals_wisdom_mod(
        self, make_sources
    ):
        # SourceTexts/SubclassTexts2024/gloom_stalker.txt, Ranger level 3:
        # "Initiative Bonus. When you roll Initiative, you can add your
        # Wisdom modifier to the roll." WIS 16 -> +3, DEX 10 -> +0.
        sources = make_sources(wisdom=16)
        sources.add_effect(ranger_gloom_stalker.DreadAmbusher())
        character = Character(sources)
        assert character.calculate_initiative() == 0 + 3


class TestPromisedPassiveBenefits:
    def test_umbral_sight_grants_darkvision(self, make_character):
        # gloom_stalker.txt: "You gain Darkvision with a range of 60 feet."
        character = apply_features(
            make_character(), [ranger_gloom_stalker.UmbralSight()]
        )
        assert character.get_sense_range(Sense.DARKVISION) == 60

    def test_umbral_sight_extends_existing_darkvision(self, make_sources):
        # "If you already have Darkvision when you gain this feature, its
        # range increases by 60 feet."
        sources = make_sources()
        sources.add_effect(GrantSense(Sense.DARKVISION, 60))
        character = Character(sources)
        character = apply_features(character, [ranger_gloom_stalker.UmbralSight()])
        assert character.get_sense_range(Sense.DARKVISION) == 120
