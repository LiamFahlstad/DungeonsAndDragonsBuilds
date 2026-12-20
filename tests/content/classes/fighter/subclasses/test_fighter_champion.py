"""Features and level builders of the subclass in
content/classes/fighter/subclasses/fighter_champion.py.

Expected values come from its 2024 text in SourceTexts/SubclassTexts2024/
(quoted beside each assertion), never from the engine's own output."""

from rules.dice import DiceRollCondition
from engine.character.character import Character
from rules.abilities import Skill
from content.classes.fighter.subclasses import fighter_champion


class TestInitiativeAndSkillRollConditionGrants:
    def test_champion_remarkable_athlete_initiative_and_athletics_advantage(
        self, make_sources
    ):
        # SourceTexts/SubclassTexts2024/champion.txt, Fighter level 3:
        # "you have Advantage on Initiative rolls and Strength (Athletics)
        # checks."
        sources = make_sources()
        sources.add_effect(fighter_champion.RemarkableAthlete())
        character = Character(sources)
        assert character.initiative_roll_condition == DiceRollCondition.ADVANTAGE
        assert character.get_skill_roll_condition(Skill.ATHLETICS) == (
            DiceRollCondition.ADVANTAGE
        )
        assert character.get_skill_roll_condition(Skill.ACROBATICS) == (
            DiceRollCondition.NEUTRAL
        )
