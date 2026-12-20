"""
character_content/species/ (species_builder.py, each species/*.py builder, and the
character_content/features/species_features/*.py feature classes they assemble).

Expected values come from the species rules text reproduced in
character_content/species/species.txt (2024 Player's Handbook for the "common"
species, Eberron: Heroes of Eberron for Changeling/Kalashtar/Khoravar/Shifter/
Warforged, Ravenloft: The Horrors Within for Dhampir/Hexblood/Lupin/Reborn, and
the "WARCRAFT SPECIES (World of Warcraft)" section for Dracthyr, Draenei, Dwarf
(Warcraft), Earthen, Elf (Warcraft), Forsaken, Gnome (Warcraft), Mechagnome,
Goblin, Haranir, Human (Warcraft), Orc (Warcraft), Pandaren, Tauren, Troll,
Vulpera and Worgen), never from running the engine and copying its output.

Key 2014-vs-2024 note: the 2014 PHB granted ability score increases per species
(e.g. Dwarf +2 Constitution, Hill Dwarf +1 Wisdom). The 2024 PHB moved all
ability score increases to Background instead, so a 2024-style species must
never touch ability scores. Every builder here is written to the 2024 rule
(confirmed by grep: no Species file references AbilityScoreBonus);
TestSpeciesNeverChangeAbilityScores asserts that directly.
"""

import importlib
import inspect
import re
from collections.abc import Callable
from dataclasses import dataclass, field

from rules.dice import Dice
import pytest

from engine.character.character import Character

from character_content.features.character_feats import origin_feats
from character_content.features.species_features import (
    aasimar_features,
    changeling_features,
    dhampir_features,
    dragonborn_features,
    dwarf_features,
    elf_features,
    gnome_features,
    goliath_features,
    hexblood_features,
    human_features,
    kalashtar_features,
    reborn_features,
    shifter_features,
    tiefling_features,
    war_forged_features,
)
from character_content.species.aasimar import AasimarSpeciesBuilder
from character_content.species.changeling import ChangelingSpeciesBuilder
from character_content.species.dhampir import DhampirSpeciesBuilder
from character_content.species.dragonborn import DragonbornSpeciesBuilder
from character_content.species.dwarf import DwarfSpeciesBuilder
from character_content.species.elf import ElfSpeciesBuilder, ElvenLineage
from character_content.species.gnome import (
    ForestGnomeSpeciesBuilder,
    RockGnomeSpeciesBuilder,
)
from character_content.species.goliath import GoliathSpeciesBuilder
from character_content.species.halfling import HalflingSpeciesBuilder
from character_content.species.hexblood import HexbloodSpeciesBuilder
from character_content.species.human import HumanSpeciesBuilder
from character_content.species.kalashtar import KalashtarSpeciesBuilder
from character_content.species.khoravar import KhoravarSpeciesBuilder
from character_content.species.lupin import LupinSpeciesBuilder
from character_content.species.orc import OrcSpeciesBuilder
from character_content.species.reborn import RebornSpeciesBuilder
from character_content.species.shifter import ShifterSpeciesBuilder
from character_content.species.species_builder import SpeciesBuilder
from character_content.species.tiefling import FiendishLineage, TieflingSpeciesBuilder
from character_content.species.warforged import WarforgedSpeciesBuilder
from rules.abilities import Ability, Skill
from rules.armor import ArmorType
from rules.classes import CharacterClass
from rules.creatures import CreatureSize, Sense
from rules.damage import DamageType
from rules.sourcebooks import Sourcebook
from tests._grants import grant
from engine.character.ability_scores import AbilityScores
from engine.character.character_sources import CharacterSources
from engine.character.class_levels import ClassLevels
from engine.features.feature import Feature, RegainedOn
from combat_effects.gates import CreatureType
from engine.features.improvements import GrantArmorTraining
from character_content.items import armor
from character_content.spells import spell_classes as Spells
from character_content.tool_proficiencies import proficiencies as Tools
from character_content.features.species_features import (
    dracthyr_features,
    earthen_features,
    forsaken_features,
)
from character_content.features.species_features.draenei_features import DraeneiLineage
from character_content.features.species_features.elf_warcraft_features import (
    AzerothElvenLineage,
)
from character_content.species.dracthyr import DracthyrSpeciesBuilder
from character_content.species.draenei import DraeneiSpeciesBuilder
from character_content.species.dwarf_warcraft import DwarfWarcraftSpeciesBuilder
from character_content.species.earthen import EarthenSpeciesBuilder
from character_content.species.elf_warcraft import ElfWarcraftSpeciesBuilder
from character_content.species.forsaken import ForsakenSpeciesBuilder
from character_content.species.gnome_warcraft import (
    GnomeWarcraftSpeciesBuilder,
    MechagnomeSpeciesBuilder,
)
from character_content.species.goblin import GoblinSpeciesBuilder
from character_content.species.haranir import HaranirSpeciesBuilder
from character_content.species.human_warcraft import HumanWarcraftSpeciesBuilder
from character_content.species.orc_warcraft import OrcWarcraftSpeciesBuilder
from character_content.species.pandaren import PandarenSpeciesBuilder
from character_content.species.tauren import TaurenLineage, TaurenSpeciesBuilder
from character_content.species.troll import TrollLineage, TrollSpeciesBuilder
from character_content.species.vulpera import VulperaSpeciesBuilder
from character_content.species.worgen import WorgenSpeciesBuilder
from tests._paths import REPO_ROOT


def bug(reason):
    return pytest.mark.xfail(strict=True, reason=f"BUG: {reason}")


def spell_names(data) -> list[str]:
    return [s.name for s in data.spells]


def species_character(
    builder: SpeciesBuilder,
    level: int = 1,
    spell_casting_ability: Ability = Ability.INTELLIGENCE,
) -> Character:
    """A level `level` character with only `builder`'s species granted.
    `spell_casting_ability` is for the species spells whose ability the
    builder doesn't choose itself (Elf, Tiefling)."""
    sources = CharacterSources(
        class_levels=ClassLevels(level_per_class={CharacterClass.WIZARD: level})
    )
    return Character(builder.build(sources, spell_casting_ability))


# ── Speed & size (fixed-size species) ───────────────────────────────────────


FIXED_SIZE_SPECIES = [
    pytest.param(
        lambda: species_character(DwarfSpeciesBuilder()),
        30,
        CreatureSize.MEDIUM,
        id="dwarf",
    ),
    pytest.param(
        lambda: species_character(HalflingSpeciesBuilder()),
        30,
        CreatureSize.SMALL,
        id="halfling",
    ),
    pytest.param(
        lambda: species_character(OrcSpeciesBuilder()),
        30,
        CreatureSize.MEDIUM,
        id="orc",
    ),
    pytest.param(
        lambda: species_character(
            GoliathSpeciesBuilder(goliath_features.GiantAncestryType.HILL_GIANT)
        ),
        35,
        CreatureSize.MEDIUM,
        id="goliath",
    ),
    pytest.param(
        lambda: species_character(KalashtarSpeciesBuilder()),
        30,
        CreatureSize.MEDIUM,
        id="kalashtar",
    ),
    pytest.param(
        lambda: species_character(
            DragonbornSpeciesBuilder(dragonborn_features.DragonColor.RED)
        ),
        30,
        CreatureSize.MEDIUM,
        id="dragonborn",
    ),
    pytest.param(
        lambda: species_character(ForestGnomeSpeciesBuilder(Ability.INTELLIGENCE)),
        30,
        CreatureSize.SMALL,
        id="forest_gnome",
    ),
    pytest.param(
        lambda: species_character(RockGnomeSpeciesBuilder()),
        30,
        CreatureSize.SMALL,
        id="rock_gnome",
    ),
]


class TestFixedSpeedAndSize:
    @pytest.mark.parametrize("build, expected_speed, expected_size", FIXED_SIZE_SPECIES)
    def test_speed_and_size(self, build, expected_speed, expected_size):
        data = build()
        assert data.base_speed == expected_speed
        assert data.size == expected_size


