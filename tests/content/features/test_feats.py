"""
Feats under content/features/character_feats/: origin feats
(origin_feats.py), general feats (general_feats.py), backgrounds
(backgrounds.py) and epic boons (epic_boon.py).

Expected values come from the 2024 PHB feat text (which the engine's own
`get_description()` strings happen to quote closely - the *numbers* below are
independently hand-derived from the rule, not copied from running the code):

- Half-feats ("Actor", "Durable", ...): "+1 to <ability>, to a maximum of 20."
  Level 4+ prerequisite (2024 PHB general feats).
- Tough: "You gain 2 additional Hit Points for each level you have. Whenever
  you gain a new level, you gain 2 additional Hit Points." -> total bonus is
  2 * character level (using total character level for multiclass, since the
  feat says "each level you have", not "each level in the class you took it
  with").
- Alert (2024 PHB): "you can add your Proficiency Bonus to the [Initiative]
  roll." Proficiency bonus by level is the 2024 PHB table (2/3/4/5/6 for
  levels 1-4/5-8/9-12/13-16/17-20), transcribed here rather than computed
  with the engine's own formula.
- Resilient: "+1 to the chosen ability, to a maximum of 20" + "you gain
  saving throw proficiency with the chosen ability."
- Skilled / Free Background Skill Proficiency: proficiency in a specific
  count of skills, validated against the full skill list.
- Magic Initiate: two cantrips + one level 1 spell from a single class list
  (Cleric, Druid, or Wizard), validated against that class's spell list.
- Familiar Friend (Arcana Unleashed 2026 homebrew): the feat's own
  description says "You can cast it once...and you regain the ability to
  cast it in this way when you finish a Long Rest" (Find Familiar) - i.e.
  ONE use per long rest, independent of Proficiency Bonus.

- Epic boons (2024 PHB / Arcana Unleashed 2026): "+1 to <ability>, to a
  maximum of 30" - the one ASI allowed past 20. Boon of Speed +30 ft, Boon
  of Fortitude +40 Hit Point maximum, Boon of Truesight 60 ft Truesight,
  Boon of Energy Resistance two different listed damage types, Boon of
  Skill proficiency in every skill plus Expertise in one.
- Feats whose benefit returns "when you finish a Short or Long Rest" must
  report RegainedOn.SHORT_OR_LONG_REST, since the combat UI's short rest
  only refills features with a short-rest cadence.
"""

import pytest

from content import backgrounds
from content.feats import epic_boons, general_feats, origin_feats
from content.feats import fighting_styles
from engine.features.feature import FeatureUses, RegainedOn
from engine.features.improvements import SkillProficiency
from rules.abilities import Ability, Skill
from rules.classes import CharacterClass
from rules.conditions import Condition
from rules.damage import DamageType
from rules.creatures import Sense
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


def xfail_bug(reason: str):
    return pytest.mark.xfail(strict=True, reason=f"BUG: {reason}")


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


# ---------------------------------------------------------------------------
# General feats: shared half-feat shape (+1 ability capped at 20, level 4+)
# ---------------------------------------------------------------------------

