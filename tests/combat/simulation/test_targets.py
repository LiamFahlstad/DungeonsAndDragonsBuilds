"""Whom a simulated creature attacks (combat/simulation/targets.py): each
target policy's pick, its ties, and what holding a target remembers.

Expected values come from the policies' own sentences and hand arithmetic
(an attack's average damage is its chance to hit times its dice's average,
plus a Critical Hit's extra dice). A creature at 0 Hit Points isn't up."""

import random

import pytest

from builds.characters.y2024_fighter_champion_osric_ironheart import (
    Y2024FighterChampionOsricIronheartCharacterBuilder as Osric,
)
from combat.encounters.config import CombatantSpec, EncounterSpec
from combat.fight.damage import take_damage
from combat.fight.new_combatant import (
    combatant_from_character,
    combatant_from_stat_block,
)
from combat.simulation import runner
from combat.simulation.runner import run_batch, run_batch_in_parallel
from combat.simulation.setup import FightSetup
from combat.simulation.targets import (
    DEFAULT_TARGETS,
    TARGET_POLICY_TEXTS,
    TargetChooser,
    TargetPolicies,
    TargetPolicy,
)
from combat.simulation.tactics import HealThenAttack, usable_actions
from combat.simulation.turn import RowUse, new_fight, start, use_row
from combat_effects.combat_effect import CombatDamage, CombatEffect, CombatHitPoints
from content.monsters.cr_0.monsters import GoblinWarrior
from engine.creatures.monster_abilities.attacks import MeleeAttack
from engine.creatures.monster_abilities.base import MonsterAbility
from engine.creatures.monster_abilities.saving_throws import SavingThrowEffect
from rules.abilities import Ability
from rules.damage import DamageType
from tests._builds import build

# +10 to hit for 1d6 + 2 (5.5 on average). Against AC 12, 2-20 hit: 19/20 *
# 5.5 = 5.225, and a 20's second 1d6, 3.5 / 20 = 0.175. 5.4 in all.
SURE_STRIKE = MeleeAttack(
    name="Sure Strike",
    attack_bonus=10,
    damage=(CombatDamage("1d6 + 2", DamageType.SLASHING),),
)
# +0 to hit for 2d6 + 2 (9 on average). Against AC 12, 12-20 hit: 9/20 * 9 =
# 4.05, and a 20's second 2d6, 7 / 20 = 0.35. 4.4 in all, less than Sure
# Strike. Against AC 2, 2-20 hit: 8.55 + 0.35 = 8.9, more than its 5.4.
WILD_SWING = MeleeAttack(
    name="Wild Swing",
    attack_bonus=0,
    damage=(CombatDamage("2d6 + 2", DamageType.BLUDGEONING),),
)
# +0 to hit for 1: less than either, against any AC.
POKE = MeleeAttack(
    name="Poke", attack_bonus=0, damage=(CombatDamage("1", DamageType.PIERCING),)
)
# A save with no DC, whose damage can't be judged.
NO_DC_BREATH = SavingThrowEffect(
    name="Breath",
    ability=Ability.CONSTITUTION,
    dc=None,
    damage=(CombatDamage("4d6", DamageType.FIRE),),
)
# An Action that heals 4d8 and deals no damage.
MEND = MonsterAbility(
    name="Mend",
    description="The creature heals a creature it touches.",
    combat_effects=(CombatEffect(name="Mend", healing=CombatHitPoints("4d8")),),
)
# A Fighter and a Monk. Built once.
OSRIC = Osric().build()
WEI = build("Y2024MonkOpenHandWeiStonefistCharacterBuilder")


def _monster(name: str, *actions, hp: int = 10) -> dict:
    """A Goblin Warrior called `name` with `actions` for its Actions."""
    monster = combatant_from_stat_block(GoblinWarrior())
    monster["name"] = name
    monster["hp"] = hp
    monster["actions"] = list(actions)
    return monster


