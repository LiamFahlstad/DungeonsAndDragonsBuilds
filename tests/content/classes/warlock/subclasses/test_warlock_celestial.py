"""Features and level builders of the subclass in
content/classes/warlock/subclasses/warlock_celestial.py.

Expected values come from its 2024 text in SourceTexts/SubclassTexts2024/
(quoted beside each assertion), never from the engine's own output."""

from engine.character.character import Character
from rules.damage import DamageType
from content.classes.warlock.subclasses import warlock_celestial


class TestResistanceAndImmunityGrants:
    def test_celestial_patron_radiant_soul_grants_radiant_resistance(
        self, make_sources
    ):
        # SourceTexts/SubclassTexts2024/celestial_patron.txt, Warlock level 6:
        # "You have Resistance to Radiant damage."
        sources = make_sources()
        sources.add_effect(warlock_celestial.RadiantSoul())
        character = Character(sources)
        assert character.is_resistant_to_damage(DamageType.RADIANT)