class TestChoosableSizeSpecies:
    """PHB 2024 / Heroes of Eberron / Ravenloft: several species let the player
    choose Medium or Small. The builder must faithfully reflect whichever size
    is passed in, not silently default to one."""

    @pytest.mark.parametrize("size", [CreatureSize.SMALL, CreatureSize.MEDIUM])
    def test_changeling_size_choice(self, size):
        data = species_character(
            ChangelingSpeciesBuilder(
                size=size, instinct_skills=[Skill.DECEPTION, Skill.INSIGHT]
            )
        )
        assert data.size == size
        assert data.base_speed == 30

    @pytest.mark.parametrize("size", [CreatureSize.SMALL, CreatureSize.MEDIUM])
    def test_khoravar_size_choice(self, size):
        data = species_character(
            KhoravarSpeciesBuilder(
                size=size,
                skill_versatility=Skill.PERSUASION,
                spell_casting_ability=Ability.CHARISMA,
            )
        )
        assert data.size == size
        assert data.base_speed == 30

    @pytest.mark.parametrize("size", [CreatureSize.SMALL, CreatureSize.MEDIUM])
    def test_shifter_size_choice(self, size):
        data = species_character(
            ShifterSpeciesBuilder(
                skill=Skill.ATHLETICS,
                size=size,
                shifter_form=shifter_features.ShiftForm.SWIFTSTRIDE,
            )
        )
        assert data.size == size
        assert data.base_speed == 30

    @pytest.mark.parametrize("size", [CreatureSize.SMALL, CreatureSize.MEDIUM])
    def test_lupin_size_choice(self, size):
        data = species_character(
            LupinSpeciesBuilder(size=size, werewolf_instincts_skill=Skill.PERCEPTION)
        )
        assert data.size == size
        assert data.base_speed == 30

    @pytest.mark.parametrize("size", [CreatureSize.SMALL, CreatureSize.MEDIUM])
    def test_dhampir_size_choice_does_not_affect_speed(self, size):
        # Dhampir speed is a fixed 35 ft regardless of size (Ravenloft: The
        # Horrors Within), unlike most other species where speed never varies
        # with the size choice either.
        data = species_character(DhampirSpeciesBuilder(size=size))
        assert data.size == size
        assert data.base_speed == 35

    @pytest.mark.parametrize("size", [CreatureSize.SMALL, CreatureSize.MEDIUM])
    def test_hexblood_size_choice(self, size):
        data = species_character(
            HexbloodSpeciesBuilder(size=size, spell_casting_ability=Ability.WISDOM)
        )
        assert data.size == size
        assert data.base_speed == 30

    @pytest.mark.parametrize("size", [CreatureSize.SMALL, CreatureSize.MEDIUM])
    def test_reborn_size_choice(self, size):
        data = species_character(
            RebornSpeciesBuilder(
                size=size,
                knowledge_skill=Skill.HISTORY,
                strange_endurance=DamageType.COLD,
            )
        )
        assert data.size == size
        assert data.base_speed == 30


# ── Darkvision ranges ────────────────────────────────────────────────────────


class TestDarkvision:
    def test_dwarf_darkvision_120(self, make_sources):
        sources = make_sources()
        sources.add_effect(dwarf_features.Darkvision())
        character = Character(sources)
        assert character.get_sense_range(Sense.DARKVISION) == 120

    def test_orc_darkvision_120(self, make_sources):
        from character_content.features.species_features import orc_features

        sources = make_sources()
        sources.add_effect(orc_features.Darkvision())
        character = Character(sources)
        assert character.get_sense_range(Sense.DARKVISION) == 120

    def test_gnome_darkvision_60(self, make_sources):
        sources = make_sources()
        sources.add_effect(gnome_features.Darkvision())
        character = Character(sources)
        assert character.get_sense_range(Sense.DARKVISION) == 60

    def test_aasimar_darkvision_60(self, make_sources):
        sources = make_sources()
        sources.add_effect(aasimar_features.Darkvision())
        character = Character(sources)
        assert character.get_sense_range(Sense.DARKVISION) == 60

    def test_tiefling_darkvision_60(self, make_sources):
        sources = make_sources()
        sources.add_effect(tiefling_features.Darkvision(60))
        character = Character(sources)
        assert character.get_sense_range(Sense.DARKVISION) == 60

    def test_dhampir_darkvision_60(self, make_sources):
        sources = make_sources()
        sources.add_effect(dhampir_features.Darkvision())
        character = Character(sources)
        assert character.get_sense_range(Sense.DARKVISION) == 60

    def test_hexblood_darkvision_60(self, make_sources):
        sources = make_sources()
        sources.add_effect(hexblood_features.Darkvision())
        character = Character(sources)
        assert character.get_sense_range(Sense.DARKVISION) == 60


# ── Elf lineages: darkvision, cantrip, and level-gated spells ───────────────


ELF_LINEAGES = [
    pytest.param(
        ElvenLineage.DROW,
        120,
        "Dancing Lights",
        "Faerie Fire",
        "Darkness",
        id="drow",
    ),
    pytest.param(
        ElvenLineage.HIGH_ELF,
        60,
        "Prestidigitation",
        "Detect Magic",
        "Misty Step",
        id="high_elf",
    ),
    pytest.param(
        ElvenLineage.WOOD_ELF,
        60,
        "Druidcraft",
        "Longstrider",
        "Pass without Trace",
        id="wood_elf",
    ),
    pytest.param(
        ElvenLineage.LORWYN_ELF,
        60,
        "Thorn Whip",
        "Command",
        "Silence",
        id="lorwyn_elf",
    ),
    pytest.param(
        ElvenLineage.SHADOWMOOR_ELF,
        120,
        "Starry Wisp",
        "Heroism",
        "Gentle Repose",
        id="shadowmoor_elf",
    ),
]


class TestElfLineages:
    @pytest.mark.parametrize(
        "lineage, expected_darkvision, cantrip, level3_spell, level5_spell",
        ELF_LINEAGES,
    )
    def test_level_1_has_only_cantrip_and_correct_darkvision(
        self, lineage, expected_darkvision, cantrip, level3_spell, level5_spell
    ):
        data = species_character(ElfSpeciesBuilder(lineage, Skill.PERCEPTION), level=1)

        assert data.base_speed == (35 if lineage == ElvenLineage.WOOD_ELF else 30)
        assert cantrip in spell_names(data)
        assert level3_spell not in spell_names(data)
        assert level5_spell not in spell_names(data)

        dv_features = [
            f for f in data.features if isinstance(f, elf_features.Darkvision)
        ]
        assert len(dv_features) == 1
        assert dv_features[0].distance == expected_darkvision

    @pytest.mark.parametrize(
        "lineage, expected_darkvision, cantrip, level3_spell, level5_spell",
        ELF_LINEAGES,
    )
    def test_level_3_adds_level_3_spell_only(
        self, lineage, expected_darkvision, cantrip, level3_spell, level5_spell
    ):
        data = species_character(ElfSpeciesBuilder(lineage, Skill.PERCEPTION), level=3)
        assert level3_spell in spell_names(data)
        assert level5_spell not in spell_names(data)

    @pytest.mark.parametrize(
        "lineage, expected_darkvision, cantrip, level3_spell, level5_spell",
        ELF_LINEAGES,
    )
    def test_level_5_adds_both_spells(
        self, lineage, expected_darkvision, cantrip, level3_spell, level5_spell
    ):
        data = species_character(ElfSpeciesBuilder(lineage, Skill.PERCEPTION), level=5)
        assert level3_spell in spell_names(data)
        assert level5_spell in spell_names(data)


# ── Tiefling fiendish legacies: resistance, cantrip, and level-gated spells ─


TIEFLING_LEGACIES = [
    pytest.param(
        FiendishLineage.ABYSSAL,
        DamageType.POISON,
        "Poison Spray",
        "Ray of Sickness",
        "Hold Person",
        id="abyssal",
    ),
    pytest.param(
        FiendishLineage.CHTHONIC,
        DamageType.NECROTIC,
        "Chill Touch",
        "False Life",
        "Ray of Enfeeblement",
        id="chthonic",
    ),
    pytest.param(
        FiendishLineage.Infernal,
        DamageType.FIRE,
        "Fire Bolt",
        "Hellish Rebuke",
        "Darkness",
        id="infernal",
    ),
]


class TestTieflingLegacies:
    @pytest.mark.parametrize(
        "lineage, resistance, cantrip, level3_spell, level5_spell", TIEFLING_LEGACIES
    )
    def test_level_1_grants_resistance_and_cantrips(
        self, make_sources, lineage, resistance, cantrip, level3_spell, level5_spell
    ):
        data = species_character(
            TieflingSpeciesBuilder(lineage),
            level=1,
            spell_casting_ability=Ability.CHARISMA,
        )

        assert cantrip in spell_names(data)
        assert "Thaumaturgy" in spell_names(data)
        assert level3_spell not in spell_names(data)
        assert level5_spell not in spell_names(data)

        sources = make_sources()
        for feature in data.features:
            sources.add_effect(feature)
        character = Character(sources)
        assert character.is_resistant_to_damage(resistance)

    @pytest.mark.parametrize(
        "lineage, resistance, cantrip, level3_spell, level5_spell", TIEFLING_LEGACIES
    )
    def test_level_5_grants_both_spells(
        self, lineage, resistance, cantrip, level3_spell, level5_spell
    ):
        data = species_character(
            TieflingSpeciesBuilder(lineage),
            level=5,
            spell_casting_ability=Ability.CHARISMA,
        )
        assert level3_spell in spell_names(data)
        assert level5_spell in spell_names(data)


# ── Dragonborn: ancestry -> damage type, and breath weapon scaling ─────────


DRACONIC_ANCESTRY_TABLE = [
    (dragonborn_features.DragonColor.BLACK, DamageType.ACID),
    (dragonborn_features.DragonColor.BLUE, DamageType.LIGHTNING),
    (dragonborn_features.DragonColor.BRASS, DamageType.FIRE),
    (dragonborn_features.DragonColor.BRONZE, DamageType.LIGHTNING),
    (dragonborn_features.DragonColor.COPPER, DamageType.ACID),
    (dragonborn_features.DragonColor.GOLD, DamageType.FIRE),
    (dragonborn_features.DragonColor.GREEN, DamageType.POISON),
    (dragonborn_features.DragonColor.RED, DamageType.FIRE),
    (dragonborn_features.DragonColor.SILVER, DamageType.COLD),
    (dragonborn_features.DragonColor.WHITE, DamageType.COLD),
]


