"""Features and level builders of the subclass in
content/classes/monk/subclasses/monk_shadow.py.

Expected values come from its 2024 text in SourceTexts/SubclassTexts2024/
(quoted beside each assertion), never from the engine's own output."""

from engine.character.character import Character
from rules.creatures import Sense
from engine.features.improvements import GrantSense
from content.classes.monk.subclasses import monk_shadow
from tests._grants import apply_features


class TestPromisedPassiveBenefits:
    def test_shadow_arts_extends_existing_darkvision(self, make_sources):
        sources = make_sources()
        sources.add_effect(GrantSense(Sense.DARKVISION, 60))
        character = Character(sources)
        character = apply_features(character, [monk_shadow.ShadowArts()])
        assert character.get_sense_range(Sense.DARKVISION) == 120
