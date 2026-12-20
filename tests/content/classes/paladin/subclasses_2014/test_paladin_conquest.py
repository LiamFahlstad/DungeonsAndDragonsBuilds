"""Features and level builders of the 2014 subclass in
content/classes/paladin/subclasses_2014/paladin_conquest.py.
Like every subclass here, it starts at level 3 (house rule).

Expected values come from its 2014 text (PHB, Xanathar's, Tasha's;
SourceTexts/SubclassTexts2014/), never from the engine's own output."""

from content.classes.paladin.subclasses_2014 import paladin_conquest
from rules.classes import CharacterClass


class TestClassLevelVsCharacterLevelScaling:
    def test_aura_of_conquest_scales_with_paladin_level_not_total_level(
        self, make_character
    ):
        character = make_character(
            levels={CharacterClass.PALADIN: 7, CharacterClass.ROGUE: 13}
        )
        feature = paladin_conquest.AuraOfConquest()
        assert "Right now: 3 psychic damage" in feature.get_description(character)