class TestDragonbornAncestry:
    @pytest.mark.parametrize(
        "color, expected_damage_type",
        DRACONIC_ANCESTRY_TABLE,
        ids=[c.value for c, _ in DRACONIC_ANCESTRY_TABLE],
    )
    def test_damage_resistance_matches_ancestor(
        self, make_sources, color, expected_damage_type
    ):
        sources = make_sources()
        sources.add_effect(dragonborn_features.DamageResistance(color))
        character = Character(sources)
        assert character.is_resistant_to_damage(expected_damage_type)
        for other_type in DamageType:
            if other_type != expected_damage_type:
                assert not character.is_resistant_to_damage(other_type)

    @pytest.mark.parametrize(
        "level, expected_dice",
        [
            (1, "1d10"),
            (4, "1d10"),
            (5, "2d10"),
            (10, "2d10"),
            (11, "3d10"),
            (16, "3d10"),
            (17, "4d10"),
            (20, "4d10"),
        ],
    )
    def test_breath_weapon_damage_scales_with_level(
        self, make_character, level, expected_dice
    ):
        character = make_character(levels={CharacterClass.FIGHTER: level})
        feature = dragonborn_features.BreathWeapon(dragonborn_features.DragonColor.RED)
        assert dragonborn_features.BREATH_WEAPON_DICE.at(character) == Dice.parse(
            expected_dice
        )
        assert feature.dice == [dragonborn_features.BREATH_WEAPON_DICE]


# ── Damage resistance mechanics (correct wiring) ────────────────────────────


class TestDamageResistanceMechanics:
    def test_aasimar_celestial_resistance(self, make_sources):
        sources = make_sources()
        sources.add_effect(aasimar_features.CelestialResistance())
        character = Character(sources)
        assert character.is_resistant_to_damage(DamageType.NECROTIC)
        assert character.is_resistant_to_damage(DamageType.RADIANT)

    def test_kalashtar_mental_discipline(self, make_sources):
        sources = make_sources()
        sources.add_effect(kalashtar_features.MentalDiscipline())
        character = Character(sources)
        assert character.is_resistant_to_damage(DamageType.PSYCHIC)

    def test_warforged_construct_resilience_and_armor_bonus(self, make_sources):
        sources = make_sources(dexterity=14)  # +2 modifier
        sources.add_effect(war_forged_features.ConstructResilience())
        sources.add_effect(war_forged_features.IntegratedProtection())
        character = Character(sources)
        assert character.is_resistant_to_damage(DamageType.POISON)
        # PHB base 10 + Dex 2 + Integrated Protection's flat +1.
        assert character.calculate_armor_class() == 13

    @pytest.mark.parametrize(
        "damage_type_text, expected",
        [
            ("Poison", DamageType.POISON),
            ("Necrotic", DamageType.NECROTIC),
            ("Fire", DamageType.FIRE),
        ],
    )
    def test_tiefling_fiendish_resistance(
        self, make_sources, damage_type_text, expected
    ):
        sources = make_sources()
        sources.add_effect(tiefling_features.FiendishResistance(damage_type_text))
        character = Character(sources)
        assert character.is_resistant_to_damage(expected)

    def test_dwarven_resilience_grants_poison_resistance(self, make_sources):
        sources = make_sources()
        sources.add_effect(dwarf_features.DwarvenResilience())
        character = Character(sources)
        assert character.is_resistant_to_damage(DamageType.POISON)

    def test_trace_of_undeath_grants_necrotic_resistance(self, make_sources):
        sources = make_sources()
        sources.add_effect(dhampir_features.TraceOfUndeath())
        character = Character(sources)
        assert character.is_resistant_to_damage(DamageType.NECROTIC)


# ── Gnomish Cunning: correct on its own, but never granted by either lineage ─


class TestGnomishCunning:
    def test_gnomish_cunning_feature_grants_advantage_on_mental_saves(
        self, make_sources
    ):
        sources = make_sources()
        sources.add_effect(gnome_features.GnomishCunning())
        character = Character(sources)
        assert character.has_advantage_in_saving_throw(Ability.INTELLIGENCE)
        assert character.has_advantage_in_saving_throw(Ability.WISDOM)
        assert character.has_advantage_in_saving_throw(Ability.CHARISMA)
        assert not character.has_advantage_in_saving_throw(Ability.STRENGTH)
        assert not character.has_advantage_in_saving_throw(Ability.DEXTERITY)
        assert not character.has_advantage_in_saving_throw(Ability.CONSTITUTION)

    def test_forest_gnome_species_grants_gnomish_cunning(self):
        data = species_character(ForestGnomeSpeciesBuilder(Ability.INTELLIGENCE))
        assert data.get_features_by_type(gnome_features.GnomishCunning)

    def test_rock_gnome_species_grants_gnomish_cunning(self):
        data = species_character(RockGnomeSpeciesBuilder())
        assert data.get_features_by_type(gnome_features.GnomishCunning)


# ── Granted spells missing from otherwise-implemented traits ────────────────


class TestGrantedSpellsAndCantrips:
    def test_forest_gnome_spells(self):
        data = species_character(ForestGnomeSpeciesBuilder(Ability.WISDOM))
        assert "Minor Illusion" in spell_names(data)
        assert "Speak with Animals" in spell_names(data)

    def test_rock_gnome_spells(self):
        data = species_character(RockGnomeSpeciesBuilder())
        assert "Mending" in spell_names(data)
        assert "Prestidigitation" in spell_names(data)

    def test_species_writes_into_an_existing_sheet(self):
        # Species grant straight into the character's sources - and a species
        # spell the class already granted (Rock Gnome Prestidigitation on a
        # Wizard) is listed from both sources rather than failing the build.

        sources = CharacterSources()
        grant(sources).add_cantrip(Spells.Prestidigitation, Ability.INTELLIGENCE)
        assert RockGnomeSpeciesBuilder().build(sources, Ability.INTELLIGENCE) is sources
        data = Character(sources)
        assert spell_names(data).count("Prestidigitation") == 2
        assert data.base_speed == gnome_features.SPEED
        # The same spell twice from one grant is an error, found on read.
        grant(sources).add_cantrip(Spells.Prestidigitation, Ability.INTELLIGENCE)
        with pytest.raises(ValueError, match="already added"):
            Character(sources).spells

    def test_aasimar_light_cantrip(self):
        data = species_character(
            AasimarSpeciesBuilder(), spell_casting_ability=Ability.CHARISMA
        )
        assert "Light" in spell_names(data)

    def test_khoravar_knows_friends_cantrip(self):
        data = species_character(
            KhoravarSpeciesBuilder(
                size=CreatureSize.MEDIUM,
                skill_versatility=Skill.PERSUASION,
                spell_casting_ability=Ability.CHARISMA,
            )
        )
        assert "Friends" in spell_names(data)

    def test_hexblood_knows_disguise_self_and_hex(self):
        data = species_character(
            HexbloodSpeciesBuilder(
                size=CreatureSize.MEDIUM, spell_casting_ability=Ability.WISDOM
            )
        )
        names = spell_names(data)
        assert "Disguise Self" in names
        assert "Hex" in names


# ── Reborn: skill choice and resistance choice both unimplemented ──────────


class TestReborn:
    def test_reborn_grants_a_skill_proficiency(self, make_sources):
        data = species_character(
            RebornSpeciesBuilder(
                size=CreatureSize.MEDIUM,
                knowledge_skill=Skill.HISTORY,
                strange_endurance=DamageType.COLD,
            )
        )
        sources = make_sources()
        for feature in data.features:
            sources.add_effect(feature)
        character = Character(sources)
        assert character.is_proficient_in_skill(Skill.HISTORY)

    def test_reborn_grants_one_of_the_strange_endurance_resistances(self, make_sources):
        data = species_character(
            RebornSpeciesBuilder(
                size=CreatureSize.MEDIUM,
                knowledge_skill=Skill.HISTORY,
                strange_endurance=DamageType.COLD,
            )
        )
        sources = make_sources()
        for feature in data.features:
            sources.add_effect(feature)
        character = Character(sources)
        assert any(
            character.is_resistant_to_damage(dt)
            for dt in (DamageType.COLD, DamageType.NECROTIC, DamageType.POISON)
        )

    def test_reborn_knowledge_skill_feature_works_in_isolation(self, make_sources):
        # The helper class itself is correct; only the builder's wiring is missing.
        sources = make_sources()
        sources.add_effect(reborn_features.RebornKnowledgeSkill(Skill.ARCANA))
        character = Character(sources)
        assert character.is_proficient_in_skill(Skill.ARCANA)


# ── Dwarven Toughness: +1 max HP per character level ────────────────────────


class TestDwarvenToughness:
    @pytest.mark.parametrize(
        "level, expected_bonus", [(1, 1), (5, 5), (11, 11), (20, 20)]
    )
    def test_hit_point_bonus_equals_character_level(
        self, make_sources, level, expected_bonus
    ):
        sources = make_sources(levels={CharacterClass.FIGHTER: level})
        without = Character(sources)
        sources.add_effect(dwarf_features.DwarvenToughness())
        character = Character(sources)
        bonus = character.calculate_hit_points() - without.calculate_hit_points()
        assert bonus == expected_bonus


