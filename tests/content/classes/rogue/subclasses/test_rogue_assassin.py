"""Features and level builders of the subclass in
content/classes/rogue/subclasses/rogue_assassin.py.

Expected values come from its 2024 text in SourceTexts/SubclassTexts2024/
(quoted beside each assertion), never from the engine's own output."""

from rules.dice import DiceRollCondition
from content.classes.rogue.subclasses import rogue_assassin
from tests._grants import apply_features


class TestPromisedPassiveBenefits:
    def test_assassinate_initiative_advantage(self, make_character):
        # assassin.txt: "Initiative. You have Advantage on Initiative rolls."
        character = apply_features(make_character(), [rogue_assassin.Assassinate()])
        assert character.initiative_roll_condition == DiceRollCondition.ADVANTAGE