# (feat class, a valid ability per its own PHB text, an ability NOT on its list)
HALF_FEATS = [
    (general_feats.Athlete, STR, CHA),
    (general_feats.Athlete, DEX, CHA),
    (general_feats.Chef, CON, STR),
    (general_feats.Chef, WIS, STR),
    (general_feats.CrossbowExpert, DEX, STR),
    (general_feats.Crusher, STR, DEX),
    (general_feats.Crusher, CON, DEX),
    (general_feats.DefensiveDuelist, DEX, STR),
    (general_feats.DualWielder, STR, CHA),
    (general_feats.Durable, CON, STR),
    (general_feats.ElementalAdept, INT, STR),
    (general_feats.ElementalAdept, WIS, STR),
    (general_feats.FeyTouched, CHA, STR),
    (general_feats.Grappler, STR, CHA),
    (general_feats.GreatWeaponMaster, STR, DEX),
    (general_feats.InspiringLeader, WIS, STR),
    (general_feats.InspiringLeader, CHA, STR),
    (general_feats.KeenMind, INT, STR),
    (general_feats.MageSlayer, STR, CHA),
    (general_feats.MageSlayer, DEX, CHA),
    (general_feats.MountedCombatant, WIS, CHA),
    (general_feats.Observant, WIS, STR),
    (general_feats.Piercer, DEX, CHA),
    (general_feats.Poisoner, DEX, STR),
    (general_feats.Poisoner, INT, STR),
    (general_feats.PolearmMaster, STR, CHA),
    (general_feats.RitualCaster, WIS, STR),
    (general_feats.Sentinel, DEX, CHA),
    (general_feats.ShadowTouched, CHA, STR),
    (general_feats.Sharpshooter, DEX, STR),
    (general_feats.ShieldMaster, STR, DEX),
    (general_feats.Slasher, STR, CHA),
    (general_feats.Speedy, DEX, STR),
    (general_feats.SpellSniper, WIS, STR),
    (general_feats.Telekinetic, CHA, STR),
    (general_feats.Telepathic, CHA, STR),
    (general_feats.WarCaster, INT, STR),
    (general_feats.WeaponMaster, DEX, CHA),
    (general_feats.AbjurationAdept, INT, STR),
    (general_feats.ConjurationAdept, WIS, STR),
    (general_feats.DivinationAdept, CHA, DEX),
    (general_feats.EnchantmentAdept, CHA, CON),
    (general_feats.EvocationAdept, INT, DEX),
    (general_feats.IllusionAdept, INT, STR),
    (general_feats.NecromancyAdept, WIS, CON),
    (general_feats.TransmutationAdept, INT, DEX),
    (general_feats.SpellSubterfuge, CHA, STR),
    (general_feats.ShiftingCombatant, STR, CHA),
    (general_feats.TacticalCombatant, DEX, INT),
]


@pytest.mark.parametrize(
    "feat_class,ability,other_ability",
    HALF_FEATS,
    ids=[f"{c.__name__}_{a.name}" for c, a, _ in HALF_FEATS],
)
class TestHalfFeatShape:
    def test_grants_plus_one_to_chosen_ability(
        self, make_sources, feat_class, ability, other_ability
    ):
        sources = make_sources(**{ability.name.lower(): 14})
        sources.add_effect(feat_class(character_level=4, ability=ability))
        character = Character(sources)
        assert character.get_ability_score(ability) == 15

    def test_capped_at_20(self, make_sources, feat_class, ability, other_ability):
        sources = make_sources(**{ability.name.lower(): 20})
        sources.add_effect(feat_class(character_level=4, ability=ability))
        character = Character(sources)
        assert character.get_ability_score(ability) == 20

    def test_rejects_ability_not_on_its_list(self, feat_class, ability, other_ability):
        with pytest.raises(ValueError):
            feat_class(character_level=4, ability=other_ability)

    def test_rejects_character_below_level_4(self, feat_class, ability, other_ability):
        with pytest.raises(ValueError):
            feat_class(character_level=3, ability=ability)


class TestResilient:
    def test_grants_ability_increase_and_save_proficiency(self, make_sources):
        sources = make_sources(wisdom=14)
        character = Character(sources)
        assert not character.is_proficient_in_saving_throw(WIS)
        sources.add_effect(general_feats.Resilient(character_level=4, ability=WIS))
        character = Character(sources)
        assert character.get_ability_score(WIS) == 15
        assert character.is_proficient_in_saving_throw(WIS)

    def test_save_proficiency_still_granted_when_score_already_20(self, make_sources):
        sources = make_sources(wisdom=20)
        sources.add_effect(general_feats.Resilient(character_level=4, ability=WIS))
        character = Character(sources)
        assert character.get_ability_score(WIS) == 20
        assert character.is_proficient_in_saving_throw(WIS)

    def test_any_ability_is_a_valid_choice(self, make_sources):
        # Unlike most half-feats, Resilient's ability list is "any ability".
        sources = make_sources(strength=10)
        sources.add_effect(general_feats.Resilient(character_level=4, ability=STR))
        character = Character(sources)
        assert character.get_ability_score(STR) == 11
        assert character.is_proficient_in_saving_throw(STR)