# ── Granted proficiencies (choice-validated) ────────────────────────────────


class TestGrantedProficiencies:
    def test_human_skillful_grants_chosen_skill(self, make_sources):
        sources = make_sources()
        sources.add_effect(human_features.Skillful(Skill.STEALTH))
        character = Character(sources)
        assert character.is_proficient_in_skill(Skill.STEALTH)

    def test_elf_keen_senses_restricted_to_pool(self, make_sources):
        sources = make_sources()
        sources.add_effect(elf_features.KeenSenses(Skill.INSIGHT))
        character = Character(sources)
        assert character.is_proficient_in_skill(Skill.INSIGHT)
        with pytest.raises(ValueError):
            elf_features.KeenSenses(Skill.ATHLETICS)

    def test_changeling_instincts_requires_exactly_two_skills(self):
        with pytest.raises(ValueError):
            changeling_features.ChangelingInstincts([Skill.DECEPTION])

    def test_warforged_specialized_design_grants_chosen_skill(self, make_sources):
        sources = make_sources()
        sources.add_effect(war_forged_features.SpecializedDesign(Skill.PERCEPTION))
        character = Character(sources)
        assert character.is_proficient_in_skill(Skill.PERCEPTION)


# ── PowerfulBuild is displayed under the wrong trait name ───────────────────


class TestGoliathTraitNaming:
    def test_powerful_build_has_correct_name(self):
        feature = goliath_features.PowerfulBuild()
        assert feature.name == "Powerful Build"


# ── 2024 species never touch ability scores (2014 vs 2024 edition check) ───


class TestSpeciesNeverChangeAbilityScores:
    """2014 PHB Dwarf: +2 CON (+1 subrace ability). 2024 PHB Dwarf: no
    ability score change at all (ASI moved to Background). Every builder here
    targets 2024 rules, so applying a species' features must leave every
    ability score untouched."""

    def _dwarf_features(self):
        return species_character(DwarfSpeciesBuilder()).features

    def _human_features(self):
        return species_character(
            HumanSpeciesBuilder(
                origin_feat=origin_feats.Tough(), skill_proficiency=Skill.PERCEPTION
            )
        ).features

    def _elf_features(self):
        return species_character(
            ElfSpeciesBuilder(ElvenLineage.HIGH_ELF, Skill.PERCEPTION), level=5
        ).features

    @pytest.mark.parametrize(
        "features_factory_name", ["_dwarf_features", "_human_features", "_elf_features"]
    )
    def test_no_ability_score_change(self, make_sources, features_factory_name):
        sources = make_sources(
            strength=13,
            dexterity=13,
            constitution=13,
            intelligence=13,
            wisdom=13,
            charisma=13,
        )
        features = getattr(self, features_factory_name)()
        for feature in features:
            sources.add_effect(feature)
        character = Character(sources)
        for ability in Ability:
            assert character.get_ability_score(ability) == 13


class TestSpeciesChoiceValidation:
    def test_strange_endurance_rejects_non_listed_damage_type(self):
        # Strange Endurance: "one of ... Cold, Necrotic, or Poison."
        with pytest.raises(ValueError):
            reborn_features.StrangeEndurance(DamageType.FIRE)

    @pytest.mark.parametrize(
        "dt", [DamageType.COLD, DamageType.NECROTIC, DamageType.POISON]
    )
    def test_strange_endurance_grants_only_the_chosen_resistance(
        self, make_sources, dt
    ):
        sources = make_sources()
        sources.add_effect(reborn_features.StrangeEndurance(dt))
        options = {DamageType.COLD, DamageType.NECROTIC, DamageType.POISON}
        character = Character(sources)
        assert character.is_resistant_to_damage(dt)
        for other in options - {dt}:
            assert not character.is_resistant_to_damage(other)

    def test_hexblood_rejects_physical_spellcasting_ability(self):
        # Hex Magic: "Intelligence, Wisdom, or Charisma is your spellcasting ability"
        with pytest.raises(AssertionError):
            HexbloodSpeciesBuilder(
                size=CreatureSize.MEDIUM, spell_casting_ability=Ability.STRENGTH
            )

    def test_khoravar_rejects_physical_spellcasting_ability(self):
        # Fey Gift: "Intelligence, Wisdom, or Charisma is your spellcasting ability"
        with pytest.raises(AssertionError):
            KhoravarSpeciesBuilder(
                size=CreatureSize.MEDIUM,
                skill_versatility=Skill.PERSUASION,
                spell_casting_ability=Ability.DEXTERITY,
            )


# ── World of Warcraft species ───────────────────────────────────────────────
#
# Every expected value below is typed in from the "WARCRAFT SPECIES (World of
# Warcraft)" section of species.txt: each species' Traits block (Size, Speed,
# Darkvision, Resistances, proficiencies) and its lineage tables. Dwarf, Human
# and Orc (Warcraft) say they have the Player's Handbook traits.


def wow_sources(
    builder: SpeciesBuilder,
    level: int = 1,
    spell_casting_ability: Ability = Ability.INTELLIGENCE,
    levels: dict[CharacterClass, int] | None = None,
    strength: int = 10,
    dexterity: int = 10,
    constitution: int = 10,
    intelligence: int = 10,
    wisdom: int = 10,
    charisma: int = 10,
) -> CharacterSources:
    """Sources with ability scores and only `builder`'s species, at character
    level `level` (all Wizard) unless `levels` gives the class levels. Size
    and speed are left unset, so only the species can set them."""
    levels = levels or {CharacterClass.WIZARD: level}
    sources = CharacterSources(
        character_name="Test Character",
        class_levels=ClassLevels(
            base_class=next(iter(levels)),
            level_per_class=levels,
            first_subclass="Test Subclass",
        ),
        base_abilities=AbilityScores(
            strength, dexterity, constitution, intelligence, wisdom, charisma
        ),
    )
    return builder.build(sources, spell_casting_ability)


def wow_character(builder: SpeciesBuilder, level: int = 1, **kwargs) -> Character:
    return Character(wow_sources(builder, level, **kwargs))


def species_feature(character: Character, name: str) -> Feature:
    matches = [f for f in character.features if f.name == name]
    assert len(matches) == 1, f"expected one {name!r}, got {len(matches)}"
    return matches[0]


def known_spells(character: Character) -> set[str]:
    # Case-folded: species.txt writes "Pass Without Trace", the spell data
    # "Pass without Trace".
    return {name.casefold() for name in spell_names(character)}


@dataclass(frozen=True)
class WowSpecies:
    """One species (or lineage) as its rules text gives it. `darkvision` is
    None for a species without it; `spells` maps a character level to the
    spells first learned at that level."""

    build: Callable[[], SpeciesBuilder]
    size: CreatureSize
    speed: int
    darkvision: int | None
    resistances: frozenset[DamageType] = frozenset()
    skills: frozenset[Skill] = frozenset()
    spells: dict[int, tuple[str, ...]] = field(default_factory=dict)


MECHAGNOME_TOOLS = [Tools.ThievesTools(), Tools.SmithsTools()]

