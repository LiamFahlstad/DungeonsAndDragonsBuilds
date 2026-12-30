"""Simulated fights played to their end and summed into a report
(combat/simulation/runner.py).

Expected values come from the 2024 rules and hand arithmetic: Initiative is
a d20 plus the Dexterity modifier (a tie, with nobody to ask, to the higher
Dexterity, then the one listed first); an attack roll hits when d20 + its
bonus is at least the target's Armor Class, for its damage dice plus its
modifier; a player character at 0 Hit Points is dying (Unconscious, so up no
more), a monster at 0 Hit Points is dead. With every die fixed, every fight
of a batch plays the same."""

import random
from collections import Counter
from dataclasses import fields

import pytest

from builds.characters.y2024_barbarian_berserker_ymira_skullcrusher import (
    Y2024BarbarianBerserkerYmiraSkullcrusherCharacterBuilder as Ymira,
)
from builds.characters.y2024_fighter_champion_osric_ironheart import (
    Y2024FighterChampionOsricIronheartCharacterBuilder as Osric,
)
from builds.characters.y2024_rogue_arcane_trickster_thum_schtock import (
    Y2024RogueArcaneTricksterThumSchtockCharacterBuilder as Thum,
)
from combat.encounters.basic_stat_blocks import Priest
from combat.encounters.config import CombatantSpec, EncounterSpec
from combat.encounters.party_allies import mark_encounter_ally
from combat.fight.fight import Fight
from combat.fight.stats import _default_stats
from combat.fight.new_combatant import combatant_from_stat_block
from combat.simulation.runner import (
    NotSimulated,
    Outcome,
    Report,
    outcome_of,
    play_fight,
    play_run,
    run_batch,
    run_batch_in_parallel,
    run_seed,
)
from combat.simulation.setup import FightSetup
from combat.simulation.tactics import HealThenAttack
from combat.simulation.targets import DEFAULT_TARGETS
from combat.simulation import turn
from combat.simulation.turn import ASKER_POLICIES
from combat_effects.combat_effect import CombatDamage
from content.monsters.cr_0.monsters import GoblinWarrior
from engine.character.character import Character
from engine.creatures.monster_abilities.attacks import MeleeAttack
from engine.creatures.monster_abilities.saving_throws import SavingThrowEffect
from rules.abilities import Ability
from rules.damage import DamageType
from tests._builds import build

# +10 to hit for 1d6 + 2: with a d20 of 11, 21 hits Armor Class 12 or 15,
# for 6 + 2 = 8 at the highest face.
SURE_STRIKE = MeleeAttack(
    name="Sure Strike",
    attack_bonus=10,
    damage=(CombatDamage("1d6 + 2", DamageType.SLASHING),),
)
# A save with no DC: the tactic can't judge it, and passes it over.
NO_DC_BREATH = SavingThrowEffect(
    name="Breath",
    ability=Ability.CONSTITUTION,
    dc=None,
    damage=(CombatDamage("4d6", DamageType.FIRE),),
)
LIMIT = 20
# A Rogue with Sneak Attack, which the Asker declines. Built once.
THUM = Thum().build()
# A Barbarian: Rage, a Bonus Action, lasts 10 minutes (100 rounds). Built once.
YMIRA = Ymira().build()
WEI = build("Y2024MonkOpenHandWeiStonefistCharacterBuilder")


def _fixed_dice(monkeypatch):
    """Every d20 shows 11, every other die its highest face."""
    monkeypatch.setattr(random, "randint", lambda low, high: 11 if high == 20 else high)


def _monster(name: str, *actions, hp: int = 10) -> dict:
    """A Goblin Warrior (Dexterity 14, AC 15) called `name`, with `actions`
    for its Actions."""
    monster = combatant_from_stat_block(GoblinWarrior())
    monster["name"] = name
    monster["hp"] = hp
    monster["actions"] = list(actions)
    return monster


def _player(name: str, *, hp: int) -> dict:
    """A player character with nothing to use (AC 12, Dexterity 10)."""
    return {
        "name": name,
        "hp": hp,
        "max_hp": hp,
        "temp_hp": 0,
        "ac": 12,
        "_is_player": True,
        "conditions": [],
        "Ability Scores": {"DEX": 10},
        "stats": _default_stats(),
    }