class TestSkillExpert:
    def test_grants_ability_bonus_proficiency_and_expertise(self, make_sources):
        sources = make_sources(intelligence=14)
        sources.add_effect(
            general_feats.SkillExpert(
                character_level=4, ability=INT, skill=Skill.ARCANA
            )
        )
        character = Character(sources)
        assert character.get_ability_score(INT) == 15
        assert character.is_proficient_in_skill(Skill.ARCANA)
        assert character.has_expertise_in_skill(Skill.ARCANA)

    def test_does_not_double_grant_if_already_proficient(self, make_sources):
        sources = make_sources(intelligence=14)
        sources.add_effect(SkillProficiency([Skill.ARCANA]))
        # Should not raise, and should still add expertise on top of the
        # pre-existing proficiency.
        sources.add_effect(
            general_feats.SkillExpert(
                character_level=4, ability=INT, skill=Skill.ARCANA
            )
        )
        character = Character(sources)
        assert character.has_expertise_in_skill(Skill.ARCANA)

    def test_any_ability_is_a_valid_choice(self, make_sources):
        sources = make_sources(charisma=10)
        sources.add_effect(
            general_feats.SkillExpert(
                character_level=4, ability=CHA, skill=Skill.PERSUASION
            )
        )
        character = Character(sources)
        assert character.get_ability_score(CHA) == 11


class TestSkulker:
    def test_grants_ten_foot_blindsight(self, make_sources):
        sources = make_sources(dexterity=14)
        sources.add_effect(general_feats.Skulker(character_level=4, ability=DEX))
        character = Character(sources)
        assert character.get_sense_range(Sense.BLINDSIGHT) == 10

    def test_rejects_ability_not_dexterity(self):
        with pytest.raises(ValueError):
            general_feats.Skulker(character_level=4, ability=STR)


class TestSavingThrowDCFeats:
    @pytest.mark.parametrize(
        "level,ability_score,expected_pb",
        [(4, 16, 2), (5, 16, 3), (9, 16, 4), (13, 16, 5), (17, 16, 6)],
    )
    def test_actor_dc_is_8_plus_charisma_mod_plus_proficiency(
        self, make_character, level, ability_score, expected_pb
    ):
        # DC 8 plus Charisma modifier and Proficiency Bonus. CHA 16 -> +3.
        character = make_character(
            charisma=ability_score, levels={CharacterClass.FIGHTER: level}
        )
        feat = general_feats.Actor(character_level=4, ability=CHA)
        assert feat.calculate_dc(character) == 8 + 3 + expected_pb

    def test_shield_master_dc_is_8_plus_strength_mod_plus_proficiency(
        self, make_character
    ):
        # STR 18 -> +4, level 5 -> proficiency bonus +3.
        character = make_character(strength=18, levels={CharacterClass.FIGHTER: 5})
        feat = general_feats.ShieldMaster(character_level=4, ability=STR)
        assert feat.calculate_dc(character) == 8 + 4 + 3

    def test_telekinetic_dc_uses_the_ability_increased_by_the_feat(
        self, make_character
    ):
        # DC uses the modifier of whichever ability (INT/WIS/CHA) was chosen
        # for this instance of the feat, not always the same one.
        character = make_character(
            wisdom=16, charisma=10, levels={CharacterClass.WIZARD: 5}
        )
        feat = general_feats.Telekinetic(character_level=4, ability=WIS)
        assert feat.calculate_dc(character) == 8 + 3 + 3  # WIS 16 (+3), PB +3

    def test_poisoner_dc_uses_the_ability_increased_by_the_feat(self, make_character):
        character = make_character(
            dexterity=10, intelligence=18, levels={CharacterClass.ROGUE: 9}
        )
        feat = general_feats.Poisoner(character_level=4, ability=INT)
        assert feat.calculate_dc(character) == 8 + 4 + 4  # INT 18 (+4), PB +4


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


# ---------------------------------------------------------------------------
# Epic boons
# ---------------------------------------------------------------------------


