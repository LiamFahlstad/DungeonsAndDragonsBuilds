"""Features and level builders of the 2014 subclass in
content/classes/warlock/subclasses_2014/warlock_fathomless.py.
Like every subclass here, it starts at level 3 (house rule).

Expected values come from its 2014 text (PHB, Xanathar's, Tasha's;
SourceTexts/SubclassTexts2014/), never from the engine's own output."""

from engine.character.character import Character
from content.classes.warlock.subclasses_2014 import warlock_fathomless
from rules.damage import DamageType


class TestPromisedPassiveBenefits:
    """Always-on benefits in the feature text that used to be description-only."""

    def test_oceanic_soul_cold_resistance(self, make_sources):
        # "You gain resistance to cold damage."
        sources = make_sources()
        sources.add_effect(warlock_fathomless.OceanicSoul())
        character = Character(sources)
        assert character.is_resistant_to_damage(DamageType.COLD)
