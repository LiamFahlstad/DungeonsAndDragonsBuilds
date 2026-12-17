"""Species traits on stat blocks: a dwarf or orc NPC declares `species=` and
gets the 2024 Player's Handbook species traits (Dwarf: Darkvision 120 ft.,
Dwarven Resilience, Dwarven Toughness, Stonecunning; Orc: Darkvision 120
ft., Adrenaline Rush, Relentless Endurance), as a player character does."""

import importlib.util
from pathlib import Path

import pytest

from Combat.Monsters.CR_0.monsters_homebrew import (
    DwarfLifeCleric,
    HaratCR1_2,
    TyrDwarfOfStonehill,
)
from Combat.Monsters.CR_1.monsters_homebrew import HaratCR1, OrcAssassin
from Combat.Monsters.CR_2.monsters_homebrew import HaratCR2
from Combat.Monsters.CR_3.monsters_homebrew import SerCaldusTheVowOfSilence
from Combat.Monsters.CR_4.monsters_homebrew import VoldWarlordOfTheBlackTongues
from Combat.Monsters.CR_5.monsters_homebrew import HaragrimCR5
from Combat.Monsters.CR_7.monsters_homebrew import HaraldCursed
from Core.Definitions import DamageType, Species
from Core.Dice import Dice
from Model.Content.CombatEffect import CombatHitPoints
from Model.Content.CombatTriggers import TriggerEvent
from Model.Creatures.Combatants import DamageTypeEntry, ExtendedCombatantData
from Model.Creatures.MonsterAbilities import (
    AdrenalineRush,
    CreatureSpecies,
    DwarfDarkvision,
    DwarvenResilience,
    DwarvenToughness,
    MonsterAbility,
    OrcDarkvision,
    RelentlessEndurance,
    SpeciesTrait,
    Stonecunning,
)
from Presentation.MonsterSheetWriter import SheetCreatures, monster_sheet_html

DWARF = CreatureSpecies(Species.DWARF, "Brom", use_article=False)
ORC = CreatureSpecies(Species.ORC, "Grukk", use_article=False)


def _block(
    species: CreatureSpecies | None,
    cr: str = "1/2",
    hp_formula: str = "5d8",
    senses: str = "Passive Perception 10",
    darkvision_ft: int | None = None,
    damage_resistances: list[DamageTypeEntry] | None = None,
    traits: list[MonsterAbility] | None = None,
) -> ExtendedCombatantData:
    """A plain CR 1/2 stat block: 22 (5d8) Hit Points, no senses but its
    Passive Perception, one trait of its own."""
    return ExtendedCombatantData(
        combatant_type="Test NPC",
        hp=22,
        ac=12,
        temp_hp=0,
        conditions=[],
        cr=cr,
        species=species,
        hp_formula=hp_formula,
        damage_resistances=damage_resistances,
        senses=senses,
        darkvision_ft=darkvision_ft,
        passive_perception=10,
        traits=traits or [MonsterAbility("Stubborn", "It doesn't budge.")],
    )


def test_a_dwarf_gets_the_four_dwarf_traits():
    dwarf = _block(DWARF)
    assert [type(t) for t in dwarf.traits or []] == [
        MonsterAbility,  # its own comes first
        DwarfDarkvision,
        DwarvenResilience,
        DwarvenToughness,
    ]
    assert [type(a) for a in dwarf.bonus_actions or []] == [Stonecunning]
    abilities = [*(dwarf.traits or []), *(dwarf.bonus_actions or [])]
    species_traits = [a for a in abilities if isinstance(a, SpeciesTrait)]
    assert len(species_traits) == 4
    assert {t.label for t in species_traits} == {"Dwarf Trait"}


def test_a_dwarf_has_darkvision_120_and_poison_resistance_in_its_fields():
    dwarf = _block(DWARF)
    assert dwarf.darkvision_ft == 120
    assert dwarf.senses == "Darkvision 120 ft., Passive Perception 10"
    assert dwarf.damage_resistances == [DamageTypeEntry([DamageType.POISON])]


def test_dwarven_toughness_adds_a_hit_point_per_hit_die():
    # 5d8 is five Hit Dice: 22 + 5 = 27, and the formula 5d8 + 5.
    dwarf = _block(DWARF)
    assert (dwarf.hp, dwarf.max_hp, dwarf.hp_formula) == (27, 27, "5d8 + 5")


def test_an_orc_gets_its_three_traits_and_nothing_else():
    orc = _block(ORC)
    assert [type(t) for t in orc.traits or []] == [
        MonsterAbility,
        OrcDarkvision,
        RelentlessEndurance,
    ]
    assert [type(a) for a in orc.bonus_actions or []] == [AdrenalineRush]
    assert orc.darkvision_ft == 120
    assert orc.senses == "Darkvision 120 ft., Passive Perception 10"
    assert orc.damage_resistances == []
    assert (orc.hp, orc.max_hp, orc.hp_formula) == (22, 22, "5d8")


# The 2024 Monster Manual's Proficiency Bonus by Challenge Rating.
@pytest.mark.parametrize(
    "cr, proficiency_bonus", [("1/2", 2), ("4", 2), ("5", 3), ("9", 4), ("13", 5)]
)
def test_adrenaline_rush_uses_and_temporary_hit_points_are_the_proficiency_bonus(
    cr, proficiency_bonus
):
    rush = (_block(ORC, cr=cr).bonus_actions or [])[0]
    assert isinstance(rush, AdrenalineRush)
    assert rush.per_day == proficiency_bonus
    assert rush.name == f"Adrenaline Rush ({proficiency_bonus}/Day)"
    (dash,) = rush.combat_effects
    assert dash.targets_self
    assert dash.temp_hp == CombatHitPoints(Dice(bonus=proficiency_bonus))
    assert [c.name for c in dash.conditions] == ["Dash"]