class TestDummyEpicBoon:
    def test_is_a_harmless_placeholder(self, make_sources):
        sources = make_sources(strength=20)
        boon = epic_boons.DummyEpicBoon()
        sources.add_effect(boon)
        character = Character(sources)
        assert character.get_ability_score(STR) == 20
        assert boon.name == "Epic Boon"


# (boon class, a valid ability per its own text)
EPIC_BOONS = [
    (epic_boons.BoonOfCombatProwess, STR),
    (epic_boons.BoonOfDimensionalTravel, DEX),
    (epic_boons.BoonOfEruptingSpellpower, INT),
    (epic_boons.BoonOfFate, WIS),
    (epic_boons.BoonOfFortitude, CON),
    (epic_boons.BoonOfIrresistibleOffense, STR),
    (epic_boons.BoonOfRecovery, CON),
    (epic_boons.BoonOfSpeed, DEX),
    (epic_boons.BoonOfSpellRecall, CHA),
    (epic_boons.BoonOfTheIronMind, CON),
    (epic_boons.BoonOfTheNightSpirit, DEX),
    (epic_boons.BoonOfTruesight, WIS),
    (epic_boons.BoonOfBloodshed, STR),
    (epic_boons.BoonOfBountifulHealth, CON),
    (epic_boons.BoonOfCommunication, CHA),
    (epic_boons.BoonOfDesperateResilience, CON),
    (epic_boons.BoonOfExquisiteRadiance, WIS),
    (epic_boons.BoonOfFluidForms, WIS),
    (epic_boons.BoonOfFortunesFavor, DEX),
    (epic_boons.BoonOfPoisonMastery, DEX),
    (epic_boons.BoonOfRevelry, CHA),
    (epic_boons.BoonOfTerror, CHA),
    (epic_boons.BoonOfTheBrightSun, CON),
    (epic_boons.BoonOfTheFuriousStorm, INT),
    (epic_boons.BoonOfTheSoulDrinker, STR),
]

# (boon class, an ability NOT on its restricted list)
RESTRICTED_EPIC_BOONS = [
    (epic_boons.BoonOfEruptingSpellpower, STR),
    (epic_boons.BoonOfIrresistibleOffense, INT),
    (epic_boons.BoonOfSpellRecall, DEX),
    # "Increase your Intelligence, Wisdom, or Charisma score"
    (epic_boons.BoonOfCommunication, STR),
    (epic_boons.BoonOfFluidForms, DEX),
    (epic_boons.BoonOfRevelry, CON),
    (epic_boons.BoonOfTheFuriousStorm, STR),
    # "Increase your Strength or Constitution score"
    (epic_boons.BoonOfDesperateResilience, DEX),
    # "Increase your Charisma score"
    (epic_boons.BoonOfTerror, WIS),
    # "Increase your Constitution, Wisdom, or Charisma score"
    (epic_boons.BoonOfTheBrightSun, INT),
]


@pytest.mark.parametrize(
    "boon_class,ability",
    EPIC_BOONS,
    ids=[f"{c.__name__}_{a.name}" for c, a in EPIC_BOONS],
)
class TestEpicBoonShape:
    def test_can_raise_an_ability_past_20(self, make_sources, boon_class, ability):
        sources = make_sources(**{ability.name.lower(): 20})
        sources.add_effect(boon_class(ability))
        assert Character(sources).get_ability_score(ability) == 21

    def test_capped_at_30(self, make_sources, boon_class, ability):
        sources = make_sources(**{ability.name.lower(): 30})
        sources.add_effect(boon_class(ability))
        assert Character(sources).get_ability_score(ability) == 30


@pytest.mark.parametrize(
    "boon_class,ability",
    RESTRICTED_EPIC_BOONS,
    ids=[c.__name__ for c, _ in RESTRICTED_EPIC_BOONS],
)
def test_epic_boon_rejects_ability_not_on_its_list(boon_class, ability):
    with pytest.raises(ValueError):
        boon_class(ability)