WOW_SPECIES: dict[str, WowSpecies] = {
    # Dracthyr: Medium, 30 ft, Darkvision 60.
    "dracthyr": WowSpecies(
        lambda: DracthyrSpeciesBuilder(), CreatureSize.MEDIUM, 30, 60
    ),
    # Draenei: Medium, 30 ft, Darkvision 60, plus the Eredar Lineages table
    # (Level 1 Resistance and cantrip, Level 3 and Level 5 spells).
    "draenei_draenei": WowSpecies(
        lambda: DraeneiSpeciesBuilder(DraeneiLineage.DRAENEI, Ability.WISDOM),
        CreatureSize.MEDIUM,
        30,
        60,
        frozenset({DamageType.NECROTIC}),
        spells={
            1: ("Spare the Dying",),
            3: ("Healing Word",),
            5: ("Prayer of Healing",),
        },
    ),
    "draenei_krokul": WowSpecies(
        lambda: DraeneiSpeciesBuilder(DraeneiLineage.KROKUL, Ability.WISDOM),
        CreatureSize.MEDIUM,
        30,
        60,
        frozenset({DamageType.POISON}),
        spells={1: ("Poison Spray",), 3: ("Ray of Sickness",), 5: ("Hold Person",)},
    ),
    "draenei_lightforged": WowSpecies(
        lambda: DraeneiSpeciesBuilder(DraeneiLineage.LIGHTFORGED, Ability.WISDOM),
        CreatureSize.MEDIUM,
        30,
        60,
        frozenset({DamageType.RADIANT}),
        spells={1: ("Sacred Flame",), 3: ("Guiding Bolt",), 5: ("Aid",)},
    ),
    "draenei_manari": WowSpecies(
        lambda: DraeneiSpeciesBuilder(DraeneiLineage.MANARI, Ability.WISDOM),
        CreatureSize.MEDIUM,
        30,
        60,
        frozenset({DamageType.FIRE}),
        spells={1: ("Fire Bolt",), 3: ("Hellish Rebuke",), 5: ("Darkness",)},
    ),
    # Dwarf (Warcraft): Medium, 30 ft, Darkvision 120, Poison Resistance.
    "dwarf": WowSpecies(
        lambda: DwarfWarcraftSpeciesBuilder(),
        CreatureSize.MEDIUM,
        30,
        120,
        frozenset({DamageType.POISON}),
    ),
    # Earthen: Medium, 30 ft, Darkvision 120, Earthen Resilience (Poison).
    "earthen": WowSpecies(
        lambda: EarthenSpeciesBuilder(),
        CreatureSize.MEDIUM,
        30,
        120,
        frozenset({DamageType.POISON}),
    ),
    # Elf (Warcraft): Medium, 30 ft, Darkvision 60 (120 for Nightborne and
    # Void Elf), Keen Senses (Insight, Perception or Survival), and the Azeroth
    # Elven Lineages table.
    "elf_blood_elf": WowSpecies(
        lambda: ElfWarcraftSpeciesBuilder(
            AzerothElvenLineage.BLOOD_ELF, Skill.INSIGHT, Ability.CHARISMA
        ),
        CreatureSize.MEDIUM,
        30,
        60,
        skills=frozenset({Skill.INSIGHT}),
        spells={1: ("Prestidigitation",), 3: ("Detect Magic",), 5: ("Arcane Vigor",)},
    ),
    "elf_high_elf": WowSpecies(
        lambda: ElfWarcraftSpeciesBuilder(
            AzerothElvenLineage.HIGH_ELF, Skill.PERCEPTION, Ability.INTELLIGENCE
        ),
        CreatureSize.MEDIUM,
        30,
        60,
        skills=frozenset({Skill.PERCEPTION}),
        spells={1: ("Prestidigitation",), 3: ("Detect Magic",), 5: ("Misty Step",)},
    ),
    # Night Elf: no cantrip; Stealth proficiency at level 1.
    "elf_night_elf": WowSpecies(
        lambda: ElfWarcraftSpeciesBuilder(
            AzerothElvenLineage.NIGHT_ELF, Skill.SURVIVAL, Ability.WISDOM
        ),
        CreatureSize.MEDIUM,
        30,
        60,
        skills=frozenset({Skill.STEALTH, Skill.SURVIVAL}),
        spells={3: ("Longstrider",), 5: ("Pass Without Trace",)},
    ),
    "elf_nightborne": WowSpecies(
        lambda: ElfWarcraftSpeciesBuilder(
            AzerothElvenLineage.NIGHTBORNE, Skill.INSIGHT, Ability.INTELLIGENCE
        ),
        CreatureSize.MEDIUM,
        30,
        120,
        skills=frozenset({Skill.INSIGHT}),
        spells={1: ("Arcane Pulse",), 3: ("Faerie Fire",), 5: ("Darkness",)},
    ),
    "elf_void_elf": WowSpecies(
        lambda: ElfWarcraftSpeciesBuilder(
            AzerothElvenLineage.VOID_ELF, Skill.INSIGHT, Ability.INTELLIGENCE
        ),
        CreatureSize.MEDIUM,
        30,
        120,
        skills=frozenset({Skill.INSIGHT}),
        spells={1: ("Mind Sliver",), 3: ("Entropic Embrace",), 5: ("Misty Step",)},
    ),
    # Forsaken: Medium or Small (chosen), 30 ft, Darkvision 60, Deathly
    # Endurance (Necrotic).
    "forsaken_medium": WowSpecies(
        lambda: ForsakenSpeciesBuilder(CreatureSize.MEDIUM),
        CreatureSize.MEDIUM,
        30,
        60,
        frozenset({DamageType.NECROTIC}),
    ),
    "forsaken_small": WowSpecies(
        lambda: ForsakenSpeciesBuilder(CreatureSize.SMALL),
        CreatureSize.SMALL,
        30,
        60,
        frozenset({DamageType.NECROTIC}),
    ),
    # Gnome (Warcraft): Small, 30 ft, Darkvision 60, Gnomish Lineage cantrips.
    "gnome": WowSpecies(
        lambda: GnomeWarcraftSpeciesBuilder(),
        CreatureSize.SMALL,
        30,
        60,
        spells={1: ("Mending", "Prestidigitation")},
    ),
    # Mechagnome: Small, 30 ft, no Darkvision trait, Mechanical Nature (Poison).
    "mechagnome": WowSpecies(
        lambda: MechagnomeSpeciesBuilder(MECHAGNOME_TOOLS),
        CreatureSize.SMALL,
        30,
        None,
        frozenset({DamageType.POISON}),
    ),
    # Goblin: Small, 30 ft, Darkvision 60.
    "goblin": WowSpecies(lambda: GoblinSpeciesBuilder(), CreatureSize.SMALL, 30, 60),
    # Haranir: Medium, 30 ft, Darkvision 120, Nature and Survival, Druidcraft
    # and Thorn Whip; Entangle at level 3, Spike Growth at level 5.
    "haranir": WowSpecies(
        lambda: HaranirSpeciesBuilder(),
        CreatureSize.MEDIUM,
        30,
        120,
        skills=frozenset({Skill.NATURE, Skill.SURVIVAL}),
        spells={
            1: ("Druidcraft", "Thorn Whip"),
            3: ("Entangle",),
            5: ("Spike Growth",),
        },
    ),
    # Human (Warcraft) = PHB Human: Medium or Small, 30 ft, no Darkvision,
    # Skillful. (Tough is the Origin feat here: it grants no spells.)
    "human_medium": WowSpecies(
        lambda: HumanWarcraftSpeciesBuilder(origin_feats.Tough(), Skill.STEALTH),
        CreatureSize.MEDIUM,
        30,
        None,
        skills=frozenset({Skill.STEALTH}),
    ),
    "human_small": WowSpecies(
        lambda: HumanWarcraftSpeciesBuilder(
            origin_feats.Tough(), Skill.ARCANA, CreatureSize.SMALL
        ),
        CreatureSize.SMALL,
        30,
        None,
        skills=frozenset({Skill.ARCANA}),
    ),
    # Orc (Warcraft): Medium, 30 ft, Darkvision 120.
    "orc": WowSpecies(
        lambda: OrcWarcraftSpeciesBuilder(), CreatureSize.MEDIUM, 30, 120
    ),
    # Pandaren: Medium, 30 ft, Darkvision 60. Bouncy is Resistance to
    # Bludgeoning damage *from falling* only, so no sheet-wide Resistance.
    "pandaren": WowSpecies(
        lambda: PandarenSpeciesBuilder(), CreatureSize.MEDIUM, 30, 60
    ),
    # Tauren: Medium, 30 ft, no Darkvision trait. Taunka: Cold Resistance.
    "tauren_mulgore": WowSpecies(
        lambda: TaurenSpeciesBuilder(TaurenLineage.MULGORE_TAUREN, Ability.STRENGTH),
        CreatureSize.MEDIUM,
        30,
        None,
    ),
    "tauren_highmountain": WowSpecies(
        lambda: TaurenSpeciesBuilder(
            TaurenLineage.HIGHMOUNTAIN_TAUREN, Ability.CONSTITUTION
        ),
        CreatureSize.MEDIUM,
        30,
        None,
    ),
    "tauren_taunka": WowSpecies(
        lambda: TaurenSpeciesBuilder(TaurenLineage.TAUNKA),
        CreatureSize.MEDIUM,
        30,
        None,
        frozenset({DamageType.COLD}),
    ),
    # Troll: Medium, 30 ft, Darkvision 60, whatever the lineage.
    "troll_amani": WowSpecies(
        lambda: TrollSpeciesBuilder(TrollLineage.AMANI_TROLL),
        CreatureSize.MEDIUM,
        30,
        60,
    ),
    "troll_darkspear": WowSpecies(
        lambda: TrollSpeciesBuilder(TrollLineage.DARKSPEAR_TROLL),
        CreatureSize.MEDIUM,
        30,
        60,
    ),
    "troll_zandalari": WowSpecies(
        lambda: TrollSpeciesBuilder(TrollLineage.ZANDALARI_TROLL),
        CreatureSize.MEDIUM,
        30,
        60,
    ),
    # Vulpera: Small, 30 ft, Darkvision 60, Fire Resistance.
    "vulpera": WowSpecies(
        lambda: VulperaSpeciesBuilder(),
        CreatureSize.SMALL,
        30,
        60,
        frozenset({DamageType.FIRE}),
    ),
    # Worgen: Medium, 30 ft. The +10 ft Speed, Necrotic Resistance and
    # Darkvision 60 come only "in your bestial form" (Darkflight), so the
    # sheet's normal form has none of them.
    "worgen": WowSpecies(lambda: WorgenSpeciesBuilder(), CreatureSize.MEDIUM, 30, None),
}

WOW_IDS = list(WOW_SPECIES)


def spells_known_at(species: WowSpecies, level: int) -> set[str]:
    """The species' spells a character of `level` knows: every row of its
    table at or below that level."""
    known: set[str] = set()
    for learned_at, names in species.spells.items():
        if learned_at <= level:
            known.update(name.casefold() for name in names)
    return known


