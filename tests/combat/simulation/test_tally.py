"""What each combatant did in a simulated fight (combat/simulation/tally.py).

Every die shows its highest face but a d20, which shows the number a test
says. Sure Strike (+10, 1d6 + 2) deals 8 on a hit; a 10 on the d20 makes 20,
which hits Armor Class 20 or lower, and a 1 always misses. Healing Word heals
2d4 plus the caster's modifier and spends a spell slot. Damage counts in full
on a creature it drops, even past its last Hit Point; healing only what was
regained."""

import random

import pytest

from builds.characters.y2024_fighter_champion_osric_ironheart import (
    Y2024FighterChampionOsricIronheartCharacterBuilder as Osric,
)
from combat.fight.cascade import heal_target
from combat.fight.health import ALIVE, death_state, give_temp_hp
from combat.fight.new_combatant import (
    combatant_from_character,
    combatant_from_stat_block,
)
from combat.fight.picker.effect_options import effect_options
from combat.simulation.runner import Outcome, PlayedFight, Report
from combat.simulation.tactics import HealThenAttack
from combat.simulation.tally import Stat, tallied
from combat.simulation.targets import TargetChooser
from combat.simulation.turn import RowUse, SimulatedFight, new_fight, start, use_row
from combat_effects.combat_effect import CombatDamage
from content.monsters.cr_0.monsters import GoblinWarrior
from engine.creatures.monster_abilities import MeleeAttack
from rules.damage import DamageType
from tests._builds import build

OSRIC = Osric().build()
LIFE_CLERIC = build("Y2024_Cleric_Life_PC2")

SURE_STRIKE = MeleeAttack(
    name="Sure Strike",
    attack_bonus=10,
    damage=(CombatDamage("1d6 + 2", DamageType.SLASHING),),
)


def _d20_shows(monkeypatch, face: int):
    monkeypatch.setattr(
        random, "randint", lambda low, high: face if high == 20 else high
    )


def _ogre() -> dict:
    ogre = combatant_from_stat_block(GoblinWarrior())
    ogre["name"] = "Ogre"
    ogre["actions"] = [SURE_STRIKE]
    return ogre


def _fight(*combatants: dict) -> SimulatedFight:
    sim = new_fight(list(combatants))
    start(sim)
    return sim


def _use(sim: SimulatedFight, user: dict, name: str, target: dict):
    [row] = [
        row
        for _, rows in effect_options(user, all_spells=())
        for row in rows
        if row.name == name
    ]
    assert use_row(sim, RowUse(user, row, (target,))) is not None


def test_attacks_hits_and_damage_are_counted(monkeypatch):
    _d20_shows(monkeypatch, 10)
    ogre, osric = _ogre(), combatant_from_character(OSRIC)
    osric["hp"] = 13
    sim = _fight(ogre, osric)
    _use(sim, ogre, "Sure Strike", osric)  # 13 - 8 = 5
    _d20_shows(monkeypatch, 1)
    _use(sim, ogre, "Sure Strike", osric)  # a miss
    _d20_shows(monkeypatch, 10)
    _use(sim, ogre, "Sure Strike", osric)  # 5 - 8: it drops, and all 8 count
    theirs = sim.hooks.tally.stats_of(ogre)
    assert theirs[Stat.ATTACKS] == 3
    assert theirs[Stat.HITS] == 2
    assert theirs[Stat.DAMAGE_DEALT] == 16
    assert theirs[Stat.KNOCKOUTS] == 1
    assert theirs[Stat.DROPS] == 0
    his = sim.hooks.tally.stats_of(osric)
    assert his[Stat.DAMAGE_TAKEN] == 16
    assert his[Stat.DROPS] == 1
    assert his[Stat.ATTACKS] == 0
    _use(sim, ogre, "Sure Strike", osric)  # at 0 Hit Points, and it stays there
    assert sim.hooks.tally.stats_of(ogre)[Stat.HELPED_UP] == 0