class TestEpicBoonBenefits:
    def test_boon_of_speed_adds_30_feet(self, make_sources):
        sources = make_sources()
        sources.add_effect(epic_boons.BoonOfSpeed(DEX))
        assert Character(sources).calculate_speed() == 60

    def test_boon_of_fortitude_adds_40_hit_points(self, make_sources):
        # Ability increase goes to STR so CON (and per-level HP) is unchanged.
        without = Character(make_sources()).calculate_hit_points()
        sources = make_sources()
        sources.add_effect(epic_boons.BoonOfFortitude(STR))
        assert Character(sources).calculate_hit_points() == without + 40

    def test_boon_of_truesight_grants_60_feet(self, make_sources):
        sources = make_sources()
        sources.add_effect(epic_boons.BoonOfTruesight(WIS))
        assert Character(sources).get_sense_range(Sense.TRUESIGHT) == 60

    def test_boon_of_skill_grants_every_skill_and_one_expertise(self, make_sources):
        sources = make_sources()
        sources.add_effect(epic_boons.BoonOfSkill(DEX, Skill.STEALTH))
        character = Character(sources)
        assert all(character.is_proficient_in_skill(skill) for skill in Skill)
        assert character.has_expertise_in_skill(Skill.STEALTH)
        assert not character.has_expertise_in_skill(Skill.ARCANA)

    def test_boon_of_energy_resistance_grants_both_chosen_types(self, make_sources):
        sources = make_sources()
        sources.add_effect(
            epic_boons.BoonOfEnergyResistance(CON, [DamageType.FIRE, DamageType.COLD])
        )
        character = Character(sources)
        assert character.is_resistant_to_damage(DamageType.FIRE)
        assert character.is_resistant_to_damage(DamageType.COLD)
        assert not character.is_resistant_to_damage(DamageType.ACID)

    @pytest.mark.parametrize(
        "damage_types",
        [
            [DamageType.FIRE],
            [DamageType.FIRE, DamageType.FIRE],
            [DamageType.FIRE, DamageType.SLASHING],
        ],
        ids=["one_type", "duplicate", "not_on_list"],
    )
    def test_boon_of_energy_resistance_rejects_invalid_choices(self, damage_types):
        with pytest.raises(ValueError):
            epic_boons.BoonOfEnergyResistance(CON, damage_types)

    def test_boon_of_energy_resistance_dc_is_8_plus_con_mod_plus_proficiency(
        self, make_character
    ):
        # CON 18 -> +4, level 19 -> proficiency bonus +6.
        character = make_character(constitution=18, levels={CharacterClass.FIGHTER: 19})
        boon = epic_boons.BoonOfEnergyResistance(
            CON, [DamageType.FIRE, DamageType.COLD]
        )
        assert boon.calculate_dc(character) == 8 + 4 + 6

    def test_boon_of_magic_school_mastery_is_repeatable(self):
        assert epic_boons.BoonOfMagicSchoolMastery.repeatable

    def test_boon_of_poison_mastery_grants_poison_immunities(self, make_sources):
        # "You have Immunity to Poison damage and the Poisoned condition."
        sources = make_sources()
        sources.add_effect(epic_boons.BoonOfPoisonMastery(DEX))
        character = Character(sources)
        assert character.is_immune_to_damage(DamageType.POISON)
        assert character.is_immune_to_condition(Condition.POISONED)
        assert not character.is_immune_to_condition(Condition.FRIGHTENED)

    def test_boon_of_terror_grants_fearless_and_intimidation_expertise(
        self, make_sources
    ):
        # "Immunity to the Frightened condition" + "Proficiency in the
        # Intimidation skill ... You also gain Expertise in Intimidation."
        sources = make_sources()
        sources.add_effect(epic_boons.BoonOfTerror(CHA))
        character = Character(sources)
        assert character.is_immune_to_condition(Condition.FRIGHTENED)
        assert character.is_proficient_in_skill(Skill.INTIMIDATION)
        assert character.has_expertise_in_skill(Skill.INTIMIDATION)

    def test_boon_of_terror_keeps_expertise_if_already_proficient(self, make_sources):
        # "...if you don't already have it": an existing proficiency is fine.
        sources = make_sources()
        sources.add_effect(SkillProficiency([Skill.INTIMIDATION]))
        sources.add_effect(epic_boons.BoonOfTerror(CHA))
        assert Character(sources).has_expertise_in_skill(Skill.INTIMIDATION)

    def test_boon_of_terror_dc_is_8_plus_cha_mod_plus_proficiency(self, make_character):
        # CHA 20 -> +5, level 19 -> proficiency bonus +6.
        character = make_character(charisma=20, levels={CharacterClass.FIGHTER: 19})
        assert epic_boons.BoonOfTerror(CHA).calculate_dc(character) == 8 + 5 + 6

    def test_boon_of_the_furious_storm_resists_lightning_and_thunder(
        self, make_sources
    ):
        # "Resistance to Lightning and Thunder damage." The Immunity applies
        # only while Bloodied, so it isn't a standing immunity.
        sources = make_sources()
        sources.add_effect(epic_boons.BoonOfTheFuriousStorm(INT))
        character = Character(sources)
        assert character.is_resistant_to_damage(DamageType.LIGHTNING)
        assert character.is_resistant_to_damage(DamageType.THUNDER)
        assert not character.is_immune_to_damage(DamageType.LIGHTNING)

    def test_boon_of_the_soul_drinker_resists_cold_and_necrotic(self, make_sources):
        sources = make_sources()
        sources.add_effect(epic_boons.BoonOfTheSoulDrinker(STR))
        character = Character(sources)
        assert character.is_resistant_to_damage(DamageType.COLD)
        assert character.is_resistant_to_damage(DamageType.NECROTIC)
        assert not character.is_resistant_to_damage(DamageType.FIRE)

    def test_boon_of_desperate_resilience_has_no_standing_resistance(
        self, make_sources
    ):
        # Its Resistance applies only "While you are Bloodied".
        sources = make_sources()
        sources.add_effect(epic_boons.BoonOfDesperateResilience(CON))
        assert not Character(sources).is_resistant_to_damage(DamageType.FIRE)

    @pytest.mark.parametrize(
        "spell",
        [Spells.Maze, Spells.Fireball],
        ids=["dragonmark_table", "sorcerer_level_3"],
    )
    def test_boon_of_siberys_accepts_table_or_sorcerer_spell(self, make_sources, spell):
        sources = make_sources(constitution=20)
        boon = epic_boons.BoonOfSiberys(CON, spell, INT)
        sources.add_effect(boon)
        assert Character(sources).get_ability_score(CON) == 21
        assert boon.spell is spell

    @pytest.mark.parametrize(
        "spell,spellcasting_ability",
        [(Spells.Wish, INT), (Spells.CureWounds, INT), (Spells.Maze, STR)],
        ids=["sorcerer_level_9", "not_sorcerer", "physical_ability"],
    )
    def test_boon_of_siberys_rejects_invalid_choices(self, spell, spellcasting_ability):
        with pytest.raises(ValueError):
            epic_boons.BoonOfSiberys(CON, spell, spellcasting_ability)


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


