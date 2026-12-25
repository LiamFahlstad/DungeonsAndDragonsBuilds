"""The simulator's first tactic (combat/simulation/tactics.py): heal a dying
ally, else deal the most damage on average to the weakest enemy.

Expected values come from the 2024 rules and hand arithmetic: an attack
roll hits when d20 + its bonus is at least the target's Armor Class, but a 1
always misses and a 20 always hits, as a Critical Hit, which rolls the
damage dice twice; a saving throw succeeds when d20 + its modifier is at
least the DC; a die's average is (faces + 1) / 2 (1d6 is 3.5); a creature at
0 Hit Points that makes Death Saving Throws is dying; a spell of level 1 or
higher needs a spell slot of its level or higher (Cure Wounds heals 2d8 plus
the caster's Wisdom modifier, Guiding Bolt and Mind Spike take a slot)."""

import random

import pytest

import builds.characters.y2024_cleric_knowledge_thaddeus_loreweaver as thaddeus
from combat.fight.new_combatant import combatant_from_character
from combat.fight.new_combatant import combatant_from_stat_block
from combat.simulation.tactics import (
    HealThenWeakest,
    expected_damage,
    has_damage_action,
    usable_actions,
)
from combat.simulation.turn import SimulatedFight, new_fight, start
from combat_effects.combat_effect import CombatDamage, CombatEffect, CombatHitPoints
from content.monsters.cr_0.monsters import GoblinWarrior
from engine.creatures.monster_abilities.attacks import MeleeAttack
from engine.creatures.monster_abilities.base import MonsterAbility
from engine.creatures.monster_abilities.saving_throws import SavingThrowEffect
from rules.abilities import Ability
from rules.damage import DamageType

# A Knowledge Cleric with Wisdom +4: Cure Wounds heals 2d8 + 4, on
# average 13, Divine Spark heals 1d8 + 4, 8.5. Built once.
THADDEUS = thaddeus.Y2024ClericKnowledgeThaddeusLoreweaverCharacterBuilder().build()

# +10 to hit for 1d6 + 2 (5.5 on average), against AC 15: 5-20 hit, 16/20 *
# 5.5 = 4.4, and a 20's second 1d6, 3.5 / 20 = 0.175. 4.575 in all.
SURE_STRIKE = MeleeAttack(
    name="Sure Strike",
    attack_bonus=10,
    damage=(CombatDamage("1d6 + 2", DamageType.SLASHING),),
)
# +0 to hit for 2d6 + 2 (9 on average), against AC 15: 15-20 hit, 6/20 * 9 =
# 2.7, and a 20's second 2d6, 7 / 20 = 0.35. 3.05 in all: the higher average
# loses on its chance to hit.
WILD_SWING = MeleeAttack(
    name="Wild Swing",
    attack_bonus=0,
    damage=(CombatDamage("2d6 + 2", DamageType.BLUDGEONING),),
)


# An Action that heals 2d4 and deals no damage.
MEND = MonsterAbility(
    name="Mend",
    description="The creature heals a creature it touches.",
    combat_effects=(CombatEffect(name="Mend", healing=CombatHitPoints("2d4")),),
)


def _breath(half_on_success: bool) -> SavingThrowEffect:
    """DC 13 Constitution for 4d6 (14 on average)."""
    return SavingThrowEffect(
        name="Breath",
        ability=Ability.CONSTITUTION,
        dc=13,
        damage=(CombatDamage("4d6", DamageType.FIRE),),
        half_on_success=half_on_success,
    )


def _fixed_dice(monkeypatch):
    """Every die shows its highest face but a d20, which shows 10."""
    monkeypatch.setattr(random, "randint", lambda low, high: 10 if high == 20 else high)


def _monster(name: str, *actions, hp: int = 10) -> dict:
    """A Goblin Warrior (AC 15) called `name` with `actions` for its
    Actions and a +0 Constitution saving throw."""
    monster = combatant_from_stat_block(GoblinWarrior())
    monster["name"] = name
    monster["hp"] = hp
    monster["actions"] = list(actions)
    monster["Saving Throws"] = {"CON": 0}
    return monster


def _player(name: str, *, hp: int, failed_death_saves: int = 0) -> dict:
    """A player character with nothing to use (AC 12): only the dict keys
    the tactic reads. At 0 Hit Points it's dying."""
    return {
        "name": name,
        "hp": hp,
        "max_hp": 30,
        "temp_hp": 0,
        "ac": 12,
        "_is_player": True,
        "conditions": ["Unconscious"] if hp == 0 else [],
        "death_saves_fail": failed_death_saves,
        "Ability Scores": {"DEX": 10},
    }


def _fight(monkeypatch, *combatants: dict) -> SimulatedFight:
    _fixed_dice(monkeypatch)
    sim = new_fight(list(combatants))
    start(sim)
    return sim


def _cleric() -> dict:
    return combatant_from_character(THADDEUS)


def test_expected_damage_of_an_attack_counts_its_chance_to_hit():
    target = _monster("Target")
    sure = _monster("A", SURE_STRIKE)
    wild = _monster("B", WILD_SWING)
    sure_row = _only_row(sure)
    wild_row = _only_row(wild)
    assert expected_damage(sure_row, target) == pytest.approx(4.575)
    assert expected_damage(wild_row, target) == pytest.approx(3.05)


