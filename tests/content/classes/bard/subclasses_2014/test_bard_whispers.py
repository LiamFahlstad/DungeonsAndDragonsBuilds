"""Features and level builders of the 2014 subclass in
content/classes/bard/subclasses_2014/bard_whispers.py.
Like every subclass here, it starts at level 3 (house rule).

Expected values come from its 2014 text (PHB, Xanathar's, Tasha's;
SourceTexts/SubclassTexts2014/), never from the engine's own output."""

from rules.dice import Dice
from content.classes.bard.subclasses_2014 import bard_whispers
from rules.classes import CharacterClass


class TestClassLevelVsCharacterLevelScaling:
    def test_psychic_blades_scales_with_bard_level_not_total_level(
        self, make_character
    ):
        character = make_character(
            levels={CharacterClass.BARD: 5, CharacterClass.FIGHTER: 10}
        )
        feature = bard_whispers.PsychicBlades()
        assert feature.dice == [bard_whispers.PSYCHIC_BLADES_DICE]
        assert bard_whispers.PSYCHIC_BLADES_DICE.at(character) == Dice.parse("3d6")
