"""Epic boons (content/feats/epic_boons.py).

Expected values come from the 2024 PHB and Arcana Unleashed 2026: "+1 to
<ability>, to a maximum of 30" - the one increase allowed past 20. Boon of
Speed +30 ft, Boon of Fortitude +40 Hit Point maximum, Boon of Truesight
60 ft Truesight, Boon of Energy Resistance two different listed damage types,
Boon of Skill proficiency in every skill plus Expertise in one."""

import pytest
from content.feats import epic_boons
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
