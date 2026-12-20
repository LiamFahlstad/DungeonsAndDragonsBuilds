"""Features and level builders of the 2014 subclass in
content/classes/paladin/subclasses_2014/paladin_redemption.py.
Like every subclass here, it starts at level 3 (house rule).

Expected values come from its 2014 text (PHB, Xanathar's, Tasha's;
SourceTexts/SubclassTexts2014/), never from the engine's own output."""

from content.classes.paladin.subclasses_2014 import paladin_redemption
from rules.classes import CharacterClass


class TestClassLevelVsCharacterLevelScaling:
    def test_protective_spirit_scales_with_paladin_level_not_total_level(
        self, make_character
    ):
        character = make_character(
            levels={CharacterClass.PALADIN: 15, CharacterClass.ROGUE: 5}
        )
        feature = paladin_redemption.ProtectiveSpirit()
        assert "Right now: 1d6 + 7 hit points." in feature.get_description(character)
