"""Features and level builders of the subclass in
content/classes/ranger/subclasses/ranger_winter_walker.py.

Expected values come from its 2024 text in SourceTexts/SubclassTexts2024/
(quoted beside each assertion), never from the engine's own output."""

from engine.character.character import Character
from rules.damage import DamageType
from content.classes.ranger.subclasses import ranger_winter_walker


class TestResistanceAndImmunityGrants:
    def test_winter_walker_frigid_explorer_grants_cold_resistance(self, make_sources):
        # SourceTexts/SubclassTexts2024/winter_walker.txt, Ranger level 3:
        # "Frost Resistance. You have Resistance to Cold damage."
        sources = make_sources()
        sources.add_effect(ranger_winter_walker.FrigidExplorer())
        character = Character(sources)
        assert character.is_resistant_to_damage(DamageType.COLD)