def test_the_monsters_win_once_the_party_is_down(monkeypatch):
    # The Goblin's 13 goes before Hanna's 11. Its hits take her 20 Hit
    # Points to 12, 4, then 0 in round 3: dying, she is down.
    _fixed_dice(monkeypatch)
    hanna = _player("Hanna", hp=20)
    played = play_fight(
        [hanna, _monster("Goblin", SURE_STRIKE)], LIMIT, DEFAULT_TARGETS
    )
    assert played.outcome == Outcome.MONSTERS_WON
    assert played.rounds == 3
    assert hanna["hp"] == 0


def test_the_party_wins_once_the_monsters_are_down(monkeypatch):
    # A tie at 13, the ally listed first. Its hits take the Foe's 10 Hit
    # Points to 2, then 0 in round 2: dead.
    _fixed_dice(monkeypatch)
    friend = mark_encounter_ally(_monster("Friend", SURE_STRIKE))
    foe = _monster("Foe", hp=10)
    played = play_fight([friend, foe], LIMIT, DEFAULT_TARGETS)
    assert played.outcome == Outcome.PARTY_WON
    assert played.rounds == 2


def test_a_fight_that_cannot_end_times_out_at_the_round_limit(monkeypatch):
    _fixed_dice(monkeypatch)
    played = play_fight(
        [_player("Hanna", hp=20), _monster("Unarmed")], 3, DEFAULT_TARGETS
    )
    assert played.outcome == Outcome.TIMED_OUT
    assert played.rounds == 3


def test_the_report_sums_its_fights(monkeypatch):
    # Each fight as in the first test, Hanna at 10 Hit Points: the Dragon
    # passes its Breath over and hits for 8, twice, so she drops in round 2.
    _fixed_dice(monkeypatch)
    report = Report(HealThenAttack.name, HealThenAttack.policies)
    for _ in range(2):
        combatants = [
            _player("Hanna", hp=10),
            _monster("Dragon", NO_DC_BREATH, SURE_STRIKE),
        ]
        report.add(play_fight(combatants, LIMIT, DEFAULT_TARGETS))
    assert report.runs == 2
    assert report.monster_wins == 2
    assert report.rounds == [2, 2]
    assert report.not_simulated.skipped == {"Breath": 2 + 2}
    assert report.drops_to_0["Hanna"] == 2
    # Dying, not dead: no death and no wipe-out.
    assert report.deaths["Hanna"] == 0
    assert report.wipe_outs == 0


def test_every_player_dead_is_a_wipe_out(monkeypatch):
    # Instant Death: Hanna, at 4 of 4 Hit Points, takes 8; the 4 left over
    # once she is at 0 equal her Hit Point maximum, so she dies.
    _fixed_dice(monkeypatch)
    report = Report(HealThenAttack.name, HealThenAttack.policies)
    combatants = [_player("Hanna", hp=4), _monster("Goblin", SURE_STRIKE)]
    report.add(play_fight(combatants, LIMIT, DEFAULT_TARGETS))
    assert report.monster_wins == 1
    assert report.deaths["Hanna"] == 1
    assert report.wipe_outs == 1


def test_a_player_left_dying_is_no_wipe_out(monkeypatch):
    # The Goblin hits the weakest first: Hanna, who dies as above. Then
    # Kivi's 20 Hit Points go to 12, 4 and 0, with 4 left over, under her
    # maximum: she is dying, and the fight is over without a wipe-out.
    _fixed_dice(monkeypatch)
    report = Report(HealThenAttack.name, HealThenAttack.policies)
    combatants = [
        _player("Hanna", hp=4),
        _player("Kivi", hp=20),
        _monster("Goblin", SURE_STRIKE),
    ]
    report.add(play_fight(combatants, LIMIT, DEFAULT_TARGETS))
    assert report.monster_wins == 1
    # Every player character is a key, so a report can say who they are.
    assert dict(report.deaths) == {"Hanna": 1, "Kivi": 0}
    assert report.wipe_outs == 0


@pytest.mark.parametrize("player_hp", [0, 5])
def test_both_sides_down_is_the_monsters_win(player_hp):
    # A dying player (0 Hit Points) is down like a dead monster; with the
    # player up, the party wins.
    player = _player("Hanna", hp=player_hp)
    player["max_hp"] = 20
    if player_hp == 0:
        player["conditions"] = ["Unconscious"]
    monster = _monster("Goblin", hp=0)
    expected = Outcome.MONSTERS_WON if player_hp == 0 else Outcome.PARTY_WON
    assert outcome_of(Fight(characters=[player, monster])) == expected