class TestOtherworldlyFamiliar:
    def test_resistance_belongs_to_the_familiar_not_the_character(self, make_sources):
        sources = make_sources()
        sources.add_effect(
            general_feats.OtherworldlyFamiliar(4, STR, DamageType.RADIANT)
        )
        assert not Character(sources).is_resistant_to_damage(DamageType.RADIANT)

    def test_rejects_damage_type_not_on_its_list(self):
        with pytest.raises(ValueError):
            general_feats.OtherworldlyFamiliar(4, STR, DamageType.FIRE)


class TestSpellSubterfuge:
    def test_uses_equal_the_increased_ability_modifier(self, make_character):
        # CHA 18 -> +4.
        character = make_character(charisma=18, levels={CharacterClass.WIZARD: 4})
        feat = general_feats.SpellSubterfuge(character_level=4, ability=CHA)
        assert feat.number_of_uses(character) == 4


class TestShiftingCombatant:
    def test_dc_uses_the_ability_increased_by_the_feat(self, make_character):
        # DEX 16 -> +3, level 5 -> proficiency bonus +3.
        character = make_character(dexterity=16, levels={CharacterClass.FIGHTER: 5})
        feat = general_feats.ShiftingCombatant(character_level=4, ability=DEX)
        assert feat.calculate_dc(character) == 8 + 3 + 3