class TestWarcraftSpeciesTraits:
    @pytest.mark.parametrize("species_id", WOW_IDS)
    def test_size_and_speed(self, species_id):
        species = WOW_SPECIES[species_id]
        character = wow_character(species.build())
        assert character.size == species.size
        assert character.base_speed == species.speed
        assert character.calculate_speed() == species.speed

    @pytest.mark.parametrize("species_id", WOW_IDS)
    def test_senses(self, species_id):
        species = WOW_SPECIES[species_id]
        character = wow_character(species.build(), level=5)
        expected = (
            {} if species.darkvision is None else {Sense.DARKVISION: species.darkvision}
        )
        assert dict(character.senses()) == expected

    @pytest.mark.parametrize("species_id", WOW_IDS)
    def test_damage_resistances(self, species_id):
        species = WOW_SPECIES[species_id]
        character = wow_character(species.build(), level=5)
        assert set(character.damage_resistances()) == species.resistances

    @pytest.mark.parametrize("species_id", WOW_IDS)
    def test_skill_proficiencies(self, species_id):
        species = WOW_SPECIES[species_id]
        character = wow_character(species.build())
        proficient = {
            skill for skill in Skill if character.is_proficient_in_skill(skill)
        }
        assert proficient == species.skills

    @pytest.mark.parametrize("species_id", WOW_IDS)
    def test_tool_proficiencies(self, species_id):
        # Only the Mechagnome's Specialized Design grants tools (two).
        character = wow_character(WOW_SPECIES[species_id].build())
        expected = (
            {"Thieves' Tools", "Smith's Tools"} if species_id == "mechagnome" else set()
        )
        assert {tool.name for tool in character.tool_proficiencies()} == expected

    @pytest.mark.parametrize("level", [1, 2, 3, 4, 5, 20])
    @pytest.mark.parametrize("species_id", WOW_IDS)
    def test_spells_known_by_character_level(self, species_id, level):
        # Lineage spells arrive at character levels 3 and 5, never earlier.
        species = WOW_SPECIES[species_id]
        character = wow_character(species.build(), level=level)
        assert known_spells(character) == spells_known_at(species, level)

    @pytest.mark.parametrize("species_id", WOW_IDS)
    def test_no_ability_score_change(self, species_id):
        # Like the 2024 PHB species, none of these grants an ability score.
        scores = dict(
            strength=13,
            dexterity=13,
            constitution=13,
            intelligence=13,
            wisdom=13,
            charisma=13,
        )
        character = wow_character(WOW_SPECIES[species_id].build(), level=5, **scores)
        for ability in Ability:
            assert character.get_ability_score(ability) == 13

    @pytest.mark.parametrize("species_id", WOW_IDS)
    def test_one_builder_builds_the_same_character_twice(self, species_id):
        # A builder shares its choices (and Tauren its lineage feature) across
        # builds: nothing may stack onto them.
        builder = WOW_SPECIES[species_id].build()
        first = wow_character(builder, level=5, dexterity=14)
        second = wow_character(builder, level=5, dexterity=14)
        assert second.calculate_armor_class() == first.calculate_armor_class()
        assert second.calculate_hit_points() == first.calculate_hit_points()
        assert sorted(spell_names(second)) == sorted(spell_names(first))
        assert dict(second.senses()) == dict(first.senses())


class TestWarcraftSpeciesSpells:
    @pytest.mark.parametrize(
        "build, chosen, builds_best",
        [
            pytest.param(
                lambda a: DraeneiSpeciesBuilder(DraeneiLineage.DRAENEI, a),
                Ability.CHARISMA,
                Ability.INTELLIGENCE,
                id="draenei_charisma",
            ),
            pytest.param(
                lambda a: DraeneiSpeciesBuilder(DraeneiLineage.MANARI, a),
                Ability.INTELLIGENCE,
                Ability.WISDOM,
                id="draenei_intelligence",
            ),
            pytest.param(
                lambda a: ElfWarcraftSpeciesBuilder(
                    AzerothElvenLineage.VOID_ELF, Skill.INSIGHT, a
                ),
                Ability.WISDOM,
                Ability.CHARISMA,
                id="void_elf_wisdom",
            ),
        ],
    )
    def test_lineage_spells_use_the_chosen_ability(self, build, chosen, builds_best):
        # "Intelligence, Wisdom, or Charisma is your spellcasting ability for
        # the spells you cast with this trait (choose when you select the
        # lineage)" - the choice wins over the build's best mental ability.
        character = wow_character(
            build(chosen), level=5, spell_casting_ability=builds_best
        )
        assert len(character.spells) == 3
        assert {grant.ability for grant in character.spells} == {chosen}

    def test_lineage_spells_follow_total_character_level(self):
        # "When you reach character level 3": a Wizard 2 / Fighter 1 is a
        # level 3 character, though no class is at level 3.
        character = wow_character(
            HaranirSpeciesBuilder(),
            levels={CharacterClass.WIZARD: 2, CharacterClass.FIGHTER: 1},
        )
        assert known_spells(character) == {"druidcraft", "thorn whip", "entangle"}

    @pytest.mark.parametrize("level, has_flight", [(1, False), (4, False), (5, True)])
    def test_draconic_flight_from_character_level_5(self, level, has_flight):
        # Draconic Flight: "When you reach character level 5".
        character = wow_character(DracthyrSpeciesBuilder(), level=level)
        assert (
            bool(character.get_features_by_type(dracthyr_features.DraconicFlight))
            == has_flight
        )


class TestWarcraftSpeciesChoiceValidation:
    @pytest.mark.parametrize("size", [CreatureSize.TINY, CreatureSize.LARGE])
    def test_forsaken_is_medium_or_small(self, size):
        # Forsaken Size: "Medium ... or Small ..., chosen when you select this species".
        with pytest.raises(ValueError):
            ForsakenSpeciesBuilder(size)

    @pytest.mark.parametrize("size", [CreatureSize.TINY, CreatureSize.LARGE])
    def test_human_is_medium_or_small(self, size):
        # PHB 2024 Human: Medium or Small, chosen when you select this species.
        with pytest.raises(ValueError):
            HumanWarcraftSpeciesBuilder(origin_feats.Tough(), Skill.STEALTH, size)

    @pytest.mark.parametrize(
        "ability", [Ability.STRENGTH, Ability.DEXTERITY, Ability.CONSTITUTION]
    )
    def test_draenei_casting_ability_is_mental(self, ability):
        # Eredar Lineage: "Intelligence, Wisdom, or Charisma is your
        # spellcasting ability".
        with pytest.raises(ValueError):
            wow_character(DraeneiSpeciesBuilder(DraeneiLineage.DRAENEI, ability))

    @pytest.mark.parametrize(
        "ability", [Ability.STRENGTH, Ability.DEXTERITY, Ability.CONSTITUTION]
    )
    def test_elf_casting_ability_is_mental(self, ability):
        # Elven Lineage: "Intelligence, Wisdom, or Charisma is your
        # spellcasting ability".
        with pytest.raises(ValueError):
            wow_character(
                ElfWarcraftSpeciesBuilder(
                    AzerothElvenLineage.HIGH_ELF, Skill.INSIGHT, ability
                )
            )

    @pytest.mark.parametrize("skill", [Skill.STEALTH, Skill.ATHLETICS])
    def test_elf_keen_senses_is_insight_perception_or_survival(self, skill):
        # Keen Senses: "proficiency in the Insight, Perception, or Survival skill".
        with pytest.raises(ValueError):
            wow_character(
                ElfWarcraftSpeciesBuilder(
                    AzerothElvenLineage.NIGHT_ELF, skill, Ability.WISDOM
                )
            )

    @pytest.mark.parametrize(
        "tools",
        [
            pytest.param([], id="none"),
            pytest.param([Tools.ThievesTools()], id="one"),
            pytest.param(
                [Tools.ThievesTools(), Tools.SmithsTools(), Tools.TinkersTools()],
                id="three",
            ),
            pytest.param([Tools.ThievesTools(), Tools.ThievesTools()], id="same_twice"),
        ],
    )
    def test_mechagnome_takes_exactly_two_different_tools(self, tools):
        # Specialized Design: "proficiency with two tools of your choice".
        with pytest.raises(ValueError):
            wow_character(MechagnomeSpeciesBuilder(tools))

    def test_taunka_takes_no_dc_ability(self):
        # Taunka's +1 AC and Cold Resistance allow no saving throw.
        with pytest.raises(ValueError):
            TaurenSpeciesBuilder(TaurenLineage.TAUNKA, Ability.STRENGTH)

    @pytest.mark.parametrize(
        "lineage",
        [TaurenLineage.MULGORE_TAUREN, TaurenLineage.HIGHMOUNTAIN_TAUREN],
    )
    def test_save_lineages_need_a_dc_ability(self, lineage):
        with pytest.raises(ValueError):
            TaurenSpeciesBuilder(lineage)

    @pytest.mark.parametrize(
        "ability", [Ability.DEXTERITY, Ability.INTELLIGENCE, Ability.CHARISMA]
    )
    @pytest.mark.parametrize(
        "lineage",
        [TaurenLineage.MULGORE_TAUREN, TaurenLineage.HIGHMOUNTAIN_TAUREN],
    )
    def test_dc_ability_is_strength_constitution_or_wisdom(self, lineage, ability):
        # Tauren Lineage: "8 plus your Strength, Constitution, or Wisdom modifier".
        with pytest.raises(ValueError):
            TaurenSpeciesBuilder(lineage, ability)


