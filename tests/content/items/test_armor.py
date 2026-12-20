"""
Armor stats and AC calculation (character_content/items/armor).

The armor table is transcribed from the PHB, not read back from the code.
"""

import pytest

from character_content.items import armor as armor_types
from rules.armor import ArmorType
from rules.dice import DiceRollCondition
from rules.abilities import Skill
from engine.character.character import Character

L, M, H = ArmorType.LIGHT, ArmorType.MEDIUM, ArmorType.HEAVY

# class, type, base AC, Str requirement, stealth disadvantage, weight lb, cost GP
PHB_ARMOR = [
    (armor_types.PaddedArmor, L, 11, None, True, 8, 5),
    (armor_types.LeatherArmor, L, 11, None, False, 10, 10),
    (armor_types.StuddedLeatherArmor, L, 12, None, False, 13, 45),
    (armor_types.HideArmor, M, 12, None, False, 12, 10),
    (armor_types.ChainShirtArmor, M, 13, None, False, 20, 50),
    (armor_types.ScaleMailArmor, M, 14, None, True, 45, 50),
    (armor_types.BreastplateArmor, M, 14, None, False, 20, 400),
    (armor_types.HalfPlateArmor, M, 15, None, True, 40, 750),
    (armor_types.RingMailArmor, H, 14, None, True, 40, 30),
    (armor_types.ChainMailArmor, H, 16, 13, True, 55, 75),
    (armor_types.SplintArmor, H, 17, 15, True, 60, 200),
    (armor_types.PlateArmor, H, 18, 15, True, 65, 1500),
]


@pytest.mark.parametrize(
    "armor_class,armor_type,base_ac,strength,stealth,weight,cost",
    PHB_ARMOR,
    ids=[row[0].__name__ for row in PHB_ARMOR],
)
def test_armor_matches_phb(
    armor_class, armor_type, base_ac, strength, stealth, weight, cost
):
    armor = armor_class()
    assert armor.armor_type == armor_type
    assert armor.base_ac == base_ac
    assert armor.strength_requirement == strength
    assert armor.stealth_disadvantage == stealth
    assert armor.weight == weight
    assert armor.value == cost
    assert not armor.is_shield


def test_shield_matches_phb():
    shield = armor_types.ShieldArmor()
    assert shield.is_shield
    assert shield.ac_bonus == 2
    assert shield.weight == 6
    assert shield.value == 10


class TestArmorClass:
    def test_unarmored_is_10_plus_dex(self, make_character):
        character = make_character(dexterity=16)
        assert character.calculate_armor_class() == 13

    def test_light_armor_adds_full_dex(self, make_sources):
        sources = make_sources(dexterity=20)
        sources.add_effect(armor_types.StuddedLeatherArmor())
        character = Character(sources)
        assert character.calculate_armor_class() == 12 + 5

    def test_medium_armor_caps_dex_at_2(self, make_sources):
        sources = make_sources(dexterity=20)
        sources.add_effect(armor_types.BreastplateArmor())
        character = Character(sources)
        assert character.calculate_armor_class() == 14 + 2

    def test_medium_armor_below_cap(self, make_sources):
        sources = make_sources(dexterity=12)
        sources.add_effect(armor_types.HalfPlateArmor())
        character = Character(sources)
        assert character.calculate_armor_class() == 15 + 1

    def test_medium_armor_negative_dex_applies(self, make_sources):
        sources = make_sources(dexterity=8, strength=15)
        sources.add_effect(armor_types.HideArmor())
        character = Character(sources)
        assert character.calculate_armor_class() == 12 - 1

    def test_heavy_armor_ignores_dex(self, make_sources):
        sources = make_sources(dexterity=20, strength=15)
        sources.add_effect(armor_types.PlateArmor())
        character = Character(sources)
        assert character.calculate_armor_class() == 18

    def test_heavy_armor_ignores_negative_dex(self, make_sources):
        sources = make_sources(dexterity=6, strength=15)
        sources.add_effect(armor_types.PlateArmor())
        character = Character(sources)
        assert character.calculate_armor_class() == 18

    def test_shield_stacks_with_armor(self, make_sources):
        sources = make_sources(
            dexterity=14,
            strength=13,
            armor_training=[
                ArmorType.LIGHT,
                ArmorType.MEDIUM,
                ArmorType.HEAVY,
                ArmorType.SHIELD,
            ],
        )
        sources.add_effect(armor_types.ChainMailArmor())
        sources.add_effect(armor_types.ShieldArmor())
        character = Character(sources)
        assert character.calculate_armor_class() == 16 + 2

    def test_shield_alone_adds_to_unarmored(self, make_sources):
        sources = make_sources(dexterity=14, armor_training=[ArmorType.SHIELD])
        sources.add_effect(armor_types.ShieldArmor())
        character = Character(sources)
        assert character.calculate_armor_class() == 10 + 2 + 2

    def test_unworn_armor_has_no_effect(self, make_sources):
        sources = make_sources(dexterity=14)
        sources.add_effect(armor_types.PlateArmor(is_wearing=False))
        character = Character(sources)
        assert character.calculate_armor_class() == 12

    def test_stealth_disadvantage_applied(self, make_sources):
        sources = make_sources(strength=15)
        sources.add_effect(armor_types.PlateArmor())
        character = Character(sources)
        assert (
            character.get_skill_roll_condition(Skill.STEALTH)
            == DiceRollCondition.DISADVANTAGE
        )

    def test_no_stealth_disadvantage_for_leather(self, make_sources):
        sources = make_sources(armor_training=[ArmorType.LIGHT])
        sources.add_effect(armor_types.LeatherArmor())
        character = Character(sources)
        assert (
            character.get_skill_roll_condition(Skill.STEALTH)
            == DiceRollCondition.NEUTRAL
        )


class TestStrengthRequirement:
    # House rule, documented in Improvements.StrengthRequirement: the engine
    # rejects the build outright. (PHB: speed -10 ft instead.)
    def test_below_requirement_rejected(self, make_sources):
        sources = make_sources(strength=14)
        sources.add_effect(armor_types.PlateArmor())
        character = Character(sources)
        with pytest.raises(ValueError, match="Strength"):
            character.validate()

    def test_exactly_meets_requirement(self, make_sources):
        sources = make_sources(strength=15)
        sources.add_effect(armor_types.PlateArmor())
        character = Character(sources)
        assert character.calculate_armor_class() == 18
