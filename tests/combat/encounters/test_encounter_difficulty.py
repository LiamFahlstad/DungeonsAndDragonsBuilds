"""Encounter difficulty (combat/encounters/difficulty.py) under the 2024 rules.

Expected values come from the 2024 tables, worked by hand:

- XP Budget per Character (Low / Moderate / High): level 1 50/75/100,
  level 3 150/225/400, level 4 250/375/500, level 5 500/750/1,100,
  level 6 600/1,000/1,400, level 10 1,600/2,300/3,100. A party's budget is
  the sum of its members'.
- XP by CR: 1/8 25, 1/4 50, 1/2 100, 1 200, 2 450, 3 700, 6 2,300.
- There is no multiple-monster multiplier: an encounter's XP is the sum of
  its monsters' XP, however many there are.
- This repo's rule: allies' XP offsets the monsters' when the encounter is
  rated; the party still earns the monsters' whole XP.
- This repo's rule: a boss fight is also rated on budgets 1.5x the DMG's,
  rounded up.
"""

import pytest

from combat.encounters.basic_stat_blocks import Priest
from combat.encounters.difficulty import (
    Difficulty,
    PartyThresholds,
    classify_difficulty,
    evaluate_encounter,
    evaluate_encounter_combatants,
    party_thresholds,
)
from content.monsters.cr_0.monsters import GoblinWarrior, Wolf
from rules.numbers import cr_to_xp


def test_mixed_party_against_three_monsters_is_high():
    # 3,700 XP is past the Moderate budget (3,500) and within the High (5,000).
    result = evaluate_encounter([5, 5, 6, 6], ["6", "3", "3"])

    assert result.xp == 2300 + 700 + 700
    assert result.monster_count == 3
    assert result.thresholds == PartyThresholds(low=2200, moderate=3500, high=5000)
    assert result.difficulty == Difficulty.HIGH


def test_one_monster_against_one_character():
    result = evaluate_encounter([3], ["1"])

    # 200 XP for one level 3 (150 / 225 / 400): past Low, within Moderate.
    assert result.xp == 200
    assert result.difficulty == Difficulty.MODERATE


def test_fractional_crs_add_up():
    result = evaluate_encounter([1, 1, 1, 1], ["1/8", "1/4", "1/2"])

    # 175 XP for four level 1s (200 / 300 / 400): within the Low budget.
    assert result.xp == 25 + 50 + 100
    assert result.difficulty == Difficulty.LOW


def test_many_monsters_get_no_multiplier():
    result = evaluate_encounter([10, 10, 10, 10], ["1/4"] * 20)

    assert result.xp == 20 * 50
    assert result.monster_count == 20
    assert result.difficulty == Difficulty.LOW


@pytest.mark.parametrize(
    "xp, expected",
    [
        (0, Difficulty.LOW),
        (50, Difficulty.LOW),
        (51, Difficulty.MODERATE),
        (75, Difficulty.MODERATE),
        (76, Difficulty.HIGH),
        (100, Difficulty.HIGH),
        (101, Difficulty.BEYOND_HIGH),
        (10_000, Difficulty.BEYOND_HIGH),
    ],
)
def test_a_budget_is_the_most_xp_of_its_tier(xp, expected):
    # One level 1 character: budgets 50 / 75 / 100.
    assert classify_difficulty(xp, party_thresholds([1])) == expected


def test_allies_offset_the_monsters_but_not_the_xp_earned():
    # A level-4 party of five: 1,250 / 1,875 / 2,500. CR 6 and CR 3 monsters
    # (3,000 XP, Beyond High) beside a CR 4 ally (1,100 XP): rated on 1,900,
    # High.
    result = evaluate_encounter([4] * 5, ["6", "3"], ally_crs=["4"])

    assert result.xp == 3000
    assert result.ally_xp == 1100
    assert result.net_xp == 1900
    assert result.monsters_difficulty == Difficulty.BEYOND_HIGH
    assert result.difficulty == Difficulty.HIGH


def test_without_allies_both_difficulties_agree():
    result = evaluate_encounter([4] * 5, ["6", "1"])

    assert result.ally_xp == 0
    assert result.net_xp == result.xp
    # 2,500 XP on the High budget (2,500) of five level 4s.
    assert result.difficulty == result.monsters_difficulty == Difficulty.HIGH


def test_a_boss_fight_is_rated_on_budgets_half_again_bigger():
    # Four level-4 characters: 1,000 / 1,500 / 2,000; as a boss fight
    # 1,500 / 2,250 / 3,000. CR 7, CR 3 and CR 1 monsters (2,900 + 700 + 200
    # = 3,800 XP) beside a CR 2 ally (450): rated on 3,350, past both Highs.
    result = evaluate_encounter([4] * 4, ["7", "3", "1"], ally_crs=["2"])

    assert result.net_xp == 3350
    assert result.difficulty == Difficulty.BEYOND_HIGH
    assert result.boss_thresholds == PartyThresholds(low=1500, moderate=2250, high=3000)
    assert result.boss_difficulty == Difficulty.BEYOND_HIGH
    assert result.high_budget_ratio == pytest.approx(3350 / 2000)


def test_a_fight_beyond_high_can_be_only_high_as_a_boss_fight():
    # Four level-4 characters, High 2,000, boss-fight Moderate 2,250 and High
    # 3,000. A CR 7 monster: 2,900 XP, Beyond High by the DMG, High as a boss
    # fight.
    result = evaluate_encounter([4] * 4, ["7"])

    assert result.difficulty == Difficulty.BEYOND_HIGH
    assert result.boss_difficulty == Difficulty.HIGH


def test_boss_fight_thresholds_round_up():
    # One level-1 character: 50 / 75 / 100, times 1.5 is 75 / 112.5 / 150.
    assert party_thresholds([1]).scaled(1.5) == PartyThresholds(
        low=75, moderate=113, high=150
    )


def test_stat_blocks_are_rated_by_their_cr():
    # Two level-1 characters: 100 / 150 / 200. Four CR 1/4 Goblin Warriors
    # (200 XP, High) beside a CR 1/4 Wolf (50 XP): rated on 150, Moderate
    # (on the Moderate budget).
    result = evaluate_encounter_combatants(
        [1, 1], [GoblinWarrior() for _ in range(4)], allies=[Wolf()]
    )

    assert (result.xp, result.ally_xp) == (200, 50)
    assert result.monsters_difficulty == Difficulty.HIGH
    assert result.difficulty == Difficulty.MODERATE


def test_a_stat_block_without_a_cr_is_refused():
    with pytest.raises(ValueError, match="no CR"):
        evaluate_encounter_combatants([1], [Priest()])


@pytest.mark.parametrize(
    "call",
    [
        lambda: evaluate_encounter([5], []),
        lambda: party_thresholds([]),
        lambda: party_thresholds([21]),
        lambda: cr_to_xp("31"),
    ],
    ids=["no monsters", "no characters", "level 21", "CR 31"],
)
def test_impossible_encounters_are_refused(call):
    with pytest.raises(ValueError):
        call()