@pytest.mark.parametrize("cr, proficiency_bonus", [("1/2", 2), ("7", 3)])
def test_stonecunning_uses_are_the_proficiency_bonus(cr, proficiency_bonus):
    (stonecunning,) = _block(DWARF, cr=cr).bonus_actions or []
    assert stonecunning.per_day == proficiency_bonus


def test_relentless_endurance_drops_to_1_once_a_day():
    endurance = (_block(ORC).traits or [])[-1]
    assert isinstance(endurance, RelentlessEndurance)
    assert endurance.per_day == 1
    (effect,) = endurance.combat_effects
    assert effect.trigger is not None
    assert effect.trigger.event is TriggerEvent.DROPS_TO_ZERO
    assert (effect.drops_to, effect.targets_self) == (1, True)


def test_the_text_names_the_creature():
    assert DwarvenResilience(creature_name="Brom", use_article=False).description == (
        "Brom has Resistance to Poison damage and Advantage on saving throws to"
        " avoid or end the Poisoned condition."
    )
    assert RelentlessEndurance(creature_name="orc").description.startswith(
        "The orc drops to 1 Hit Point"
    )


def test_a_monster_without_a_species_is_unchanged():
    plain = _block(None)
    assert (plain.hp, plain.max_hp, plain.hp_formula) == (22, 22, "5d8")
    assert plain.darkvision_ft is None
    assert plain.senses == "Passive Perception 10"
    assert plain.damage_resistances == []
    assert [type(t) for t in plain.traits or []] == [MonsterAbility]
    assert plain.bonus_actions == []


@pytest.mark.parametrize(
    "written",
    [
        {"darkvision_ft": 60, "senses": "Darkvision 60 ft., Passive Perception 10"},
        {"senses": "Darkvision 60 ft., Passive Perception 10"},
        {"damage_resistances": [DamageTypeEntry([DamageType.POISON])]},
        {"traits": [DwarvenToughness(creature_name="dwarf")]},
        {"hp_formula": ""},
    ],
    ids=[
        "darkvision field",
        "darkvision text",
        "poison",
        "species trait",
        "no hp formula",
    ],
)
def test_a_dwarf_that_writes_what_its_species_gives_is_refused(written):
    with pytest.raises(ValueError, match="Test NPC"):
        _block(DWARF, **written)


def _check_monster_script():
    path = (
        Path(__file__).resolve().parents[1]
        / ".claude/skills/balance-monster/check_monster.py"
    )
    spec = importlib.util.spec_from_file_location("check_monster", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_species_traits_dont_count_toward_the_ability_limit():
    own_abilities = _check_monster_script().own_abilities
    dwarf = _block(DWARF)
    assert len(dwarf.traits or []) == 4
    assert own_abilities(dwarf.traits) == [
        MonsterAbility("Stubborn", "It doesn't budge.")
    ]
    assert own_abilities(dwarf.bonus_actions) == []


@pytest.mark.parametrize(
    "stat_block, species",
    [
        (HaratCR1_2, Species.DWARF),
        (DwarfLifeCleric, Species.DWARF),
        (TyrDwarfOfStonehill, Species.DWARF),
        (HaratCR1, Species.DWARF),
        (HaratCR2, Species.DWARF),
        (HaragrimCR5, Species.DWARF),
        (HaraldCursed, Species.DWARF),
        (OrcAssassin, Species.ORC),
        (SerCaldusTheVowOfSilence, Species.ORC),
        (VoldWarlordOfTheBlackTongues, Species.ORC),
    ],
    ids=lambda value: value.__name__ if isinstance(value, type) else value.value,
)
def test_every_dwarf_and_orc_npc_declares_its_species(stat_block, species):
    block = stat_block()
    assert block.species is not None and block.species.species is species
    abilities = [*(block.traits or []), *(block.bonus_actions or [])]
    labels = {a.label for a in abilities if isinstance(a, SpeciesTrait)}
    assert labels == {f"{species.value} Trait"}
    assert block.darkvision_ft == 120


def test_the_monster_sheet_labels_species_traits():
    sheet = monster_sheet_html(SheetCreatures(VoldWarlordOfTheBlackTongues()))
    assert (
        "Relentless Endurance (1/Day)"
        " <span class='monster-ability-origin'>(Orc Trait)</span>." in sheet
    )
    # Its own trait has no label.
    assert "<span class='monster-ability-name'>Warlord&#x27;s Fury.</span>" in sheet


def test_species_bonus_actions_dont_count_as_the_monsters_own_in_the_score():
    # Tyr's only bonus action is the species' Stonecunning; Vold's only one is
    # the species' Adrenaline Rush. Neither is the monster's own power.
    from Combat.Tools.monster_stats import MonsterStats

    for stat_block in (TyrDwarfOfStonehill(), VoldWarlordOfTheBlackTongues()):
        assert stat_block.bonus_actions, stat_block.combatant_type
        assert MonsterStats.of(stat_block).values["bonusact"] == 0
