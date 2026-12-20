"""Backgrounds (content/backgrounds.py): the 2024 ability score bonus ("+2 to one
and +1 to another, or +1 to all three") and the free skill proficiency."""

import pytest
from content import backgrounds
from rules.abilities import Ability, Skill
from engine.character.character import Character

STR, DEX, CON, WIS, CHA = (
    Ability.STRENGTH,
    Ability.DEXTERITY,
    Ability.CONSTITUTION,
    Ability.WISDOM,
    Ability.CHARISMA,
)


class TestBackgroundBonus:
    @pytest.mark.parametrize(
        "bonuses",
        [[(STR, 2), (CON, 1)], [(STR, 1), (DEX, 1), (CON, 1)]],
        ids=["two_one", "one_one_one"],
    )
    def test_valid_splits(self, make_sources, bonuses):
        sources = make_sources()
        sources.add_effect(backgrounds.FreeBackgroundAbilityBonus(bonuses))
        character = Character(sources)
        assert sum(character.get_ability_score(a) - 10 for a in Ability) == 3

    @pytest.mark.parametrize(
        "bonuses",
        [[(STR, 3)], [(STR, 2), (STR, 1)], [(STR, 2)], [(STR, 4), (DEX, -1)]],
        ids=["plus3", "plus3_split", "total2", "negative"],
    )
    def test_invalid_splits_rejected(self, bonuses):
        with pytest.raises(ValueError):
            backgrounds.FreeBackgroundAbilityBonus(bonuses)


# ---------------------------------------------------------------------------
# Backgrounds
# ---------------------------------------------------------------------------


class TestFreeBackgroundSkillProficiency:
    def test_grants_two_skill_proficiencies(self, make_sources):
        sources = make_sources()
        chosen = [Skill.HISTORY, Skill.NATURE]
        sources.add_effect(backgrounds.FreeBackgroundSkillProficiency(chosen))
        character = Character(sources)
        for skill in chosen:
            assert character.is_proficient_in_skill(skill)

    def test_rejects_wrong_count(self):
        with pytest.raises(ValueError):
            backgrounds.FreeBackgroundSkillProficiency([Skill.HISTORY])

    def test_rejects_duplicate_skills(self):
        with pytest.raises(ValueError):
            backgrounds.FreeBackgroundSkillProficiency([Skill.HISTORY, Skill.HISTORY])