def _player(name: str, *, hp: int = 20, ac: int = 12) -> dict:
    """A player character with nothing to use."""
    return {
        "name": name,
        "hp": hp,
        "max_hp": 30,
        "temp_hp": 0,
        "ac": ac,
        "_is_player": True,
        "conditions": [],
        "death_saves_fail": 0,
        "Ability Scores": {"DEX": 10},
        "stats": {"times_downed": 0},
    }


def _both(policy: TargetPolicy) -> TargetPolicies:
    return TargetPolicies(monsters=policy, party=policy)


def _pick(policy: TargetPolicy, attacker: dict, *others: dict) -> dict | None:
    """Whom attacker attacks by `policy`, in a new fight with `others`."""
    return TargetChooser(_both(policy))(new_fight([attacker, *others]), attacker)


def _drop(char: dict):
    """char takes damage enough to drop it to 0 Hit Points, not to kill it."""
    take_damage(char, char["hp"], DamageType.SLASHING.value, None)
    assert char["hp"] == 0


class _Script:
    """Stands in for random.choice: picks the enemies named, in order, and
    keeps the names each was picked from."""

    def __init__(self, *names: str):
        self.names = list(names)
        self.offered: list[list[str]] = []

    def __call__(self, enemies: list[dict]) -> dict:
        self.offered.append([enemy["name"] for enemy in enemies])
        name = self.names.pop(0)
        [picked] = [enemy for enemy in enemies if enemy["name"] == name]
        return picked


@pytest.mark.parametrize("policy", list(TargetPolicy))
def test_only_an_enemy_that_is_up_is_picked(policy):
    goblin, friend = _monster("Goblin"), _monster("Friend", hp=1)
    down, up = _player("Down", hp=0), _player("Up")
    for _ in range(20):
        assert _pick(policy, goblin, friend, down, up) is up
    assert _pick(policy, goblin, friend, down) is None


def test_the_weakest_is_the_first_listed_with_the_fewest_hit_points():
    strong, first, second = (
        _player("Strong", hp=9),
        _player("First", hp=5),
        _player("Second", hp=5),
    )
    weakest = _pick(TargetPolicy.WEAKEST, _monster("Goblin"), strong, first, second)
    assert weakest is first


def test_each_side_follows_its_own_policy():
    # The players: Threat has more Hit Points and hits harder.
    hanna = _player("Hanna")
    small, threat = _monster("Small", POKE, hp=1), _monster("Threat", SURE_STRIKE)
    choose = TargetChooser(TargetPolicies(TargetPolicy.WEAKEST, TargetPolicy.THREAT))
    weak = _player("Weak", hp=1)
    sim = new_fight([hanna, weak, small, threat])
    assert choose(sim, hanna) is threat
    assert choose(sim, small) is weak
    choose = TargetChooser(TargetPolicies(TargetPolicy.THREAT, TargetPolicy.WEAKEST))
    assert choose(sim, hanna) is small


def test_a_random_target_is_picked_anew_for_each_attack():
    # 60 picks of 3: one is missed with a chance of 3 * (2/3)^60, one in ten
    # billion.
    goblin = _monster("Goblin")
    sim = new_fight([goblin, _player("Ann"), _player("Bo"), _player("Cy")])
    choose = TargetChooser(_both(TargetPolicy.RANDOM))

    def picks(seed: int) -> list[str]:
        random.seed(seed)
        return [target["name"] for _ in range(60) if (target := choose(sim, goblin))]

    assert set(picks(1)) == {"Ann", "Bo", "Cy"}
    assert picks(1) == picks(1) != picks(2)


def test_the_biggest_threat_is_judged_by_its_best_action_on_the_attacker():
    sure = _monster("Sure", POKE, SURE_STRIKE, POKE)
    wild = _monster("Wild", WILD_SWING, hp=1)
    # AC 12: 5.4 beats 4.4. AC 2: 8.9 beats 5.4.
    assert _pick(TargetPolicy.THREAT, _player("Armored"), wild, sure) is sure
    assert _pick(TargetPolicy.THREAT, _player("Bare", ac=2), sure, wild) is wild


