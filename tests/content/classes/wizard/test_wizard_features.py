"""content/classes/wizard/wizard_features.py: the Wizard's class features.

Expected values come from the 2024 PHB class table and feature text,
never from the engine's own output."""

import pytest
from content.classes.wizard import wizard_features
from engine.features.feature import RegainedOn
from engine.features.improvements import SkillProficiency
from rules.abilities import Ability, Skill
from rules.classes import CharacterClass
from engine.character.character import Character
from tests._grants import apply_features

# ---------------------------------------------------------------------------
# Wizard (2024 PHB)
# ---------------------------------------------------------------------------

# "Combined level equal to no more than half your Wizard level (round up)" -
# 2024 PHB Arcane Recovery text.
PHB_2024_ARCANE_RECOVERY_MAX_COMBINED = {
    1: 1,
    2: 1,
    3: 2,
    4: 2,
    5: 3,
    9: 5,
    10: 5,
    19: 10,
    20: 10,
}


class TestArcaneRecovery:
    @pytest.mark.parametrize(
        "level,expected", PHB_2024_ARCANE_RECOVERY_MAX_COMBINED.items()
    )
    def test_max_combined_slot_level_rounds_up(self, make_character, level, expected):
        character = make_character(levels={CharacterClass.WIZARD: level})
        description = wizard_features.ArcaneRecovery().get_description(character)
        assert f"Right now: up to {expected} levels' worth" in description

    def test_regained_on_long_rest(self, make_character):
        character = make_character(levels={CharacterClass.WIZARD: 1})
        assert (
            wizard_features.ArcaneRecovery().regained_on(character)
            == RegainedOn.LONG_REST
        )


class TestWizardScholar:
    def test_grants_expertise_in_chosen_intelligence_skill(self, make_sources):
        sources = make_sources(levels={CharacterClass.WIZARD: 2})
        sources.add_effect(SkillProficiency([Skill.ARCANA]))
        character = Character(sources)
        character = apply_features(character, [wizard_features.Scholar(Skill.ARCANA)])
        int_mod = character.get_ability_modifier(Ability.INTELLIGENCE)
        proficiency_bonus = character.get_proficiency_bonus()
        assert (
            character.get_skill_modifier(Skill.ARCANA)
            == int_mod + 2 * proficiency_bonus
        )

    def test_rejects_skill_outside_pool(self, make_character):
        with pytest.raises(ValueError):
            wizard_features.Scholar(Skill.PERSUASION)
