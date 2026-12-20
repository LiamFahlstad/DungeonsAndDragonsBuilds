"""Features and level builders of the 2014 subclass in
content/classes/fighter/subclasses_2014/fighter_samurai.py.
Like every subclass here, it starts at level 3 (house rule).

Expected values come from its 2014 text (PHB, Xanathar's, Tasha's;
SourceTexts/SubclassTexts2014/), never from the engine's own output."""

from content.classes.fighter.subclasses_2014 import fighter_samurai
from rules.classes import CharacterClass


class TestLimitedUseResourcesNotWired:
    """A feature with a fixed number of uses per rest should set
    uses=FeatureUses(...) in __init__ (as e.g. RunicShield right next to
    GiantsMight does) so number_of_uses()/regained_on() reflect it generically,
    not just describe it in prose."""

    def test_fighting_spirit_three_uses(self, make_character):
        character = make_character(levels={CharacterClass.FIGHTER: 3})
        feature = fighter_samurai.FightingSpirit()
        assert feature.number_of_uses(character) == 3
