"""content/classes/rogue/rogue_features.py: the Rogue's class features.

Expected values come from the 2024 PHB class table and feature text,
never from the engine's own output."""

import pytest
from rules.dice import Dice, Die
from content.classes.rogue import rogue_features
from engine.features.improvements import SkillProficiency
from rules.abilities import Ability, Skill
from rules.classes import CharacterClass
from engine.character.character import Character
from tests._grants import apply_features

# ---------------------------------------------------------------------------
# Rogue (2024 PHB)
# ---------------------------------------------------------------------------

# Sneak Attack damage dice column, transcribed from the 2024 PHB Rogue table.
PHB_2024_SNEAK_ATTACK_DICE = {
    1: 1,
    2: 1,
    3: 2,
    4: 2,
    5: 3,
    6: 3,
    7: 4,
    8: 4,
    9: 5,
    10: 5,
    11: 6,
    12: 6,
    13: 7,
    14: 7,
    15: 8,
    16: 8,
    17: 9,
    18: 9,
    19: 10,
    20: 10,
}


class TestRogueSneakAttack:
    def test_dice_progression_matches_phb_table(self):
        (dice,) = rogue_features.SneakAttack().dice
        assert dice.label == "Sneak Attack Damage"
        assert dice.scales_with == CharacterClass.ROGUE
        for level, num_dice in PHB_2024_SNEAK_ATTACK_DICE.items():
            assert dice.at_level(level) == Dice(
                num_dice, Die.D6
            ), f"Rogue level {level}"


class TestRogueExpertise:
    def test_doubles_proficiency_bonus_on_chosen_skills(self, make_sources):
        sources = make_sources(levels={CharacterClass.ROGUE: 5})  # proficiency bonus +3
        sources.add_effect(SkillProficiency([Skill.STEALTH]))
        sources.add_effect(SkillProficiency([Skill.PERCEPTION]))
        character = Character(sources)
        character = apply_features(
            character, [rogue_features.Expertise(Skill.STEALTH, Skill.PERCEPTION)]
        )
        dex_mod = character.get_ability_modifier(Ability.DEXTERITY)
        wis_mod = character.get_ability_modifier(Ability.WISDOM)
        assert character.get_skill_modifier(Skill.STEALTH) == dex_mod + 2 * 3
        assert character.get_skill_modifier(Skill.PERCEPTION) == wis_mod + 2 * 3

    def test_requires_proficiency(self, make_character):
        # Expertise can only double an existing proficiency bonus. The
        # proficiency may be granted by any feature, before or after, so the
        # requirement is enforced once all features have applied.
        character = make_character(levels={CharacterClass.ROGUE: 1})
        with pytest.raises(ValueError, match="unproficient skill"):
            apply_features(
                character,
                [rogue_features.Expertise(Skill.STEALTH, Skill.PERCEPTION)],
            )


class TestRogueCunningStrike:
    def test_dc_is_8_plus_dex_plus_proficiency(self, make_character):
        character = make_character(
            dexterity=16, levels={CharacterClass.ROGUE: 5}
        )  # DEX mod +3, proficiency bonus +3
        dc = rogue_features.CunningStrike().calculate_dc(character)
        assert dc == 8 + 3 + 3


class TestRogueSlipperyMind:
    def test_grants_wisdom_and_charisma_saving_throws(self, make_character):
        character = make_character(levels={CharacterClass.ROGUE: 15})
        character = apply_features(character, [rogue_features.SlipperyMind()])
        assert character.is_proficient_in_saving_throw(Ability.WISDOM)
        assert character.is_proficient_in_saving_throw(Ability.CHARISMA)
        assert not character.is_proficient_in_saving_throw(Ability.STRENGTH)
        assert not character.is_proficient_in_saving_throw(Ability.DEXTERITY)
