"""Features and level builders of the 2014 subclass in
content/classes/rogue/subclasses_2014/rogue_scout.py.
Like every subclass here, it starts at level 3 (house rule).

Expected values come from its 2014 text (PHB, Xanathar's, Tasha's;
SourceTexts/SubclassTexts2014/), never from the engine's own output."""

from rules.dice import DiceRollCondition
from engine.character.character import Character
from content.classes.rogue.subclasses_2014 import rogue_scout
from rules.classes import CharacterClass
from rules.abilities import Skill


class TestPromisedPassiveBonusNeverApplied:
    def test_superior_mobility_speed_increase(self, make_sources):
        sources = make_sources(levels={CharacterClass.ROGUE: 9})
        feature = rogue_scout.SuperiorMobility()
        sources.add_effect(feature)
        character = Character(sources)
        assert character.calculate_speed() == 40

    def test_survivalist_proficiency_and_expertise_are_applied(self, make_sources):
        # Control: the earlier Scout feature correctly wires both grants.

        sources = make_sources(
            intelligence=10, wisdom=10, levels={CharacterClass.ROGUE: 3}
        )  # PB +2
        feature = rogue_scout.Survivalist()
        sources.add_effect(feature)
        character = Character(sources)
        assert character.is_proficient_in_skill(Skill.NATURE)
        assert character.is_proficient_in_skill(Skill.SURVIVAL)
        # Expertise doubles proficiency bonus: 0 (WIS/INT mod) + 2*PB(2) = 4.
        assert character.get_skill_modifier(Skill.NATURE) == 4
        assert character.get_skill_modifier(Skill.SURVIVAL) == 4


class TestPromisedPassiveBenefits:
    """Always-on benefits in the feature text that used to be description-only."""

    def test_ambush_master_initiative_advantage(self, make_sources):
        # "You have advantage on initiative rolls."
        sources = make_sources()
        sources.add_effect(rogue_scout.AmbushMaster())
        character = Character(sources)
        assert character.initiative_roll_condition == DiceRollCondition.ADVANTAGE
