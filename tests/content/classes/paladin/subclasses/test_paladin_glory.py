"""Features and level builders of the subclass in
content/classes/paladin/subclasses/paladin_glory.py.

Expected values come from its 2024 text in SourceTexts/SubclassTexts2024/
(quoted beside each assertion), never from the engine's own output."""

from content.classes.paladin.subclasses import paladin_glory
from tests._grants import apply_features


class TestPromisedPassiveBenefits:
    def test_aura_of_alacrity_speed(self, make_character):
        # glory.txt: "Your Speed increases by 10 feet."
        character = apply_features(make_character(), [paladin_glory.AuraOfAlacrity()])
        assert character.calculate_speed() == 40
