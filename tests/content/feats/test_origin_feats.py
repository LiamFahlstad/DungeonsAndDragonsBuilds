"""Origin feats (content/feats/origin_feats.py).

Expected values come from the 2024 PHB feat text, hand-derived from the rule,
not copied from running the code:
- Tough: 2 Hit Points per character level.
- Alert: Proficiency Bonus to Initiative, from the 2024 PHB table.
- Skilled: proficiency in three skills.
- Magic Initiate: two cantrips and a level 1 spell from one class list.
- Familiar Friend (Arcana Unleashed 2026): Find Familiar once per Long Rest."""

import pytest
from content.feats import origin_feats
from rules.abilities import Ability, Skill
from rules.classes import CharacterClass
from rules.damage import DamageType
from engine.character.character import Character
from content.spells import spell_classes as Spells

STR, DEX, CON, INT, WIS, CHA = (
    Ability.STRENGTH,
    Ability.DEXTERITY,
    Ability.CONSTITUTION,
    Ability.INTELLIGENCE,
    Ability.WISDOM,
    Ability.CHARISMA,
)

# 2024 PHB proficiency bonus by character level, transcribed from the table
# (not derived from the engine's own formula).
PHB_PROFICIENCY_BONUS = {
    1: 2,
    2: 2,
    3: 2,
    4: 2,
    5: 3,
    6: 3,
    7: 3,
    8: 3,
    9: 4,
    10: 4,
    11: 4,
    12: 4,
    13: 5,
    14: 5,
    15: 5,
    16: 5,
    17: 6,
    18: 6,
    19: 6,
    20: 6,
}

# ---------------------------------------------------------------------------
# Feats from Arcana Unleashed 2026, Lorwyn and Astarion's Book of Hungers
# ---------------------------------------------------------------------------

SPELLCASTING_ORIGIN_FEATS = [
    (origin_feats.ArcaneArtist, "Minor Illusion"),
    (origin_feats.ArcaneEloquence, "Vicious Mockery"),
    (origin_feats.ArcaneInfiltrator, "Friends"),
    (origin_feats.ArcaneOmens, "Guidance"),
    (origin_feats.ArcaneOverload, "Fire Bolt"),
    (origin_feats.ArcaneSafeguard, "Resistance"),
    (origin_feats.ChildOfTheSun, "Faerie Fire"),
    (origin_feats.ShadowmoorHexer, "Hex"),
]

# ---------------------------------------------------------------------------
# Origin feats
# ---------------------------------------------------------------------------


class TestSkilled:
    def test_grants_three_skill_proficiencies(self, make_sources):
        sources = make_sources()
        chosen = [Skill.ATHLETICS, Skill.ARCANA, Skill.PERSUASION]
        sources.add_effect(origin_feats.Skilled(chosen))
        character = Character(sources)
        for skill in chosen:
            assert character.is_proficient_in_skill(skill)
        assert not character.is_proficient_in_skill(Skill.STEALTH)

    def test_rejects_wrong_count(self):
        with pytest.raises(ValueError):
            origin_feats.Skilled([Skill.ATHLETICS, Skill.ARCANA])

    def test_rejects_duplicate_skills(self):
        with pytest.raises(ValueError):
            origin_feats.Skilled([Skill.ATHLETICS, Skill.ATHLETICS, Skill.ARCANA])


class TestAlert:
    @pytest.mark.parametrize(
        "level", [1, 4, 5, 8, 9, 12, 13, 16, 17, 20], ids=lambda l: f"level_{l}"
    )
    def test_initiative_gains_proficiency_bonus(self, make_sources, level):
        # 2024 PHB Alert: "you can add your Proficiency Bonus to the roll."
        sources = make_sources(dexterity=16, levels={CharacterClass.FIGHTER: level})
        dex_modifier = 3  # DEX 16 -> +3
        expected_pb = PHB_PROFICIENCY_BONUS[level]
        sources.add_effect(origin_feats.Alert())
        character = Character(sources)
        assert character.calculate_initiative() == dex_modifier + expected_pb

    def test_no_initiative_bonus_without_the_feat(self, make_character):
        character = make_character(dexterity=16, levels={CharacterClass.FIGHTER: 5})
        assert character.calculate_initiative() == 3