class TestWarcraftSaveDCs:
    # Every DC is 8 + the named ability's modifier + Proficiency Bonus
    # (PB 2 at levels 1-4, 3 at 5-8, 4 at 9-12, 6 at 17-20).
    @pytest.mark.parametrize(
        "lineage, dc_ability, level, expected_dc",
        [
            # STR 16 (+3), level 1 (PB 2): 8 + 3 + 2.
            (TaurenLineage.MULGORE_TAUREN, Ability.STRENGTH, 1, 13),
            # CON 14 (+2), level 5 (PB 3): 8 + 2 + 3.
            (TaurenLineage.MULGORE_TAUREN, Ability.CONSTITUTION, 5, 13),
            # WIS 8 (-1), level 9 (PB 4): 8 - 1 + 4.
            (TaurenLineage.MULGORE_TAUREN, Ability.WISDOM, 9, 11),
            # STR 16 (+3), level 17 (PB 6): 8 + 3 + 6.
            (TaurenLineage.HIGHMOUNTAIN_TAUREN, Ability.STRENGTH, 17, 17),
            # CON 14 (+2), level 1 (PB 2): 8 + 2 + 2.
            (TaurenLineage.HIGHMOUNTAIN_TAUREN, Ability.CONSTITUTION, 1, 12),
            # WIS 8 (-1), level 5 (PB 3): 8 - 1 + 3.
            (TaurenLineage.HIGHMOUNTAIN_TAUREN, Ability.WISDOM, 5, 10),
        ],
    )
    def test_tauren_lineage_dc_uses_the_chosen_ability(
        self, lineage, dc_ability, level, expected_dc
    ):
        character = wow_character(
            TaurenSpeciesBuilder(lineage, dc_ability),
            level=level,
            strength=16,
            constitution=14,
            wisdom=8,
        )
        feature = species_feature(character, f"Tauren Lineage ({lineage.value})")
        assert feature.calculate_dc(character) == expected_dc

    @pytest.mark.parametrize(
        "constitution, level, expected_dc",
        [
            (14, 1, 12),  # 8 + 2 + 2
            (8, 17, 13),  # 8 - 1 + 6
        ],
    )
    def test_earthen_azerite_surge_dc(self, constitution, level, expected_dc):
        # Azerite Surge: "DC 8 plus your Constitution modifier and your
        # Proficiency Bonus". STR 18 shows no other ability leaks in.
        character = wow_character(
            EarthenSpeciesBuilder(),
            level=level,
            strength=18,
            constitution=constitution,
        )
        feature = species_feature(character, "Azerite Surge")
        assert feature.calculate_dc(character) == expected_dc

    @pytest.mark.parametrize(
        "level, expected_dice",
        [
            (1, "1d10"),
            (4, "1d10"),
            (5, "2d10"),
            (10, "2d10"),
            (11, "3d10"),
            (16, "3d10"),
            (17, "4d10"),
            (20, "4d10"),
        ],
    )
    def test_earthen_azerite_surge_dice(self, level, expected_dice):
        # "increase by 1d10 when you reach character levels 5 (2d10), 11
        # (3d10), and 17 (4d10)".
        character = wow_character(EarthenSpeciesBuilder(), level=level)
        assert earthen_features.AZERITE_SURGE_DICE.at(character) == Dice.parse(
            expected_dice
        )


class TestForsakenTouchOfTheGrave:
    @pytest.mark.parametrize(
        "level, expected_dice",
        # "a number of d4s equal to your Proficiency Bonus": PB 2 at 1-4,
        # 3 at 5-8, 4 at 9-12, 5 at 13-16, 6 at 17-20.
        [(1, "2d4"), (4, "2d4"), (5, "3d4"), (9, "4d4"), (13, "5d4"), (20, "6d4")],
    )
    def test_dice_equal_proficiency_bonus(self, level, expected_dice):
        character = wow_character(
            ForsakenSpeciesBuilder(CreatureSize.MEDIUM), level=level
        )
        assert forsaken_features.TOUCH_OF_THE_GRAVE_DICE.at(character) == Dice.parse(
            expected_dice
        )


# Proficiency Bonus by character level (PHB): 2 at 1-4, 3 at 5-8, 4 at 9-12,
# 5 at 13-16, 6 at 17-20.
PB_BY_LEVEL = [(1, 2), (4, 2), (5, 3), (9, 4), (13, 5), (17, 6)]


class TestWarcraftFeatureUses:
    @pytest.mark.parametrize("level, proficiency_bonus", PB_BY_LEVEL)
    @pytest.mark.parametrize(
        "build, feature_name, regained",
        [
            # "a number of times equal to your Proficiency Bonus, and you
            # regain all expended uses when you finish a Long Rest"
            (EarthenSpeciesBuilder, "Azerite Surge", RegainedOn.LONG_REST),
            (
                lambda: MechagnomeSpeciesBuilder(MECHAGNOME_TOOLS),
                "Built for Success",
                RegainedOn.LONG_REST,
            ),
            (GoblinSpeciesBuilder, "Fury of the Small", RegainedOn.LONG_REST),
            (WorgenSpeciesBuilder, "Darkflight", RegainedOn.LONG_REST),
            (DwarfWarcraftSpeciesBuilder, "Stonecunning", RegainedOn.LONG_REST),
            # Adrenaline Rush: "... when you finish a Short or Long Rest".
            (
                OrcWarcraftSpeciesBuilder,
                "Adrenaline Rush",
                RegainedOn.SHORT_OR_LONG_REST,
            ),
        ],
    )
    def test_proficiency_bonus_uses(
        self, build, feature_name, regained, level, proficiency_bonus
    ):
        character = wow_character(build(), level=level)
        feature = species_feature(character, feature_name)
        assert feature.number_of_uses(character) == proficiency_bonus
        assert feature.regained_on(character) == regained

    @pytest.mark.parametrize(
        "build, feature_name, regained",
        [
            # "Once you use this trait, you can't use it again until you
            # finish a Long Rest."
            (DracthyrSpeciesBuilder, "Draconic Flight", RegainedOn.LONG_REST),
            (
                lambda: ForsakenSpeciesBuilder(CreatureSize.MEDIUM),
                "Touch of the Grave",
                RegainedOn.LONG_REST,
            ),
            (OrcWarcraftSpeciesBuilder, "Relentless Endurance", RegainedOn.LONG_REST),
            # "... until you finish a Short or Long Rest."
            (
                lambda: MechagnomeSpeciesBuilder(MECHAGNOME_TOOLS),
                "Emergency Fail-Safe",
                RegainedOn.SHORT_OR_LONG_REST,
            ),
            # Heroic Presence: "once, and you regain the ability to do so
            # when you finish a Short or Long Rest."
            (
                lambda: DraeneiSpeciesBuilder(DraeneiLineage.DRAENEI, Ability.WISDOM),
                "Heroic Presence",
                RegainedOn.SHORT_OR_LONG_REST,
            ),
        ],
    )
    @pytest.mark.parametrize("level", [5, 17])
    def test_once_per_rest_traits(self, build, feature_name, regained, level):
        character = wow_character(build(), level=level)
        feature = species_feature(character, feature_name)
        assert feature.number_of_uses(character) == 1
        assert feature.regained_on(character) == regained


class TestWarcraftDefensesAndHitPoints:
    def test_taunka_adds_one_armor_class_unarmored(self):
        # Unarmored 10 + DEX 14 (+2) + Taunka's +1.
        character = wow_character(
            TaurenSpeciesBuilder(TaurenLineage.TAUNKA), dexterity=14
        )
        assert character.calculate_armor_class() == 13

    def test_taunka_adds_one_armor_class_in_armor(self):
        # "+1 bonus to Armor Class" has no armor condition. Chain Shirt 13
        # + DEX 14 (+2, medium armor's max) + 1.
        sources = wow_sources(TaurenSpeciesBuilder(TaurenLineage.TAUNKA), dexterity=14)
        sources.add_effect(GrantArmorTraining([ArmorType.MEDIUM]))
        sources.add_armor(armor.ChainShirtArmor())
        assert Character(sources).calculate_armor_class() == 16

    @pytest.mark.parametrize(
        "lineage", [TaurenLineage.MULGORE_TAUREN, TaurenLineage.HIGHMOUNTAIN_TAUREN]
    )
    def test_other_tauren_lineages_add_no_armor_class(self, lineage):
        # Unarmored 10 + DEX 14 (+2).
        character = wow_character(
            TaurenSpeciesBuilder(lineage, Ability.STRENGTH), dexterity=14
        )
        assert character.calculate_armor_class() == 12

    @pytest.mark.parametrize(
        "level, expected_hp",
        [
            # Wizard, CON 10: 6 at level 1, +4 per later level; Dwarven
            # Toughness adds 1 per level.
            (1, 6 + 1),
            (5, 6 + 4 * 4 + 5),
            (20, 6 + 19 * 4 + 20),
        ],
    )
    def test_dwarven_toughness(self, level, expected_hp):
        character = wow_character(DwarfWarcraftSpeciesBuilder(), level=level)
        assert character.calculate_hit_points() == expected_hp

    def test_gnomish_cunning_advantage_on_mental_saves_only(self):
        # Gnomish Cunning: "Advantage on Intelligence, Wisdom, and Charisma
        # saving throws".
        character = wow_character(GnomeWarcraftSpeciesBuilder())
        advantaged = {a for a in Ability if character.has_advantage_in_saving_throw(a)}
        assert advantaged == {Ability.INTELLIGENCE, Ability.WISDOM, Ability.CHARISMA}

    @pytest.mark.parametrize(
        "species_id",
        [
            "elf_high_elf",  # Fey Ancestry: only vs the Charmed condition
            "goblin",  # Fey Ancestry
            "forsaken_medium",  # Will of the Forsaken: Charmed or Frightened
            "mechagnome",  # Mechanical Nature: Paralyzed or Poisoned
            "earthen",  # Earthen Resilience: Poisoned
            "dwarf",  # Dwarven Resilience: Poisoned
        ],
    )
    def test_condition_save_advantage_is_not_blanket(self, species_id):
        # These give Advantage only on saves against a condition, never on
        # every save of an ability.
        character = wow_character(WOW_SPECIES[species_id].build())
        assert not any(character.has_advantage_in_saving_throw(a) for a in Ability)