def test_equal_threats_go_to_the_weakest_then_the_first_listed():
    strong = _monster("Strong", SURE_STRIKE, hp=9)
    first = _monster("First", SURE_STRIKE, hp=5)
    second = _monster("Second", SURE_STRIKE, hp=5)
    hanna = _player("Hanna")
    assert _pick(TargetPolicy.THREAT, hanna, strong, first, second) is first


def test_an_action_that_cannot_be_judged_is_no_threat():
    breath = _monster("Breath", NO_DC_BREATH, hp=1)
    poke = _monster("Poke", POKE)
    hanna = _player("Hanna")
    assert _pick(TargetPolicy.THREAT, hanna, breath, poke) is poke
    # Alone it's still attacked.
    assert _pick(TargetPolicy.THREAT, hanna, breath) is breath


def test_an_enemy_that_has_used_its_action_is_still_a_threat():
    # Osric's Action, spent on his own turn, comes back on his next.
    osric = combatant_from_character(OSRIC)
    hanna = _player("Hanna", hp=1)
    goblin = _monster("Goblin")
    sim = new_fight([osric, hanna, goblin])
    start(sim)
    use_row(sim, RowUse(osric, usable_actions(sim, osric)[0], (goblin,)))
    assert usable_actions(sim, osric) == []
    choose = TargetChooser(_both(TargetPolicy.THREAT))
    other = _monster("Other")
    sim.fight.characters.append(other)
    assert choose(sim, other) is osric


def test_an_action_that_heals_is_no_threat():
    healer = _monster("Healer", MEND)
    poke = _monster("Poke", POKE)
    assert _pick(TargetPolicy.THREAT, _player("Hanna"), healer, poke) is poke


def test_a_held_target_is_kept_while_it_stays_up(monkeypatch):
    goblin, other = _monster("Goblin"), _monster("Other")
    ann, bo = _player("Ann"), _player("Bo")
    sim = new_fight([goblin, other, ann, bo])
    script = _Script("Ann", "Bo")
    monkeypatch.setattr(random, "choice", script)
    choose = TargetChooser(_both(TargetPolicy.HOLD))
    assert choose(sim, goblin) is ann
    # Each attacker holds its own.
    assert choose(sim, other) is bo
    take_damage(ann, 5, DamageType.SLASHING.value, None)
    bo["hp"] = 1
    assert choose(sim, goblin) is ann
    assert choose(sim, other) is bo
    assert script.offered == [["Ann", "Bo"], ["Ann", "Bo"]]


def test_a_held_target_that_drops_is_let_go(monkeypatch):
    goblin, ann, bo = _monster("Goblin"), _player("Ann"), _player("Bo")
    sim = new_fight([goblin, ann, bo])
    script = _Script("Ann", "Bo")
    monkeypatch.setattr(random, "choice", script)
    choose = TargetChooser(_both(TargetPolicy.HOLD))
    assert choose(sim, goblin) is ann
    _drop(ann)
    assert choose(sim, goblin) is bo
    # Back up, Ann isn't gone back to: Bo is held now.
    ann["hp"] = 5
    assert choose(sim, goblin) is bo
    assert script.offered == [["Ann", "Bo"], ["Bo"]]


def test_a_held_target_healed_back_up_is_picked_anew(monkeypatch):
    # Ann drops and is healed between the goblin's turns: up again, she is
    # one of those it picks from, and can be held once more.
    goblin, ann, bo = _monster("Goblin"), _player("Ann"), _player("Bo")
    sim = new_fight([goblin, ann, bo])
    script = _Script("Ann", "Ann", "Bo")
    monkeypatch.setattr(random, "choice", script)
    choose = TargetChooser(_both(TargetPolicy.HOLD))
    assert choose(sim, goblin) is ann
    _drop(ann)
    ann["hp"] = 5
    assert choose(sim, goblin) is ann
    assert choose(sim, goblin) is ann
    assert script.offered == [["Ann", "Bo"], ["Ann", "Bo"]]


