"""A monster's Multiattack in the simulator (combat/simulation/tactics.py's
MULTIATTACK_POLICY): when it's used, whom each attack goes on, and how many
it makes.

Every die shows its highest face but a d20, which shows 10, so Sure Strike
(+10, 1d6 + 2) always hits here and deals 8. What the tactic expects on
average, by hand, against Armor Class 12: Sure Strike hits on 2-20, 19/20 *
5.5 = 5.225, and a 20's second 1d6 adds 3.5 / 20 = 0.175: 5.4. Wild Swing
(+0, 2d6 + 2) hits on 12-20, 9/20 * 9 = 4.05, and 7 / 20 = 0.35: 4.4. A DC
13 save made with +0 fails on 1-12, 12/20: 4d6 (14) is 8.4, 2d6 (7) is 4.2.
A hit on a dying creature from within 5 feet is a Critical Hit: two failed
Death Saving Throws."""

import random

import pytest

from builds.characters.y2024_fighter_champion_osric_ironheart import (
    Y2024FighterChampionOsricIronheartCharacterBuilder as Osric,
)
from builds.characters.y2024_paladin_devotion_edmund import (
    Y2024PaladinDevotionEdmundCharacterBuilder as Edmund,
)
from combat.encounters.config import CombatantSpec, EncounterSpec
from combat.fight.health import DYING, death_state
from combat.fight.new_combatant import (
    combatant_from_character,
    combatant_from_stat_block,
)
from combat.simulation.runner import left_out_of, play_fight
from combat.simulation.setup import FightSetup
from combat.simulation.tactics import HealThenAttack, best_action_damage
from combat.simulation.targets import TargetChooser, TargetPolicies
from combat.simulation.turn import (
    SimulatedFight,
    new_fight,
    start,
    take_turn,
)
from combat_effects.combat_effect import CombatDamage
from content.monsters.cr_0.monsters import GoblinWarrior
from content.monsters.cr_1.monsters import GoblinBoss
from content.monsters.cr_8.monsters import Hydra
from engine.creatures.monster_abilities import (
    AttackSet,
    MeleeAttack,
    MonsterAbility,
    Multiattack,
    SavingThrowEffect,
)
from rules.abilities import Ability
from rules.damage import DamageType

OSRIC = Osric().build()
EDMUND = Edmund().build()

SURE_STRIKE = MeleeAttack(
    name="Sure Strike",
    attack_bonus=10,
    damage=(CombatDamage("1d6 + 2", DamageType.SLASHING),),
)
WILD_SWING = MeleeAttack(
    name="Wild Swing",
    attack_bonus=0,
    damage=(CombatDamage("2d6 + 2", DamageType.BLUDGEONING),),
)


@pytest.fixture(autouse=True)
def _fixed_dice(monkeypatch):
    monkeypatch.setattr(random, "randint", lambda low, high: 10 if high == 20 else high)


def _save(name: str, dice: str) -> SavingThrowEffect:
    return SavingThrowEffect(
        name=name,
        ability=Ability.CONSTITUTION,
        dc=13,
        damage=(CombatDamage(dice, DamageType.FIRE),),
    )


def _multiattack(*attacks: AttackSet) -> Multiattack:
    return Multiattack(creature_name="ogre", attacks=attacks)


def _ogre(*actions: MonsterAbility, hp: int = 50) -> dict:
    ogre = combatant_from_stat_block(GoblinWarrior())
    ogre["name"] = "Ogre"
    ogre["hp"] = ogre["max_hp"] = hp
    ogre["actions"] = list(actions)
    ogre["bonus_actions"] = []
    return ogre


def _dummy(name: str = "Bo", hp: int = 100) -> dict:
    """A player character with nothing to use: AC 12, +0 to saves."""
    return {
        "name": name,
        "hp": hp,
        "max_hp": 100,
        "temp_hp": 0,
        "ac": 12,
        "_is_player": True,
        "conditions": [],
        "death_saves_fail": 0,
        "Ability Scores": {"DEX": 10, "CON": 10},
        "Saving Throws": {"CON": 0},
    }