NON_HUMANOID_WOW_SPECIES = {
    "dracthyr": CreatureType.DRAGON,  # "Creature Type: Dragon"
    "forsaken_medium": CreatureType.UNDEAD,  # "Creature Type: Undead"
    "forsaken_small": CreatureType.UNDEAD,
    "mechagnome": CreatureType.CONSTRUCT,  # "Creature Type: Construct"
}


def declared_creature_types(character: Character) -> set[CreatureType]:
    """The creature types the character's features say it is. None of them
    means Humanoid, which the combat gates assume for a player."""
    declared = set()
    for feature in character.iter_features_with_extensions():
        if feature.creature_type is not None:
            declared.add(feature.creature_type)
    return declared


class TestWarcraftCreatureType:
    @pytest.mark.parametrize(
        "species_id",
        [i for i in WOW_IDS if i not in NON_HUMANOID_WOW_SPECIES],
    )
    def test_humanoid_species_declare_no_other_type(self, species_id):
        # Every other Warcraft species' traits say "Creature Type: Humanoid".
        character = wow_character(WOW_SPECIES[species_id].build())
        assert declared_creature_types(character) <= {CreatureType.HUMANOID}

    # DI-163: these declared no type, so the combat gates took them for a
    # Humanoid (Hold Person held them; Turn Undead skipped a Forsaken).
    @pytest.mark.parametrize("species_id", list(NON_HUMANOID_WOW_SPECIES))
    def test_non_humanoid_species_declare_their_type(self, species_id):
        character = wow_character(WOW_SPECIES[species_id].build())
        assert declared_creature_types(character) == {
            NON_HUMANOID_WOW_SPECIES[species_id]
        }


class TestNonHumanoidSpeciesCreatureType:
    """The Eberron and Ravenloft species whose traits name a creature type
    other than Humanoid (species.txt), the same gap as DI-163."""

    @pytest.mark.parametrize(
        "builder, creature_type",
        [
            pytest.param(
                lambda: ChangelingSpeciesBuilder(
                    size=CreatureSize.MEDIUM,
                    instinct_skills=[Skill.DECEPTION, Skill.INSIGHT],
                ),
                CreatureType.FEY,  # "Creature Type: Fey"
                id="changeling",
            ),
            pytest.param(
                lambda: HexbloodSpeciesBuilder(
                    size=CreatureSize.MEDIUM, spell_casting_ability=Ability.WISDOM
                ),
                CreatureType.FEY,  # "Creature Type: Fey"
                id="hexblood",
            ),
            pytest.param(
                KalashtarSpeciesBuilder,
                CreatureType.ABERRATION,  # "Creature Type: Aberration"
                id="kalashtar",
            ),
            pytest.param(
                lambda: WarforgedSpeciesBuilder(skill=Skill.PERCEPTION),
                CreatureType.CONSTRUCT,  # "Creature Type: Construct"
                id="warforged",
            ),
        ],
    )
    def test_declares_its_type(self, builder, creature_type):
        character = wow_character(builder())
        assert declared_creature_types(character) == {creature_type}


# ── Sourcebook ──────────────────────────────────────────────────────────────


SPECIES_DIR = REPO_ROOT / "character_content" / "species"

# Each species' "Source:" line in species.txt, by its section heading.
SOURCE_BY_SECTION = {
    section.casefold(): Sourcebook(source)
    for section, source in re.findall(
        r"^Home » Species » (.+)\nSource: (.+)$",
        (SPECIES_DIR / "species.txt").read_text(encoding="utf-8"),
        flags=re.MULTILINE,
    )
}

# Builders named differently from their species.txt section.
SECTION_OF_BUILDER_NAME = {
    "Forest Gnome": "Gnome",
    "Rock Gnome": "Gnome",
    "Mechagnome": "Gnome (Warcraft)",
}

EVERY_SPECIES: list[Callable[[], SpeciesBuilder]] = [
    lambda: AasimarSpeciesBuilder(),
    lambda: ChangelingSpeciesBuilder(CreatureSize.MEDIUM, [Skill.DECEPTION]),
    lambda: DhampirSpeciesBuilder(CreatureSize.MEDIUM),
    lambda: DracthyrSpeciesBuilder(),
    lambda: DraeneiSpeciesBuilder(DraeneiLineage.DRAENEI, Ability.WISDOM),
    lambda: DragonbornSpeciesBuilder(dragonborn_features.DragonColor.RED),
    lambda: DwarfSpeciesBuilder(),
    lambda: DwarfWarcraftSpeciesBuilder(),
    lambda: EarthenSpeciesBuilder(),
    lambda: ElfSpeciesBuilder(ElvenLineage.HIGH_ELF, Skill.PERCEPTION),
    lambda: ElfWarcraftSpeciesBuilder(
        AzerothElvenLineage.BLOOD_ELF, Skill.PERCEPTION, Ability.INTELLIGENCE
    ),
    lambda: ForsakenSpeciesBuilder(CreatureSize.MEDIUM),
    lambda: ForestGnomeSpeciesBuilder(Ability.INTELLIGENCE),
    lambda: RockGnomeSpeciesBuilder(),
    lambda: GnomeWarcraftSpeciesBuilder(),
    lambda: MechagnomeSpeciesBuilder(MECHAGNOME_TOOLS),
    lambda: GoblinSpeciesBuilder(),
    lambda: GoliathSpeciesBuilder(goliath_features.GiantAncestryType.HILL_GIANT),
    lambda: HalflingSpeciesBuilder(),
    lambda: HaranirSpeciesBuilder(),
    lambda: HexbloodSpeciesBuilder(CreatureSize.MEDIUM, Ability.CHARISMA),
    lambda: HumanSpeciesBuilder(origin_feats.Tough(), Skill.PERCEPTION),
    lambda: HumanWarcraftSpeciesBuilder(origin_feats.Tough(), Skill.STEALTH),
    lambda: KalashtarSpeciesBuilder(),
    lambda: KhoravarSpeciesBuilder(
        CreatureSize.MEDIUM, Skill.PERSUASION, Ability.CHARISMA
    ),
    lambda: LupinSpeciesBuilder(CreatureSize.MEDIUM, Skill.SURVIVAL),
    lambda: OrcSpeciesBuilder(),
    lambda: OrcWarcraftSpeciesBuilder(),
    lambda: PandarenSpeciesBuilder(),
    lambda: RebornSpeciesBuilder(
        CreatureSize.MEDIUM, Skill.HISTORY, DamageType.NECROTIC
    ),
    lambda: ShifterSpeciesBuilder(
        Skill.ACROBATICS, CreatureSize.MEDIUM, shifter_features.ShiftForm.SWIFTSTRIDE
    ),
    lambda: TaurenSpeciesBuilder(TaurenLineage.TAUNKA),
    lambda: TieflingSpeciesBuilder(FiendishLineage.ABYSSAL),
    lambda: TrollSpeciesBuilder(TrollLineage.DARKSPEAR_TROLL),
    lambda: VulperaSpeciesBuilder(),
    lambda: WarforgedSpeciesBuilder(Skill.ATHLETICS),
    lambda: WorgenSpeciesBuilder(),
]


def species_builder_classes() -> set[type[SpeciesBuilder]]:
    """Every species builder class defined in character_content/species."""
    classes = set()
    for path in SPECIES_DIR.glob("*.py"):
        module = importlib.import_module(f"character_content.species.{path.stem}")
        for cls in vars(module).values():
            if (
                inspect.isclass(cls)
                and issubclass(cls, SpeciesBuilder)
                and cls is not SpeciesBuilder
                and cls.__module__ == module.__name__
            ):
                classes.add(cls)
    return classes


class TestSpeciesSource:
    def test_every_species_builder_is_checked(self):
        checked = {type(build()) for build in EVERY_SPECIES}
        assert species_builder_classes() == checked

    @pytest.mark.parametrize(
        "build", EVERY_SPECIES, ids=lambda build: type(build()).__name__
    )
    def test_source_is_the_one_species_txt_gives(
        self, build: Callable[[], SpeciesBuilder]
    ):
        builder = build()
        section = SECTION_OF_BUILDER_NAME.get(builder.name, builder.name)
        assert builder.source == SOURCE_BY_SECTION[section.casefold()]