def test_a_held_target_that_left_the_fight_is_let_go(monkeypatch):
    goblin, ann, bo = _monster("Goblin"), _player("Ann"), _player("Bo")
    sim = new_fight([goblin, ann, bo])
    monkeypatch.setattr(random, "choice", _Script("Ann", "Bo"))
    choose = TargetChooser(_both(TargetPolicy.HOLD))
    assert choose(sim, goblin) is ann
    sim.fight.characters.remove(ann)
    assert choose(sim, goblin) is bo


def test_no_target_is_picked_with_nothing_to_attack_with(monkeypatch):
    # A picked enemy is held from then on, so none is picked for no attack: a
    # monster has no damaging Bonus Action, and this one no Action either.
    goblin = _monster("Goblin")
    sim = new_fight([goblin, _player("Ann")])
    script = _Script()
    monkeypatch.setattr(random, "choice", script)
    tactic = HealThenAttack(TargetChooser(_both(TargetPolicy.HOLD)))
    assert tactic(sim, goblin) is None
    assert tactic.bonus_action_after(sim, goblin) is None
    assert script.offered == []


def test_a_healing_row_is_not_counted_as_damage_it_cannot_judge():
    goblin = _monster("Goblin", MEND, POKE)
    tactic = HealThenAttack(TargetChooser(_both(TargetPolicy.WEAKEST)))
    use = tactic(new_fight([goblin, _player("Ann")]), goblin)
    assert use is not None and use.option.name == "Poke"
    assert not tactic.skipped


def _gate() -> FightSetup:
    """A Fighter and a Monk against four Goblin Warriors."""
    return FightSetup(
        characters=[OSRIC, WEI],
        party_allies=[],
        ally_names=[],
        encounter=EncounterSpec(
            id="gate",
            title="The Gate",
            monsters=[CombatantSpec(GoblinWarrior, count=4)],
        ),
    )


def test_the_defaults_hold_for_monsters_and_the_weakest_for_the_party():
    assert DEFAULT_TARGETS == TargetPolicies(TargetPolicy.HOLD, TargetPolicy.WEAKEST)


@pytest.mark.parametrize("policy", list(TargetPolicy))
def test_a_batch_plays_and_reports_the_policies_it_is_given(policy):
    # In parallel too: a worker process plays by the policies given, not the
    # default, or its fights would differ.
    targets = _both(policy)
    alone = run_batch(_gate(), runs=2, seed=7, targets=targets)
    assert run_batch(_gate(), runs=2, seed=7, targets=targets) == alone
    shared = run_batch_in_parallel(_gate, workers=2, runs=2, seed=7, targets=targets)
    assert shared == alone
    assert alone.policies[-2:] == (
        f"the monsters' targets ({policy.value}): {TARGET_POLICY_TEXTS[policy]}",
        f"the party's targets ({policy.value}): {TARGET_POLICY_TEXTS[policy]}",
    )


def test_nothing_is_held_over_to_the_next_fight(monkeypatch):
    # Each fight gets a chooser of its own, holding nobody, that follows the
    # policies given.
    targets = TargetPolicies(TargetPolicy.HOLD, TargetPolicy.HOLD)
    made: list[TargetChooser] = []

    def new_chooser(policies: TargetPolicies) -> TargetChooser:
        chooser = TargetChooser(policies)
        assert chooser.held == {}
        made.append(chooser)
        return chooser

    monkeypatch.setattr(runner, "TargetChooser", new_chooser)
    run_batch(_gate(), runs=3, seed=7, targets=targets)
    assert [chooser.policies for chooser in made] == [targets] * 3
    assert all(chooser.held for chooser in made)