class TestArcaneWarrior:
    def test_rejects_the_same_cantrip_twice(self):
        with pytest.raises(ValueError):
            fighting_styles.ArcaneWarrior(Spells.RayOfFrost, Spells.RayOfFrost, INT)

    def test_rejects_physical_spellcasting_ability(self):
        with pytest.raises(ValueError):
            fighting_styles.ArcaneWarrior(Spells.MageHand, Spells.RayOfFrost, STR)


class TestRegainedOn:
    @pytest.mark.parametrize(
        "feat",
        [
            origin_feats.TirelessReveler(),
            origin_feats.VampireHunter(),
            epic_boons.BoonOfFate(STR),
            epic_boons.BoonOfEruptingSpellpower(INT),
            epic_boons.BoonOfTerror(CHA),
            epic_boons.BoonOfTheSoulDrinker(STR),
            epic_boons.BoonOfSiberys(STR, Spells.Maze, WIS),
        ],
        ids=lambda feat: feat.name,
    )
    def test_short_or_long_rest_feats_refill_on_a_short_rest(
        self, make_character, feat
    ):
        assert feat.regained_on(make_character()) == RegainedOn.SHORT_OR_LONG_REST

    @pytest.mark.parametrize(
        "feat",
        [
            origin_feats.ArcaneInfiltrator(INT),
            origin_feats.PortalJumper(DamageType.RADIANT),
            general_feats.DivinationAdept(4, WIS),
            epic_boons.BoonOfExquisiteRadiance(STR),
            epic_boons.BoonOfFluidForms(WIS),
            epic_boons.BoonOfRevelry(CHA),
        ],
        ids=lambda feat: feat.name,
    )
    def test_long_rest_feats_refill_on_a_long_rest(self, make_character, feat):
        assert feat.regained_on(make_character()) == RegainedOn.LONG_REST

    def test_feat_without_uses_has_nothing_to_regain(self, make_character):
        assert origin_feats.ArcaneEloquence(CHA).regained_on(make_character()) is None

    @pytest.mark.parametrize(
        "cadence,label",
        [
            (RegainedOn.LONG_REST, "long rest"),
            (RegainedOn.SHORT_REST, "short rest"),
            (RegainedOn.SHORT_OR_LONG_REST, "short or long rest"),
            (RegainedOn.INITIATIVE_ROLL, "initiative roll"),
        ],
    )
    def test_the_card_text_comes_from_the_cadence(self, cadence, label):
        assert FeatureUses(1, regain_all=cadence).regain_all_on == label

    def test_a_partial_regain_reads_as_count_and_text(self):
        uses = FeatureUses(
            2, regain_all=RegainedOn.LONG_REST, regain_some=(1, RegainedOn.SHORT_REST)
        )
        assert uses.regain_x_on == (1, "short rest")

    def test_a_cadence_label_overrides_the_card_text_only(self):
        uses = FeatureUses(
            1, regain_all=RegainedOn.LONG_REST, cadence_label="1d4 long rests"
        )
        assert (uses.regain_all, uses.regain_all_on) == (
            RegainedOn.LONG_REST,
            "1d4 long rests",
        )

    def test_a_cadence_must_be_a_regained_on(self):
        with pytest.raises(TypeError):
            FeatureUses(1, regain_all="long rest")  # type: ignore[arg-type]

    def test_other_needs_a_label(self):
        with pytest.raises(ValueError):
            FeatureUses(1, regain_all=RegainedOn.OTHER)


class TestSpeedy:
    def test_speed_and_ability_increase(self, make_sources):
        # "Increase your Dexterity or Constitution score by 1... Your Speed
        # increases by 10 feet."
        sources = make_sources(dexterity=14)
        sources.add_effect(
            general_feats.Speedy(character_level=4, ability=Ability.DEXTERITY)
        )
        character = Character(sources)
        assert character.calculate_speed() == 40
        assert character.get_ability_score(Ability.DEXTERITY) == 15
