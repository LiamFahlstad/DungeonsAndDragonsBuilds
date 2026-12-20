"""Features and level builders of the subclass in
content/classes/ranger/subclasses/ranger_fey_wanderer.py.

Expected values come from its 2024 text in SourceTexts/SubclassTexts2024/
(quoted beside each assertion), never from the engine's own output."""

import pytest
from rules.abilities import Skill
from content.classes.ranger.subclasses import ranger_fey_wanderer
from tests._grants import apply_features


class TestPromisedPassiveBenefits:
    @pytest.mark.parametrize("wisdom, expected", [(16, 3), (8, 1)])
    def test_otherworldly_glamour_charisma_checks(
        self, make_character, wisdom, expected
    ):
        # fey_wanderer.txt: "Whenever you make a Charisma check, you gain a
        # bonus to the check equal to your Wisdom modifier (Minimum of +1)."
        character = apply_features(
            make_character(wisdom=wisdom),
            [ranger_fey_wanderer.OtherworldlyGlamour(Skill.PERSUASION)],
        )
        for skill in (Skill.DECEPTION, Skill.INTIMIDATION, Skill.PERSUASION):
            assert character.get_skill_bonus(skill) == expected
        assert character.get_skill_bonus(Skill.STEALTH) == 0
        # "You also gain proficiency in one of these skills of your choice."
        assert character.is_proficient_in_skill(Skill.PERSUASION)