def _tactic(finish_dying: bool = False) -> HealThenAttack:
    return HealThenAttack(TargetChooser(TargetPolicies(finish_dying=finish_dying)))


def _made(ogre: dict, *others: dict) -> list[str]:
    """The names of the attacks ogre chooses on its turn, none of them made:
    so its enemies are as they were for each."""
    sim = new_fight([ogre, *others])
    tactic = _tactic()
    names: list[str] = []
    use = tactic(sim, ogre)
    while use is not None:
        names.append(use.option.name)
        use = tactic.next_attack(sim, ogre)
    return names


def _turn_of(ogre: dict, *others: dict, finish_dying: bool) -> SimulatedFight:
    """ogre's turn, played."""
    sim = new_fight([ogre, *others])
    start(sim)
    while sim.fight.current_turn_group()[0] is not ogre:
        take_turn(sim, lambda sim, actor: None)
    tactic = _tactic(finish_dying)
    take_turn(sim, tactic, next_attack=tactic.next_attack)
    return sim


def test_it_makes_every_attack():
    two = _multiattack(AttackSet(2, ("Sure Strike",)))
    assert _made(_ogre(two, SURE_STRIKE), _dummy()) == ["Sure Strike"] * 2


def test_each_attack_is_the_best_it_can_be():
    either = _multiattack(AttackSet(2, ("Wild Swing", "Sure Strike")))
    ogre = _ogre(either, WILD_SWING, SURE_STRIKE)
    assert _made(ogre, _dummy()) == ["Sure Strike"] * 2


def test_a_mix_makes_each_of_its_attacks():
    mix = _multiattack(AttackSet(1, ("Wild Swing",)), AttackSet(2, ("Sure Strike",)))
    assert _made(_ogre(mix, WILD_SWING, SURE_STRIKE), _dummy()) == [
        "Sure Strike",
        "Sure Strike",
        "Wild Swing",
    ]


def test_an_action_worth_more_than_all_its_attacks_is_used_instead():
    # Twice 4.4 is 8.8: more than a 4d6 breath's 8.4, less than a 6d6 one's
    # 12.6.
    two = _multiattack(AttackSet(2, ("Wild Swing",)))
    weak, strong = _save("Breath", "4d6"), _save("Breath", "6d6")
    assert _made(_ogre(two, WILD_SWING, weak), _dummy()) == ["Wild Swing"] * 2
    assert _made(_ogre(two, WILD_SWING, strong), _dummy()) == ["Breath"]


def test_a_mix_is_worth_all_its_attacks_together():
    # 5.4 + 4.4 is 9.8, more than the breath's 8.4; one alone is less.
    mix = _multiattack(AttackSet(1, ("Sure Strike",)), AttackSet(1, ("Wild Swing",)))
    ogre = _ogre(mix, SURE_STRIKE, WILD_SWING, _save("Breath", "4d6"))
    assert _made(ogre, _dummy()) == ["Sure Strike", "Wild Swing"]


def test_an_action_worth_the_same_gives_way_to_multiattack():
    two = _multiattack(AttackSet(2, ("Spit",)))
    ogre = _ogre(_save("Breath", "4d6"), two, _save("Spit", "2d6"))
    assert _made(ogre, _dummy()) == ["Spit"] * 2


@pytest.mark.parametrize("hp, attacks", [(50, 5), (41, 5), (40, 4), (11, 2), (10, 1)])
def test_a_swarm_attacks_as_often_as_its_hit_points_say(hp, attacks):
    swarm = _multiattack(AttackSet(5, ("Sure Strike",), hp_each=10))
    ogre = _ogre(swarm, SURE_STRIKE, hp=hp)
    assert _made(ogre, _dummy()) == ["Sure Strike"] * attacks


def test_a_swarm_attack_its_hit_points_rule_out_adds_no_worth():
    # At 10 Hit Points it makes one 4.4 swing: the breath's 8.4 is better.
    swarm = _multiattack(AttackSet(5, ("Wild Swing",), hp_each=10))
    ogre = _ogre(swarm, WILD_SWING, _save("Breath", "4d6"), hp=10)
    assert _made(ogre, _dummy()) == ["Breath"]