class TestTough:
    @pytest.mark.parametrize(
        "level,expected_bonus",
        [(1, 2), (4, 8), (5, 10), (11, 22), (20, 40)],
        ids=lambda v: str(v),
    )
    def test_hit_point_bonus_scales_with_level(
        self, make_sources, level, expected_bonus
    ):
        # "You gain 2 additional Hit Points for each level you have."
        sources = make_sources(levels={CharacterClass.FIGHTER: level})
        without = Character(sources)
        sources.add_effect(origin_feats.Tough())
        character = Character(sources)
        bonus = character.calculate_hit_points() - without.calculate_hit_points()
        assert bonus == expected_bonus

    def test_hit_point_bonus_uses_total_character_level_when_multiclassed(
        self, make_sources
    ):
        # Fighter 3 / Wizard 2 = character level 5, even though neither class
        # alone reached level 5: the feat scales off total level, "each level
        # you have", not levels in a single class.
        sources = make_sources(
            levels={CharacterClass.FIGHTER: 3, CharacterClass.WIZARD: 2}
        )
        without = Character(sources)
        sources.add_effect(origin_feats.Tough())
        character = Character(sources)
        bonus = character.calculate_hit_points() - without.calculate_hit_points()
        assert bonus == 10

    def test_full_hit_points_level_1_fighter(self, make_sources):
        # Fighter d10 hit die, CON 10 (+0): 10 + 0, then Tough's +2*1.
        sources = make_sources(constitution=10, levels={CharacterClass.FIGHTER: 1})
        sources.add_effect(origin_feats.Tough())
        character = Character(sources)
        assert character.calculate_hit_points() == 12

    def test_full_hit_points_level_5_fighter(self, make_sources):
        # Fighter d10 (avg 6), CON 14 (+2): 10+2, then 4*(6+2) = 32 -> 44,
        # then Tough's +2*5 = 10 -> 54.
        sources = make_sources(constitution=14, levels={CharacterClass.FIGHTER: 5})
        sources.add_effect(origin_feats.Tough())
        character = Character(sources)
        assert character.calculate_hit_points() == 54

    def test_full_hit_points_level_20_fighter(self, make_sources):
        # Fighter d10 (avg 6), CON 20 (+5): 10+5, then 19*(6+5) = 209 -> 224,
        # then Tough's +2*20 = 40 -> 264.
        sources = make_sources(constitution=20, levels={CharacterClass.FIGHTER: 20})
        sources.add_effect(origin_feats.Tough())
        character = Character(sources)
        assert character.calculate_hit_points() == 264


class TestMagicInitiate:
    def test_cleric_variant_prepares_chosen_spells(self, make_character):
        feat = origin_feats.MagicInitiateCleric(
            cantrip_1=Spells.SacredFlame,
            cantrip_2=Spells.Guidance,
            spell=Spells.Bless,
            spell_casting_ability=WIS,
        )
        assert [s.name for s in feat.granted_spells()] == [
            "Sacred Flame",
            "Guidance",
            "Bless",
        ]
        assert {s.ability for s in feat.granted_spells()} == {WIS}

    def test_wizard_variant_prepares_chosen_spells(self, make_character):
        feat = origin_feats.MagicInitiateWizard(
            cantrip_1=Spells.FireBolt,
            cantrip_2=Spells.MageHand,
            spell=Spells.BurningHands,
            spell_casting_ability=INT,
        )
        assert [s.name for s in feat.granted_spells()] == [
            "Fire Bolt",
            "Mage Hand",
            "Burning Hands",
        ]

    def test_druid_variant_prepares_chosen_spells(self, make_character):
        feat = origin_feats.MagicInitiateDruid(
            cantrip_1=Spells.ProduceFlame,
            cantrip_2=Spells.Guidance,
            spell=Spells.CureWounds,
            spell_casting_ability=WIS,
        )
        assert [s.name for s in feat.granted_spells()] == [
            "Produce Flame",
            "Guidance",
            "Cure Wounds",
        ]

    def test_rejects_cantrip_not_on_chosen_class_list(self):
        with pytest.raises(ValueError):
            origin_feats.MagicInitiateWizard(
                cantrip_1=Spells.SacredFlame,  # a Cleric cantrip
                cantrip_2=Spells.MageHand,
                spell=Spells.BurningHands,
                spell_casting_ability=INT,
            )

    def test_rejects_level_1_spell_from_wrong_class_list(self):
        with pytest.raises(ValueError):
            origin_feats.MagicInitiateCleric(
                cantrip_1=Spells.SacredFlame,
                cantrip_2=Spells.Guidance,
                spell=Spells.BurningHands,  # not a Cleric spell
                spell_casting_ability=WIS,
            )

    def test_base_class_rejects_non_cleric_druid_wizard(self):
        with pytest.raises(ValueError):
            origin_feats.MagicInitiate(
                cantrip_1=Spells.ViciousMockery,
                cantrip_2=Spells.ViciousMockery,
                spell=Spells.HealingWord,
                spell_casting_ability=CHA,
                character_class=CharacterClass.BARD,
            )


