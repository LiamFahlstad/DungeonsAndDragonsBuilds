"""Features and level builders of the subclass in
content/classes/fighter/subclasses/fighter_psi_warrior.py.

Expected values come from its 2024 text in SourceTexts/SubclassTexts2024/
(quoted beside each assertion), never from the engine's own output."""

from engine.character.character import Character
from rules.damage import DamageType
from content.classes.fighter.subclasses import fighter_psi_warrior


class TestResistanceAndImmunityGrants:
    def test_psi_warrior_guarded_mind_grants_psychic_resistance(self, make_sources):
        # SourceTexts/SubclassTexts2024/psi_warrior.txt, Fighter level 10:
        # "You have Resistance to Psychic damage."
        sources = make_sources()
        sources.add_effect(fighter_psi_warrior.GuardedMind())
        character = Character(sources)
        assert character.is_resistant_to_damage(DamageType.PSYCHIC)