def _road() -> FightSetup:
    return FightSetup(
        characters=[Osric().build()],
        party_allies=[],
        ally_names=[],
        encounter=EncounterSpec(
            id="road",
            title="The Road",
            monsters=[CombatantSpec(GoblinWarrior, count=2)],
        ),
    )


def test_the_same_seed_gives_the_same_report():
    setup = _road()
    one = run_batch(setup, runs=5, seed=7)
    assert run_batch(setup, runs=5, seed=7) == one
    assert run_batch(setup, runs=5, seed=8) != one


def test_on_run_is_told_after_each_fight_how_many_are_played():
    played: list[int] = []
    run_batch(_road(), runs=3, seed=7, on_run=played.append)
    assert played == [1, 2, 3]


def test_a_batch_reports_its_rules_and_sums_what_it_left(monkeypatch):
    # Thum against a Priest, whose stat block has no damaging Action the
    # tactic can use. With every die fixed both fights play the same, so
    # two runs decline exactly twice the Sneak Attacks one does (offered
    # with a condition the core couldn't check).
    _fixed_dice(monkeypatch)
    setup = _chapel()
    one = run_batch(setup, runs=1, seed=1)
    two = run_batch(setup, runs=2, seed=1)
    assert one.policies == (
        ASKER_POLICIES + HealThenAttack.policies + DEFAULT_TARGETS.texts
    )
    assert one.tactic == HealThenAttack.name
    assert one.not_simulated.nothing_to_use == ["Priest"]
    sneak_attacks = one.not_simulated.declined["Sneak Attack"]
    assert sneak_attacks > 0
    assert two.not_simulated.declined["Sneak Attack"] == 2 * sneak_attacks
    assert two.runs == 2


def test_a_batch_sums_the_triggers_accepted(monkeypatch):
    # The same fights with every trigger accepted (the policy is
    # test_turn.py's): two runs accept twice the Sneak Attacks one does.
    _fixed_dice(monkeypatch)
    monkeypatch.setattr(turn, "accepts_trigger", lambda firing: True)
    one = run_batch(_chapel(), runs=1, seed=1)
    two = run_batch(_chapel(), runs=2, seed=1)
    sneak_attacks = one.triggers_accepted["Sneak Attack"]
    assert sneak_attacks > 0
    assert two.triggers_accepted["Sneak Attack"] == 2 * sneak_attacks
    assert two.not_simulated.declined["Sneak Attack"] == 0


def test_a_batch_counts_the_bonus_actions_used(monkeypatch):
    # Ymira against a Priest, which has no damaging Action: she Rages on
    # her first turn, and her Rage outlasts a fight of at most 20 rounds,
    # so once a fight.
    _fixed_dice(monkeypatch)
    one = run_batch(_chapel(YMIRA), runs=1, seed=1)
    two = run_batch(_chapel(YMIRA), runs=2, seed=1)
    assert one.bonus_actions_used == {"Rage": 1}
    assert two.bonus_actions_used == {"Rage": 2}


def _chapel(character: Character = THUM) -> FightSetup:
    """A player character, Thum unless given, against a Priest."""
    return FightSetup(
        characters=[character],
        party_allies=[],
        ally_names=[],
        encounter=EncounterSpec(
            id="chapel", title="The Chapel", monsters=[CombatantSpec(Priest)]
        ),
    )


@pytest.mark.parametrize("runs, round_limit", [(0, LIMIT), (1, 0)])
def test_a_batch_needs_a_run_and_a_round(runs, round_limit):
    with pytest.raises(ValueError):
        run_batch(_road(), runs=runs, seed=1, round_limit=round_limit)


def test_a_batch_in_parallel_reports_what_one_process_does():
    # Each fight is seeded by its own number, so how the fights are shared
    # out doesn't change them, and they're summed in their order.
    alone = run_batch(_road(), runs=3, seed=7)
    shared = run_batch_in_parallel(_road, workers=2, runs=3, seed=7)
    assert shared == alone


