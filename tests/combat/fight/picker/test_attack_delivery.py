"""Whether a picker row's attack is a melee or a ranged one (its delivery):
from a player's weapon (picker/weapon_rows.py's weapon_delivery) and from
the distances an effect or stat block states (CombatEffect.attack_kind,
which picker/described.py's rows take).

Expected values come from the 2024 rules: an attack with a Ranged weapon is
a ranged attack, and one with a Melee weapon or an Unarmed Strike a melee
attack, but a Melee weapon with the Thrown property can be thrown to make a
ranged attack, so its attack can be either. An attack that states only a
reach is a melee attack, only a range a ranged one, and a monster's "Melee
or Ranged Attack Roll" either."""

import pytest

from builds.characters.y2024_bard_valor_clover import (
    Y2024BardValorCloverCharacterBuilder as Clover,
)
from builds.characters.y2024_ranger_drakewarden_hanna import (
    Y2024RangerDrakewardenHannaCharacterBuilder as Hanna,
)
from combat.fight.new_combatant import (
    combatant_from_character,
    combatant_from_stat_block,
)
from combat.fight.picked import attack_made_with, picked_effect
from combat.fight.picker.effect_options import effect_options
from combat.fight.picker.weapon_rows import weapon_delivery
from combat.fight.saves import EffectOption
from combat_effects.modifiers import AttackKind
from content.items.weapons.martial_melee import Longsword
from content.items.weapons.ranged import Dart, Longbow
from content.items.weapons.simple_melee import Dagger, Handaxe
from content.items.weapons.unarmed import UnarmedStrike
from content.monsters.cr_0.monsters import GoblinWarrior


@pytest.mark.parametrize(
    "weapon, delivery",
    [
        (Longsword(), AttackKind.MELEE),
        (UnarmedStrike(), AttackKind.MELEE),
        (Longbow(), AttackKind.RANGED),
        (Dart(), AttackKind.RANGED),  # a Ranged weapon, though it's thrown
        (Handaxe(), None),  # a Melee weapon with Thrown: either
    ],
)
def test_a_weapon_says_how_its_attack_is_made(weapon, delivery):
    assert weapon_delivery(weapon) is delivery


# The real rows: Hanna's weapons, Clover's Green-Flame Blade made with a
# Shortsword (a melee attack with a weapon), a Goblin Warrior's Scimitar
# (reach 5 ft.) and Shortbow (range 80/320 ft.).
HANNA = combatant_from_character(Hanna().build())
CLOVER = combatant_from_character(Clover().build())
GOBLIN = combatant_from_stat_block(GoblinWarrior())


def _row(char: dict, name: str) -> EffectOption:
    [row] = [
        option
        for _, options in effect_options(char, all_spells=())
        for option in options
        if (option.row_name or option.name) == name and option.delivery is not None
    ]
    return row


@pytest.mark.parametrize(
    "char, name, delivery",
    [
        (HANNA, "Longbow", AttackKind.RANGED),
        (CLOVER, "Green-Flame Blade (Shortsword)", AttackKind.MELEE),
        (GOBLIN, "Scimitar", AttackKind.MELEE),
        (GOBLIN, "Shortbow", AttackKind.RANGED),
    ],
)
def test_each_kind_of_row_says_how_its_attack_is_made(char, name, delivery):
    assert _row(char, name).delivery is delivery


def test_a_melee_attack_with_a_weapon_that_could_be_thrown_is_melee():
    # Booming Blade: "make a melee attack with it", though a Dagger alone can
    # be thrown and is asked about.
    clover = combatant_from_character(Clover().build())
    clover["_weapons_objects"] = [*clover["_weapons_objects"], Dagger()]
    assert _row(clover, "Booming Blade (Dagger)").delivery is AttackKind.MELEE


def test_a_picked_row_tells_its_hit_how_the_attack_was_made():
    effect = picked_effect(_row(HANNA, "Longbow"), {})
    assert effect is not None
    assert attack_made_with(effect)["delivery"] is AttackKind.RANGED