def test_healing_a_creature_at_0_hit_points_helps_it_up(monkeypatch):
    _d20_shows(monkeypatch, 10)
    cleric, osric = (combatant_from_character(c) for c in (LIFE_CLERIC, OSRIC))
    ogre = _ogre()
    osric["hp"] = 1
    sim = _fight(ogre, osric, cleric)
    _use(sim, ogre, "Sure Strike", osric)
    _use(sim, cleric, "Healing Word", osric)
    assert death_state(osric) == ALIVE
    healed = osric["hp"]
    cleric["action_uses"] = {}
    cleric["slot_spent_this_turn"] = False
    _use(sim, cleric, "Healing Word", osric)  # he is up already
    cleric["action_uses"] = {}
    _use(sim, cleric, "Sacred Flame", ogre)  # a cantrip: no slot, no attack roll
    hers = sim.hooks.tally.stats_of(cleric)
    assert hers[Stat.HELPED_UP] == 1
    assert hers[Stat.SPELL_SLOTS] == 2
    assert hers[Stat.HEALING_DONE] == osric["hp"] > healed
    assert hers[Stat.ATTACKS] == 0
    assert sim.hooks.tally.stats_of(osric)[Stat.HEALING_RECEIVED] == osric["hp"]


def test_a_triggered_row_s_attack_is_counted_once(monkeypatch):
    # As a trigger uses it: through the hooks, not the turn's use_row.
    _d20_shows(monkeypatch, 10)
    ogre, osric = _ogre(), combatant_from_character(OSRIC)
    sim = _fight(ogre, osric)
    [row] = [
        row
        for _, rows in effect_options(ogre, all_spells=())
        for row in rows
        if row.name == "Sure Strike"
    ]
    assert sim.hooks.apply_row(ogre, osric, row, None, ())
    assert sim.hooks.tally.attacks == {"Ogre": 1}


def test_an_attack_inside_another_row_s_collection_is_counted_once(monkeypatch):
    _d20_shows(monkeypatch, 10)
    ogre, osric = _ogre(), combatant_from_character(OSRIC)
    sim = _fight(ogre, osric)
    tally = sim.hooks.tally
    with tallied(sim.step, sim.hooks, tally, osric, [ogre], ask=False):
        _use(sim, ogre, "Sure Strike", osric)
    assert tally.attacks == {"Ogre": 1}


def test_getting_up_by_oneself_helps_nobody_up():
    osric = combatant_from_character(OSRIC)
    sim = _fight(_ogre(), osric)
    osric["hp"] = 0
    tally = sim.hooks.tally
    with tallied(sim.step, sim.hooks, tally, osric, [osric], ask=False):
        heal_target(sim.step, osric, 5, osric)
    assert death_state(osric) == ALIVE
    assert not tally.helped_up


def test_temporary_hit_points_count_for_who_gave_them():
    ogre, osric = _ogre(), combatant_from_character(OSRIC)
    sim = _fight(ogre, osric)
    give_temp_hp(osric, 7, source=ogre)
    assert sim.hooks.tally.stats_of(ogre)[Stat.TEMP_HP_GIVEN] == 7
    assert sim.hooks.tally.stats_of(osric)[Stat.TEMP_HP_GIVEN] == 0


def test_a_report_sums_them_and_gives_damage_per_round(monkeypatch):
    _d20_shows(monkeypatch, 10)
    reports: list[Report] = []
    for hits, rounds in ((2, 3), (1, 1)):
        ogre, osric = _ogre(), combatant_from_character(OSRIC)
        sim = _fight(ogre, osric)
        for _ in range(hits):
            _use(sim, ogre, "Sure Strike", osric)
        tactic = HealThenAttack(TargetChooser())
        report = Report(tactic="", policies=())
        report.add(PlayedFight(sim, tactic, [ogre, osric], Outcome.PARTY_WON, rounds))
        reports.append(report)
    both, second = reports
    both.merge(second)
    assert both.stats["Ogre"][Stat.ATTACKS] == 3
    # 24 damage in 3 + 1 rounds.
    assert both.damage_per_round("Ogre") == pytest.approx(6.0)
    assert both.damage_per_round("Osric Ironheart") == 0