class TestEmeraldEnclaveFledgling:
    def test_always_prepares_speak_with_animals(self):
        feat = origin_feats.EmeraldEnclaveFledgling(spell_casting_ability=WIS)
        assert [s.spell for s in feat.granted_spells()] == [Spells.SpeakWithAnimals]
        assert {s.ability for s in feat.granted_spells()} == {WIS}

    @pytest.mark.parametrize("bad_ability", [STR, DEX, CON])
    def test_rejects_physical_spellcasting_ability(self, bad_ability):
        with pytest.raises(ValueError):
            origin_feats.EmeraldEnclaveFledgling(spell_casting_ability=bad_ability)


class TestFamiliarFriend:
    def test_always_prepares_find_familiar(self):
        feat = origin_feats.FamiliarFriend(spell_casting_ability=INT)
        assert [s.name for s in feat.granted_spells()] == ["Find Familiar"]

    @pytest.mark.parametrize("bad_ability", [STR, DEX, CON])
    def test_rejects_physical_spellcasting_ability(self, bad_ability):
        with pytest.raises(ValueError):
            origin_feats.FamiliarFriend(spell_casting_ability=bad_ability)

    def test_number_of_uses_is_one_per_long_rest(self, make_character):
        character = make_character(levels={CharacterClass.WIZARD: 5})
        feat = origin_feats.FamiliarFriend(spell_casting_ability=INT)
        assert feat.number_of_uses(character) == 1


class TestPurpleDragonRook:
    def test_grants_proficiency_in_chosen_skill(self, make_sources):
        sources = make_sources()
        sources.add_effect(origin_feats.PurpleDragonRook(Skill.INSIGHT))
        character = Character(sources)
        assert character.is_proficient_in_skill(Skill.INSIGHT)

    def test_rejects_skill_outside_entreat_pool(self):
        with pytest.raises(ValueError):
            origin_feats.PurpleDragonRook(Skill.ATHLETICS)


class TestCrafter:
    def test_accepts_valid_tool_choices(self):
        feat = origin_feats.Crafter(["Smith", "Weaver", "Woodcarver"])
        text = feat.get_tool_choices()
        assert "Smith's Tools" in text
        assert "Weaver's Tools" in text

    def test_rejects_unknown_tool(self):
        # Crafter defers validation to get_tool_choices() rather than
        # __init__ - the constructor itself doesn't check the tool names.
        feat = origin_feats.Crafter(["Smith", "NotARealTool"])
        with pytest.raises(ValueError):
            feat.get_tool_choices()


@pytest.mark.parametrize(
    "feat_class,spell",
    SPELLCASTING_ORIGIN_FEATS,
    ids=[c.__name__ for c, _ in SPELLCASTING_ORIGIN_FEATS],
)
class TestSpellcastingOriginFeats:
    def test_teaches_its_spell_with_the_chosen_ability(self, feat_class, spell):
        feat = feat_class(WIS)
        assert [s.name for s in feat.granted_spells()] == [spell]
        assert {s.ability for s in feat.granted_spells()} == {WIS}

    @pytest.mark.parametrize("bad_ability", [STR, DEX, CON])
    def test_rejects_physical_spellcasting_ability(
        self, feat_class, spell, bad_ability
    ):
        with pytest.raises(ValueError):
            feat_class(bad_ability)


class TestArcaneUndertaker:
    def test_teaches_the_chosen_necromancy_cantrip(self):
        feat = origin_feats.ArcaneUndertaker(Spells.TollTheDead, INT)
        assert [s.name for s in feat.granted_spells()] == ["Toll the Dead"]
        assert {s.ability for s in feat.granted_spells()} == {INT}


class TestPortalJumper:
    def test_grants_the_chosen_resistance(self, make_sources):
        sources = make_sources()
        sources.add_effect(origin_feats.PortalJumper(DamageType.PSYCHIC))
        character = Character(sources)
        assert character.is_resistant_to_damage(DamageType.PSYCHIC)
        assert not character.is_resistant_to_damage(DamageType.RADIANT)

    def test_rejects_damage_type_not_on_its_list(self):
        with pytest.raises(ValueError):
            origin_feats.PortalJumper(DamageType.FIRE)

    @pytest.mark.parametrize("level", [1, 5, 9, 13, 17])
    def test_uses_equal_proficiency_bonus(self, make_character, level):
        character = make_character(levels={CharacterClass.FIGHTER: level})
        feat = origin_feats.PortalJumper(DamageType.RADIANT)
        assert feat.number_of_uses(character) == PHB_PROFICIENCY_BONUS[level]


class TestTransmutedAnatomy:
    def test_speed_increases_by_5_feet(self, make_sources):
        sources = make_sources()
        sources.add_effect(origin_feats.TransmutedAnatomy())
        assert Character(sources).calculate_speed() == 35