def test_a_multiattack_not_in_its_fields_makes_one_attack():
    freeform = MonsterAbility("Multiattack", "The ogre makes two Sure Strike attacks.")
    assert _made(_ogre(freeform, SURE_STRIKE), _dummy()) == ["Sure Strike"]


def test_an_incapacitated_monster_makes_no_further_attack():
    two = _multiattack(AttackSet(2, ("Sure Strike",)))
    ogre = _ogre(two, SURE_STRIKE)
    sim = new_fight([ogre, _dummy()])
    tactic = _tactic()
    assert tactic(sim, ogre) is not None
    ogre["conditions"].append("Stunned")
    assert tactic.next_attack(sim, ogre) is None


def test_attacks_one_monster_left_are_not_the_next_ones():
    two = _multiattack(AttackSet(2, ("Sure Strike",)))
    ogre, other = _ogre(two, SURE_STRIKE), _ogre(SURE_STRIKE)
    other["name"] = "Other"
    sim = new_fight([ogre, other, _dummy()])
    tactic = _tactic()
    assert tactic(sim, ogre) is not None  # and it leaves one attack unmade
    assert tactic(sim, other) is not None
    assert tactic.next_attack(sim, other) is None


def test_the_next_attack_goes_on_another_enemy_once_the_first_drops():
    two = _multiattack(AttackSet(2, ("Sure Strike",)))
    osric, edmund = combatant_from_character(OSRIC), combatant_from_character(EDMUND)
    osric["hp"], edmund["hp"] = 5, 20
    _turn_of(_ogre(two, SURE_STRIKE), osric, edmund, finish_dying=False)
    assert death_state(osric) == DYING
    assert osric["death_saves_fail"] == 0
    assert edmund["hp"] == 12


def test_the_next_attack_finishes_the_enemy_the_first_dropped():
    two = _multiattack(AttackSet(2, ("Sure Strike",)))
    osric, edmund = combatant_from_character(OSRIC), combatant_from_character(EDMUND)
    osric["hp"], edmund["hp"] = 5, 20
    _turn_of(_ogre(two, SURE_STRIKE), osric, edmund, finish_dying=True)
    assert osric["death_saves_fail"] == 2
    assert edmund["hp"] == 20


def test_a_fight_played_by_the_runner_makes_them_all():
    # Two hits of 8 in the one round played.
    two = _multiattack(AttackSet(2, ("Sure Strike",)))
    ogre, osric = _ogre(two, SURE_STRIKE, hp=500), combatant_from_character(OSRIC)
    osric["hp"] = osric["max_hp"] = 40
    play_fight([ogre, osric], 1, TargetPolicies())
    assert osric["stats"]["damage_taken"] == 16


def test_all_its_attacks_are_the_threat_it_is():
    # Two swings, 8.8, threaten more than one Sure Strike, 5.4, or a 4d6
    # breath, 8.4; the breath is its best Action when it's 6d6, 12.6.
    two = _multiattack(AttackSet(2, ("Wild Swing",)))
    bo = _dummy()
    for breath, threat in (("4d6", 8.8), ("6d6", 12.6)):
        ogre = _ogre(two, WILD_SWING, SURE_STRIKE, _save("Breath", breath))
        sim = new_fight([ogre, bo])
        assert best_action_damage(sim, ogre, bo) == pytest.approx(threat)


def test_the_batch_names_who_makes_only_one_attack():
    # A Hydra makes "as many Bite attacks as it has heads", which no field says.
    monsters = [CombatantSpec(Hydra), CombatantSpec(GoblinBoss)]
    setup = FightSetup(
        characters=[OSRIC],
        party_allies=[],
        ally_names=[],
        encounter=EncounterSpec(id="swamp", title="The Swamp", monsters=monsters),
    )
    left_out = left_out_of(setup)
    assert left_out.one_attack == ["Hydra"]
    assert left_out.nothing_to_use == []
