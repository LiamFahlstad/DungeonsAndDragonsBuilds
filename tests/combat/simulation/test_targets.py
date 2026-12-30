"""Whom a simulated creature attacks (combat/simulation/targets.py): each
target policy's pick, its ties, and what holding a target remembers.

Expected values come from the policies' own sentences and hand arithmetic
(an attack's average damage is its chance to hit times its dice's average,
plus a Critical Hit's extra dice). A creature at 0 Hit Points isn't up."""

import random
from dataclasses import replace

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
from combat.fight.picker.effect_options import effect_options
from combat.simulation import runner
from combat.simulation.runner import run_batch, run_batch_in_parallel
from combat.simulation.setup import FightSetup
from combat.simulation.targets import (
    DEFAULT_TARGETS,
    FINISH_DYING_POLICY,
    SPARE_DYING_POLICY,
    TARGET_POLICY_TEXTS,
    TargetChooser,
    TargetPolicies,
    TargetPolicy,
)
from combat.simulation.tactics import (
    HealThenAttack,
    expected_failures,
    usable_actions,
)
from combat.simulation.turn import (
    AttackDistance,
    RowUse,
    attacks_from_ft,
    new_fight,
    start,
    use_row,
)
from combat_effects.combat_effect import CombatDamage, CombatEffect, CombatHitPoints
from combat_effects.combat_effect import CombatInstances, EffectRoll
from content.monsters.cr_0.monsters import GoblinWarrior
from content.monsters.cr_17.monsters import AdultRedDragon
from engine.creatures.monster_abilities.attacks import MeleeAttack, RangedAttack
from engine.creatures.monster_abilities.attacks import (
    AttackAbility,
    MeleeOrRangedAttack,
)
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
# Three darts of 1d4 + 1 that always hit.
DARTS = MonsterAbility(
    name="Darts",
    description="Three darts hit.",
    combat_effects=(
        CombatEffect(
            name="Darts",
            damage=(CombatDamage("1d4 + 1", DamageType.FORCE),),
            instances=CombatInstances(3),
        ),
    ),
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
    return TargetPolicies(monsters=policy, party=policy, finish_dying=False)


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


# ---- Finishing off the dying ----

# A hit on a creature at 0 Hit Points is one failed Death Saving Throw, a
# Critical Hit two. The dying are Unconscious (Prone too): attack rolls against
# them have Advantage, cancelled from beyond 5 feet by Prone's Disadvantage, a
# hit from within 5 feet is a Critical Hit, and they fail Strength and
# Dexterity saves.


def _dying(name: str, *, failed: int = 0, ac: int = 12) -> dict:
    char = _player(name, hp=0, ac=ac)
    char["conditions"] = ["Unconscious"]
    char["death_saves_fail"] = failed
    char["death_saves_success"] = 0
    return char


def _finisher(
    policy: TargetPolicy = TargetPolicy.WEAKEST, *, finish_dying: bool = True
) -> TargetChooser:
    return TargetChooser(TargetPolicies(policy, policy, finish_dying=finish_dying))


def _attack(kind: type[AttackAbility], name: str, bonus: int) -> AttackAbility:
    damage = (CombatDamage("1d6", DamageType.SLASHING),)
    return kind(name=name, attack_bonus=bonus, damage=damage)


def _breath(ability: Ability, *, half: bool = False) -> SavingThrowEffect:
    return SavingThrowEffect(
        name="Breath",
        ability=ability,
        dc=11,
        damage=(CombatDamage("1d6", DamageType.FIRE),),
        half_on_success=half,
    )


@pytest.mark.parametrize("policy", list(TargetPolicy))
def test_a_monster_finishes_the_dying_enemy_nearest_death_first(policy):
    goblin = _monster("Goblin")
    one, first, second = (
        _dying("One", failed=1),
        _dying("First", failed=2),
        _dying("Second", failed=2),
    )
    sim = new_fight([goblin, _player("Up", hp=1), one, first, second])
    assert _finisher(policy)(sim, goblin) is first


def test_only_the_dying_are_finished_and_only_when_asked():
    goblin, up = _monster("Goblin"), _player("Up")
    dying = _dying("Dying")
    stable = _dying("Stable")
    stable["death_saves_success"] = 3
    dead = _dying("Dead", failed=3)
    everyone = [goblin, stable, dead, dying, up]
    assert _finisher()(new_fight(everyone), goblin) is dying
    assert _finisher(finish_dying=False)(new_fight(everyone), goblin) is up
    assert _finisher()(new_fight([goblin, stable, dead, up]), goblin) is up


def test_a_player_character_does_not_attack_a_dying_ally():
    hanna, goblin = _player("Hanna"), _monster("Goblin")
    sim = new_fight([hanna, _dying("Dying"), goblin])
    assert _finisher()(sim, hanna) is goblin


@pytest.mark.parametrize(
    "action, armor_class, failures",
    [
        # +2 against AC 13: 11-20 hit, 1/2; with Advantage 3/4. Each hit from
        # within 5 feet fails two: 1.5.
        (_attack(MeleeAttack, "Claw", 2), 13, 1.5),
        # From farther away: 1/2, and one more on a 20, 1/20.
        (_attack(RangedAttack, "Bow", 2), 13, 0.55),
        # One that can be made either way is made in melee.
        (_attack(MeleeOrRangedAttack, "Dagger", 2), 13, 1.5),
        # A Dexterity save is failed: one.
        (_breath(Ability.DEXTERITY), 13, 1.0),
        # DC 11 with +0: 1-10 fail, 1/2. Half on a success fails one anyway.
        (_breath(Ability.CONSTITUTION), 13, 0.5),
        (_breath(Ability.CONSTITUTION, half=True), 13, 1.0),
        # Nothing to judge it by.
        (NO_DC_BREATH, 13, None),
    ],
)
def test_the_failed_death_saves_an_action_is_expected_to_cause(
    action, armor_class, failures
):
    dying = _dying("Dying", ac=armor_class)
    dying["Saving Throws"] = {"CON": 0}
    goblin = _monster("Goblin", action)
    [row] = usable_actions(new_fight([goblin, dying]), goblin)
    if failures is None:
        assert expected_failures(row, goblin, dying) is None
    else:
        assert expected_failures(row, goblin, dying) == pytest.approx(failures)


def test_a_monster_s_ranged_spell_is_cast_on_the_dying_from_afar():
    # +5 against AC 15: 10-20 hit, 11/20, and one more failure on a 20, 1/20:
    # 0.6 for each of Scorching Ray's rays, with no Advantage.
    dragon = combatant_from_stat_block(AdultRedDragon())
    [row] = [
        option
        for _, options in effect_options(dragon, all_spells=())
        for option in options
        if option.name.endswith("Scorching Ray")
    ]
    one_ray = replace(row, bonus=5, instances=1, instances_upcast=0)
    dying = _dying("Dying", ac=15)
    assert attacks_from_ft(one_ray, dragon) > 5
    assert expected_failures(one_ray, dragon, dying) == pytest.approx(0.6)


def test_damage_with_no_roll_fails_a_death_save_each_time():
    goblin, dying = _monster("Goblin", DARTS), _dying("Dying")
    [row] = usable_actions(new_fight([goblin, dying]), goblin)
    darts = replace(row, roll=EffectRoll.NONE)
    assert expected_failures(darts, goblin, dying) == 3.0


def test_the_report_says_whether_the_dying_are_finished():
    finishing = TargetPolicies(finish_dying=True).texts
    sparing = TargetPolicies(finish_dying=False).texts
    assert FINISH_DYING_POLICY in finishing and SPARE_DYING_POLICY not in finishing
    assert SPARE_DYING_POLICY in sparing and FINISH_DYING_POLICY not in sparing


def test_the_dying_are_attacked_with_what_fails_the_most_saves():
    # Against AC 12 the bow's 4d8 + 10 deals far more damage, but the claw's
    # hit fails two saves.
    bow = RangedAttack(
        name="Great Bow",
        attack_bonus=5,
        damage=(CombatDamage("4d8 + 10", DamageType.PIERCING),),
    )
    goblin = _monster("Goblin", bow, _attack(MeleeAttack, "Claw", 5))
    dying, up = _dying("Dying"), _player("Up")
    finishing = HealThenAttack(_finisher())(new_fight([goblin, dying, up]), goblin)
    assert finishing is not None and finishing.targets == (dying,)
    assert finishing.option.name == "Claw"
    usual = HealThenAttack(_finisher())(new_fight([goblin, up]), goblin)
    assert usual is not None and usual.option.name == "Great Bow"


@pytest.mark.parametrize(
    "kind, d20s, failed",
    [
        # +5 against AC 12: 7 or more hits. Advantage takes the 10, and the
        # hit is a Critical Hit.
        (MeleeAttack, [2, 10], 2),
        (MeleeAttack, [2, 3], 0),
        # From farther away the first d20 counts alone: 10 hits, for one
        # failure; a 20 is still a Critical Hit; 2 misses, whatever the other
        # shows.
        (RangedAttack, [10, 2], 1),
        (RangedAttack, [20, 2], 2),
        (RangedAttack, [2, 10], 0),
    ],
)
def test_a_hit_on_the_dying_fails_death_saves(monkeypatch, kind, d20s, failed):
    goblin = _monster("Goblin", _attack(kind, "Strike", 5))
    dying = _dying("Dying")
    sim = new_fight([goblin, dying, _player("Up")])
    use = HealThenAttack(_finisher())(sim, goblin)
    assert use is not None and use.targets == (dying,)
    faces = list(d20s)
    monkeypatch.setattr(
        random, "randint", lambda low, high: faces.pop(0) if high == 20 else 1
    )
    use_row(sim, use)
    assert dying["death_saves_fail"] == failed
    # The distance was this attack's alone.
    assert sim.fight.distance_ft(goblin, dying) is None


def test_an_attack_on_a_creature_that_is_up_has_no_known_distance(monkeypatch):
    goblin, up = _monster("Goblin", SURE_STRIKE), _player("Up")
    sim = new_fight([goblin, up])
    seen: list[int | None] = []
    ask = sim.fight.distance_ft

    def spy(attacker, target):
        seen.append(ask(attacker, target))
        return seen[-1]

    monkeypatch.setattr(sim.fight, "distance_ft", spy)
    use = HealThenAttack(_finisher())(sim, goblin)
    assert use is not None
    use_row(sim, use)
    assert seen and set(seen) == {None}


def test_the_distance_known_is_the_attackers_to_its_target_alone():
    goblin, dying, other = _monster("Goblin"), _dying("Dying"), _player("Other")
    sim = new_fight([goblin, dying, other])
    sim.fight.attack_distance = AttackDistance(goblin, dying, 5)
    assert sim.fight.distance_ft(goblin, dying) == 5
    assert sim.fight.distance_ft(other, dying) is None
    assert sim.fight.distance_ft(goblin, other) is None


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


def test_by_default_all_attack_the_weakest_and_monsters_finish_the_dying():
    assert DEFAULT_TARGETS == TargetPolicies(
        TargetPolicy.WEAKEST, TargetPolicy.WEAKEST, finish_dying=True
    )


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
