"""Features and level builders of the subclass in
content/classes/warlock/subclasses/warlock_archfey.py.

Expected values come from its 2024 text in SourceTexts/SubclassTexts2024/
(quoted beside each assertion), never from the engine's own output."""

from engine.character.character import Character
from rules.conditions import Condition
from content.classes.warlock.subclasses import warlock_archfey


class TestResistanceAndImmunityGrants:
    def test_archfey_patron_beguiling_defenses_grants_charmed_immunity(
        self, make_sources
    ):
        # SourceTexts/SubclassTexts2024/archfey_patron.txt, Warlock level 10:
        # "You are immune to the Charmed condition."
        sources = make_sources()
        sources.add_effect(warlock_archfey.BeguilingDefenses())
        character = Character(sources)
        assert character.is_immune_to_condition(Condition.CHARMED)
        assert not character.is_immune_to_condition(Condition.FRIGHTENED)
