"""Features and level builders of the subclass in
content/classes/wizard/subclasses/wizard_enchanter.py.

Expected values come from its 2024 text in SourceTexts/SubclassTexts2024/
(quoted beside each assertion), never from the engine's own output."""

import pytest
from engine.character.character import Character
from rules.abilities import Skill
from rules.classes import CharacterClass
from content.classes.wizard.subclasses import wizard_enchanter
from tests._grants import apply_features


class TestArcanaUnleashedSubclasses:
    """Subclasses from Arcana Unleashed (SourceTexts/SubclassTexts2024/)."""

    @pytest.mark.parametrize("intelligence, expected", [(18, 4), (8, 1)])
    def test_enchanting_conversationalist_skill_bonus(
        self, make_character, intelligence, expected
    ):
        # enchanter.txt: "You gain proficiency in one of the following skills
        # of your choice: Deception, Intimidation, or Persuasion. ... you gain a
        # bonus to the check equal to your Intelligence modifier (minimum of +1)."
        from content.classes.wizard.subclasses import wizard_enchanter

        character = apply_features(
            make_character(intelligence=intelligence),
            [wizard_enchanter.EnchantingConversationalist(Skill.DECEPTION)],
        )
        assert character.is_proficient_in_skill(Skill.DECEPTION)
        assert character.get_skill_bonus(Skill.DECEPTION) == expected
        assert character.get_skill_bonus(Skill.PERSUASION) == 0
        with pytest.raises(ValueError):
            wizard_enchanter.EnchantingConversationalist(Skill.ARCANA)


# proficiency bonus by character level, PHB class-table column (typed here)
PHB_PROFICIENCY = {
    **{level: 2 for level in range(1, 5)},
    **{level: 3 for level in range(5, 9)},
    **{level: 4 for level in range(9, 13)},
    **{level: 5 for level in range(13, 17)},
    **{level: 6 for level in range(17, 21)},
}


@pytest.mark.parametrize(
    "intelligence, expected",
    # enchanter.txt Split Enchantment: "a number of times equal to your
    # Intelligence modifier" - no minimum stated (unlike its siblings).
    [(8, 0), (10, 0), (11, 0), (12, 1), (14, 2), (18, 4), (20, 5)],
)
def test_split_enchantment_uses_equal_intelligence_modifier_without_minimum(
    make_character, intelligence, expected
):
    character = make_character(
        intelligence=intelligence, levels={CharacterClass.WIZARD: 10}
    )
    assert wizard_enchanter.SplitEnchantment().number_of_uses(character) == expected


@pytest.mark.parametrize("wizard_level", [3, 6, 10, 14, 18])
@pytest.mark.parametrize("intelligence", [8, 16, 20])
def test_enchanter_save_dcs_are_8_plus_proficiency_plus_intelligence(
    make_character, wizard_level, intelligence
):
    # enchanter.txt: Hypnotic Presence / Instinctive Charm / Alter Memories all use
    # "your spell save DC" = 8 + proficiency bonus + spellcasting modifier (INT).
    # Modifier by hand: 8 -> -1, 16 -> +3, 20 -> +5.
    modifier = {8: -1, 16: 3, 20: 5}[intelligence]
    character = make_character(
        intelligence=intelligence, levels={CharacterClass.WIZARD: wizard_level}
    )
    expected = 8 + PHB_PROFICIENCY[wizard_level] + modifier
    for feature in (
        wizard_enchanter.HypnoticPresence(),
        wizard_enchanter.InstinctiveCharm(),
        wizard_enchanter.AlterMemories(),
    ):
        assert feature.calculate_dc(character) == expected, feature.name


# ---------------------------------------------------------------------------
# Skill and proficiency grants


@pytest.mark.parametrize(
    "skill", [Skill.DECEPTION, Skill.INTIMIDATION, Skill.PERSUASION]
)
@pytest.mark.parametrize(
    "intelligence, bonus",
    # "a bonus ... equal to your Intelligence modifier (minimum of +1)".
    [(8, 1), (10, 1), (12, 1), (14, 2), (20, 5)],
)
def test_conversationalist_bonus_is_intelligence_modifier_min_one(
    make_character, skill, intelligence, bonus
):
    character = apply_features(
        make_character(intelligence=intelligence, levels={CharacterClass.WIZARD: 3}),
        [wizard_enchanter.EnchantingConversationalist(skill)],
    )
    assert character.is_proficient_in_skill(skill)
    assert character.get_skill_bonus(skill) == bonus
    others = {Skill.DECEPTION, Skill.INTIMIDATION, Skill.PERSUASION} - {skill}
    for other in others:
        assert not character.is_proficient_in_skill(other)
        assert character.get_skill_bonus(other) == 0


def test_conversationalist_bonus_tracks_intelligence_changes(make_sources):
    # The bonus is a formula: rebuilding after an INT change must change it.
    from engine.character.ability_scores import AbilityScores

    sources = make_sources(intelligence=10, levels={CharacterClass.WIZARD: 3})
    sources.add_effect(wizard_enchanter.EnchantingConversationalist(Skill.DECEPTION))
    assert Character(sources).get_skill_bonus(Skill.DECEPTION) == 1
    sources.base_abilities = AbilityScores(10, 10, 10, 18, 10, 10)
    assert Character(sources).get_skill_bonus(Skill.DECEPTION) == 4
