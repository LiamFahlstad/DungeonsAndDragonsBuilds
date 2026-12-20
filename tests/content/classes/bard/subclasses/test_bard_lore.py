"""Features and level builders of the subclass in
content/classes/bard/subclasses/bard_lore.py.

Expected values come from its 2024 text in SourceTexts/SubclassTexts2024/
(quoted beside each assertion), never from the engine's own output."""

from engine.character.character import Character
from rules.abilities import Skill
from content.classes.bard.subclasses import bard_lore


class TestSkillAndSavingThrowGrants:
    def test_college_of_lore_bonus_proficiencies_grants_three_chosen_skills(
        self, make_sources
    ):
        # SourceTexts/SubclassTexts2024/college_of_lore.txt, Bard level 3:
        # "You gain proficiency with three skills of your choice."
        sources = make_sources()
        sources.add_effect(
            bard_lore.BonusProficiencies(Skill.ARCANA, Skill.PERSUASION, Skill.SURVIVAL)
        )
        character = Character(sources)
        assert character.is_proficient_in_skill(Skill.ARCANA)
        assert character.is_proficient_in_skill(Skill.PERSUASION)
        assert character.is_proficient_in_skill(Skill.SURVIVAL)
        assert not character.is_proficient_in_skill(Skill.STEALTH)
