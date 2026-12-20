"""Weapon traits (rules/weapons.py): wielder bonuses and weapon proficiencies are
checked against a weapon's traits - its type, properties and, for the few
weapons a proficiency names on its own, its kind - never its class name.

Expected values come from the 2024 PHB and DMG: Archery is +2 to attack rolls
with Ranged weapons; Dueling +2 damage with a Melee weapon held in one hand;
Thrown Weapon Fighting +2 damage with a Thrown weapon; Bracers of Archery +2
damage with the Longbow and Shortbow.
"""

import pytest

from character_content.features.combat_features.fighting_styles import (
    Archery,
    Dueling,
    ThrownWeaponFighting,
)
from character_content.items import weapons
from character_content.items.items.wondrous import BracersOfArchery
from character_content.items.weapons.magic import MarksmansLongbow
from character_content.tool_proficiencies.proficiencies import (
    HerbalismKit,
    ThievesTools,
    tool_item,
)
from rules.weapons import WeaponProficiency, weapon_matches_proficiency
from engine.ledger.equipment_training import EquipmentTraining
from engine.ledger.ledger import Ledger
from engine.ledger.ledger_writer import LedgerWriter


def _ledger_with(*sources) -> Ledger:
    ledger = Ledger()
    for source in sources:
        source.apply(LedgerWriter(ledger, source.name))
    return ledger


def _attack_bonus(ledger: Ledger, weapon) -> int:
    return sum(
        value for value, _ in ledger.weapon_bonuses.attack_bonuses(weapon.traits)
    )


def _damage_bonus(ledger: Ledger, weapon) -> int:
    return sum(
        value for value, _ in ledger.weapon_bonuses.damage_bonuses(weapon.traits)
    )


@pytest.mark.parametrize(
    "weapon, expected",
    [
        (weapons.Longbow(), 2),
        (weapons.LightCrossbow(), 2),
        (weapons.Longsword(), 0),
        (weapons.Dagger(), 0),
    ],
)
def test_archery_is_ranged_weapons_only(weapon, expected):
    assert _attack_bonus(_ledger_with(Archery()), weapon) == expected


@pytest.mark.parametrize(
    "weapon, expected",
    [
        (weapons.Longsword(), 2),
        (weapons.Scimitar(), 2),
        (weapons.Greatsword(), 0),  # Two-Handed
        (weapons.Longbow(), 0),  # Ranged
        (weapons.UnarmedStrike(), 0),  # not a weapon held in one hand
    ],
)
def test_dueling_is_one_handed_melee_weapons_only(weapon, expected):
    assert _damage_bonus(_ledger_with(Dueling()), weapon) == expected


@pytest.mark.parametrize(
    "weapon, expected",
    [(weapons.Dagger(), 2), (weapons.Handaxe(), 2), (weapons.Longsword(), 0)],
)
def test_thrown_weapon_fighting_is_thrown_weapons_only(weapon, expected):
    assert _damage_bonus(_ledger_with(ThrownWeaponFighting()), weapon) == expected


@pytest.mark.parametrize(
    "weapon, expected",
    [
        (weapons.Longbow(), 2),
        (weapons.Shortbow(), 2),
        (MarksmansLongbow(), 2),  # a magic Longbow is still a Longbow
        (weapons.LightCrossbow(), 0),
        (weapons.Longsword(), 0),
    ],
)
def test_bracers_of_archery_are_longbow_and_shortbow_only(weapon, expected):
    assert _damage_bonus(_ledger_with(BracersOfArchery()), weapon) == expected


@pytest.mark.parametrize(
    "weapon, proficiency, expected",
    [
        (weapons.Longbow(), WeaponProficiency.LONGBOW, True),
        (MarksmansLongbow(), WeaponProficiency.LONGBOW, True),
        (weapons.Shortbow(), WeaponProficiency.LONGBOW, False),
        (weapons.Shortbow(), WeaponProficiency.SHORTBOW, True),
        (weapons.Scimitar(), WeaponProficiency.SCIMITAR, True),
        (weapons.Longsword(), WeaponProficiency.SCIMITAR, False),
        (weapons.Longsword(), WeaponProficiency.MARTIAL, True),
        (weapons.Dagger(), WeaponProficiency.SIMPLE, True),
        (weapons.Dagger(), WeaponProficiency.MARTIAL, False),
    ],
)
def test_weapon_proficiency_by_kind_and_category(weapon, proficiency, expected):
    assert weapon_matches_proficiency(weapon.traits, proficiency) is expected


def test_same_tool_from_two_sources_is_listed_once_and_sorted():
    training = EquipmentTraining()
    training.add_tool_proficiency(ThievesTools())
    training.add_tool_proficiency(HerbalismKit())
    training.add_tool_proficiency(ThievesTools())  # e.g. class and background
    assert [tool.name for tool in training.tool_proficiencies] == [
        "Herbalism Kit",
        "Thieves' Tools",
    ]


def test_tool_item_is_the_same_named_item():
    item = tool_item(ThievesTools())
    assert item is not None and item.name == "Thieves' Tools"