def test_expected_damage_of_a_save_counts_half_on_a_success():
    # +0 against DC 13: 13-20 succeed, 8/20. Failing, 12/20 * 14 = 8.4; and
    # half on a success, 8/20 * 7 = 2.8 more.
    target = _monster("Target")
    assert expected_damage(_only_row(_monster("A", _breath(False))), target) == (
        pytest.approx(8.4)
    )
    assert expected_damage(_only_row(_monster("B", _breath(True))), target) == (
        pytest.approx(11.2)
    )


def test_the_row_with_more_expected_damage_is_chosen(monkeypatch):
    attacker = _monster("Attacker", WILD_SWING, SURE_STRIKE)
    hero = _player("Hero", hp=20)
    sim = _fight(monkeypatch, hero, attacker)
    use = HealThenWeakest()(sim, attacker)
    assert use is not None
    assert use.option.name == "Sure Strike"
    assert use.targets == (hero,)


def test_the_enemy_with_the_fewest_hit_points_is_targeted(monkeypatch):
    attacker = _monster("Attacker", SURE_STRIKE)
    # The attacker's own side's weakest, and a dying player, aren't targets.
    weak_friend = _monster("Weak Friend", hp=1)
    dying = _player("Dying", hp=0)
    strong = _player("Strong", hp=9)
    weak = _player("Weak", hp=3)
    also_weak = _player("Also Weak", hp=3)
    sim = _fight(monkeypatch, strong, dying, weak, also_weak, weak_friend, attacker)
    use = HealThenWeakest()(sim, attacker)
    assert use is not None
    assert use.targets == (weak,)


def test_a_dying_ally_is_healed(monkeypatch):
    cleric = _cleric()
    one_failure = _player("One Failure", hp=0, failed_death_saves=1)
    two_failures = _player("Two Failures", hp=0, failed_death_saves=2)
    goblin = _monster("Goblin", SURE_STRIKE)
    sim = _fight(monkeypatch, cleric, one_failure, two_failures, goblin)
    use = HealThenWeakest()(sim, cleric)
    assert use is not None
    # Cure Wounds heals 13 on average, Divine Spark 8.5.
    assert use.option.name == "Cure Wounds"
    assert use.targets == (two_failures,)


def test_with_no_dying_ally_the_healer_attacks(monkeypatch):
    cleric = _cleric()
    goblin = _monster("Goblin", SURE_STRIKE)
    sim = _fight(monkeypatch, cleric, _player("Hurt", hp=1), goblin)
    use = HealThenWeakest()(sim, cleric)
    assert use is not None
    assert use.targets == (goblin,)


def test_a_spent_slot_is_not_chosen(monkeypatch):
    cleric = _cleric()
    goblin = _monster("Goblin", SURE_STRIKE)
    sim = _fight(monkeypatch, cleric, goblin)
    slotted = {"Cure Wounds", "Guiding Bolt", "Mind Spike"}
    assert slotted <= {row.name for row in usable_actions(sim, cleric)}
    cleric["spell_slots"] = {level: 0 for level in cleric["spell_slots"]}
    assert not slotted & {row.name for row in usable_actions(sim, cleric)}
    use = HealThenWeakest()(sim, cleric)
    assert use is not None
    assert use.option.name not in slotted


def test_a_damage_type_left_to_choose_is_skipped_and_counted(monkeypatch):
    # Divine Spark's harm deals Necrotic or Radiant, as its user chooses.
    cleric = _cleric()
    goblin = _monster("Goblin", SURE_STRIKE)
    sim = _fight(monkeypatch, cleric, goblin)
    tactic = HealThenWeakest()
    use = tactic(sim, cleric)
    assert use is not None
    assert use.option.name != "Divine Spark: harm"
    assert tactic.skipped["Divine Spark: harm"] == 1


def test_an_attack_on_a_target_with_no_armor_class_hits():
    # Nothing to miss against: 5.5, and a 20's second 1d6, 3.5 / 20 = 0.175.
    target = _player("No AC", hp=20)
    target["ac"] = None
    sure_row = _only_row(_monster("A", SURE_STRIKE))
    assert expected_damage(sure_row, target) == pytest.approx(5.675)


def test_an_incapacitated_creature_uses_nothing(monkeypatch):
    # Stunned gives Incapacitated: no action, Bonus Action or Reaction. The
    # Goblin's Dexterity 14 puts its turn first.
    goblin = _monster("Goblin", SURE_STRIKE)
    sim = _fight(monkeypatch, _player("Hero", hp=20), goblin)
    assert sim.fight.current_turn_group() == [goblin]
    assert HealThenWeakest()(sim, goblin) is not None
    goblin["conditions"] = ["Stunned"]
    assert HealThenWeakest()(sim, goblin) is None


def test_nothing_usable_gives_none(monkeypatch):
    unarmed = _monster("Unarmed")
    armed = _monster("Armed", SURE_STRIKE)
    dying = _player("Dying", hp=0)
    sim = _fight(monkeypatch, dying, unarmed, armed)
    tactic = HealThenWeakest()
    # No Action that rolls anything; and no enemy that's up to use one on.
    assert tactic(sim, unarmed) is None
    assert tactic(sim, armed) is None


def test_has_damage_action_needs_a_damaging_action():
    # A healing Action isn't one; an attack that deals damage is.
    mender = _monster("Mender", MEND)
    armed = _monster("Armed", SURE_STRIKE)
    sim = new_fight([mender, armed])
    assert not has_damage_action(sim, mender)
    assert has_damage_action(sim, armed)


def _only_row(monster: dict):
    rows = [row for row in usable_actions(new_fight([monster]), monster) if row.rolls]
    assert len(rows) == 1
    return rows[0]
