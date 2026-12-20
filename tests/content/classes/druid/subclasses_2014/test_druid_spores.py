"""Features and level builders of the 2014 subclass in
content/classes/druid/subclasses_2014/druid_spores.py.
Like every subclass here, it starts at level 3 (house rule).

Expected values come from its 2014 text (PHB, Xanathar's, Tasha's;
SourceTexts/SubclassTexts2014/), never from the engine's own output."""

from engine.character.character import Character
from content.classes.druid.subclasses_2014 import druid_spores
from rules.classes import CharacterClass


class TestLimitedUseResourcesNotWired:
    """A feature with a fixed number of uses per rest should set
    uses=FeatureUses(...) in __init__ (as e.g. RunicShield right next to
    GiantsMight does) so number_of_uses()/regained_on() reflect it generically,
    not just describe it in prose."""

    def test_fungal_infestation_minimum_one_use(self, make_character):
        character = make_character(wisdom=10, levels={CharacterClass.DRUID: 6})
        feature = druid_spores.FungalInfestation()
        assert feature.number_of_uses(character) == 1


class TestOtherCorrectlyWiredEffects:
    def test_fungal_body_grants_condition_immunities(self, make_sources):
        # Circle of Spores (Druid 14) text: "you can't be blinded, deafened,
        # frightened, or poisoned".
        from rules.conditions import Condition

        sources = make_sources(levels={CharacterClass.DRUID: 14})
        feature = druid_spores.FungalBody()
        sources.add_effect(feature)
        character = Character(sources)
        assert character.is_immune_to_condition(Condition.BLINDED)
        assert character.is_immune_to_condition(Condition.DEAFENED)
        assert character.is_immune_to_condition(Condition.FRIGHTENED)
        assert character.is_immune_to_condition(Condition.POISONED)
        assert not character.is_immune_to_condition(Condition.CHARMED)
