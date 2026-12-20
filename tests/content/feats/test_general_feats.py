"""General feats (content/feats/general_feats.py), Ability Score Improvement
among them.

Expected values come from the 2024 PHB feat text:
- Ability Score Improvement: +2 to one score or +1 to two, "can't increase
  above 20".
- Half-feats ("Actor", "Durable", ...): "+1 to <ability>, to a maximum of
  20", Level 4+ prerequisite.
- Resilient: +1 to the chosen ability and its saving throw proficiency."""

import pytest
from content.feats import general_feats
from rules.abilities import Ability, Skill
from engine.character.character import Character
from engine.features.improvements import SkillProficiency
from rules.classes import CharacterClass
from rules.damage import DamageType
from rules.creatures import Sense

STR, DEX, CON, WIS, CHA = (
    Ability.STRENGTH,
    Ability.DEXTERITY,
    Ability.CONSTITUTION,
    Ability.WISDOM,
    Ability.CHARISMA,
)


class TestAbilityScoreImprovement:
    def test_plus_two_to_one(self, make_sources):
        sources = make_sources(strength=16)
        sources.add_effect(general_feats.AbilityScoreImprovement([(STR, 2)]))
        character = Character(sources)
        assert character.get_ability_score(STR) == 18

    def test_plus_one_to_two(self, make_sources):
        sources = make_sources(strength=15, constitution=13)
        sources.add_effect(general_feats.AbilityScoreImprovement([(STR, 1), (CON, 1)]))
        character = Character(sources)
        assert character.get_ability_score(STR) == 16
        assert character.get_ability_score(CON) == 14

    def test_capped_at_20(self, make_sources):
        sources = make_sources(strength=19)
        sources.add_effect(general_feats.AbilityScoreImprovement([(STR, 2)]))
        character = Character(sources)
        assert character.get_ability_score(STR) == 20

    def test_no_effect_at_20(self, make_sources):
        sources = make_sources(strength=20)
        sources.add_effect(general_feats.AbilityScoreImprovement([(STR, 2)]))
        character = Character(sources)
        assert character.get_ability_score(STR) == 20

    def test_does_not_lower_score_already_above_20(self, make_sources):
        sources = make_sources(strength=22)
        sources.add_effect(general_feats.AbilityScoreImprovement([(STR, 2)]))
        character = Character(sources)
        assert character.get_ability_score(STR) == 22

    @pytest.mark.parametrize(
        "bonuses",
        [
            [(STR, 3)],
            [(STR, 1)],
            [(STR, 3), (DEX, -1)],
            [(STR, 1), (DEX, 1), (CON, 1)],
        ],
        ids=["plus3", "only1", "negative", "three_abilities"],
    )
    def test_invalid_choices_rejected(self, bonuses):
        with pytest.raises(ValueError):
            general_feats.AbilityScoreImprovement(bonuses)


class TestHalfFeat:
    def test_plus_one(self, make_sources):
        sources = make_sources(charisma=15)
        sources.add_effect(general_feats.Actor(character_level=4, ability=CHA))
        character = Character(sources)
        assert character.get_ability_score(CHA) == 16

    def test_capped_at_20(self, make_sources):
        sources = make_sources(charisma=20)
        sources.add_effect(general_feats.Actor(character_level=4, ability=CHA))
        character = Character(sources)
        assert character.get_ability_score(CHA) == 20

    def test_level_prerequisite(self):
        with pytest.raises(ValueError):
            general_feats.Actor(character_level=3, ability=CHA)

    def test_wrong_ability_rejected(self):
        with pytest.raises(ValueError):
            general_feats.Actor(character_level=4, ability=STR)


STR, DEX, CON, INT, WIS, CHA = (
    Ability.STRENGTH,
    Ability.DEXTERITY,
    Ability.CONSTITUTION,
    Ability.INTELLIGENCE,
    Ability.WISDOM,
    Ability.CHARISMA,
)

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