def test_a_batch_counts_the_bonus_actions_after_the_action(monkeypatch):
    # A Monk against a Priest: Flurry of Blows after its Action. The dice are
    # fixed, so each fight takes as many turns.
    _fixed_dice(monkeypatch)
    one = run_batch(_chapel(WEI), runs=1, seed=1)
    two = run_batch(_chapel(WEI), runs=2, seed=1)
    flurries = one.bonus_actions_used["Flurry of Blows"]
    assert flurries > 0
    assert two.bonus_actions_used["Flurry of Blows"] == 2 * flurries


def test_a_batch_counts_the_bonus_actions_that_heal():
    # A Fighter against six Goblin Warriors: at half his Hit Points or fewer
    # he uses Second Wind, 3 uses at most, down to under half of them (1).
    setup = FightSetup(
        characters=[Osric().build()],
        party_allies=[],
        ally_names=[],
        encounter=EncounterSpec(
            id="horde",
            title="The Horde",
            monsters=[CombatantSpec(GoblinWarrior, count=6)],
        ),
    )
    report = run_batch(setup, runs=4, seed=7)
    assert 0 < report.bonus_actions_used["Second Wind"] <= 4 * 2


def test_a_fight_of_a_batch_plays_the_same_alone():
    # Fight 2 of a batch seeded 7 is seeded for itself, not by fight 1.
    setup = _road()
    batch = run_batch(setup, runs=2, seed=7)
    assert batch.rounds[1] == play_run(setup, 7, 2, LIMIT, DEFAULT_TARGETS).rounds[0]


def test_a_batch_in_parallel_needs_a_worker():
    with pytest.raises(ValueError):
        run_batch_in_parallel(_road, workers=0, runs=1, seed=1)


def test_merging_reports_sums_every_count():
    def one(name: str, outcome: Outcome, rounds: int) -> Report:
        return Report(
            tactic="t",
            policies=(),
            outcomes=Counter({outcome: 1}),
            wipe_outs=int(outcome == Outcome.MONSTERS_WON),
            deaths=Counter({"Ann": int(outcome == Outcome.MONSTERS_WON), "Bo": 0}),
            drops_to_0=Counter({"Ann": 1, name: 1}),
            rounds=[rounds],
            bonus_actions_used=Counter({"Rage": 1}),
            triggers_accepted=Counter({"Topple": 2}),
            not_simulated=NotSimulated(
                declined=Counter({"Shield": 1}),
                refused=Counter({"Cast Bless": 1}),
                skipped=Counter({"Breath": 1}),
                prompts=Counter({"Firing": 1}),
            ),
        )

    report = one("Goblin", Outcome.PARTY_WON, 3)
    report.merge(one("Worg", Outcome.MONSTERS_WON, 5))
    assert report.outcomes == {Outcome.PARTY_WON: 1, Outcome.MONSTERS_WON: 1}
    assert report.wipe_outs == 1
    # Bo never died, and is still a player character (a key).
    assert dict(report.deaths) == {"Ann": 1, "Bo": 0}
    assert report.drops_to_0 == {"Ann": 2, "Goblin": 1, "Worg": 1}
    assert report.rounds == [3, 5]
    assert report.bonus_actions_used == {"Rage": 2}
    assert report.triggers_accepted == {"Topple": 4}
    assert report.not_simulated == NotSimulated(
        declined=Counter({"Shield": 2}),
        refused=Counter({"Cast Bless": 2}),
        skipped=Counter({"Breath": 2}),
        prompts=Counter({"Firing": 2}),
    )
    # Every count of a report is one this test merges: a new one is merged
    # (and tested here) too. The tactic, the policies and the combatants
    # with nothing to use are the batch's, not summed.
    assert {f.name for f in fields(Report)} == {
        "tactic",
        "policies",
        "outcomes",
        "wipe_outs",
        "deaths",
        "drops_to_0",
        "stats",
        "rounds",
        "bonus_actions_used",
        "triggers_accepted",
        "not_simulated",
    }
    assert {f.name for f in fields(NotSimulated)} == {
        "declined",
        "refused",
        "skipped",
        "prompts",
        "nothing_to_use",
        "one_attack",
    }


def test_each_fight_of_a_batch_has_its_own_seed():
    assert run_seed(7, 1) != run_seed(7, 2)
    assert run_seed(7, 1) != run_seed(8, 1)
    assert run_seed(7, 2) == run_seed(7, 2)
