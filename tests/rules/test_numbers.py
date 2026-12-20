"""rules/numbers.py against the 2024 Player's Handbook, Monster Manual and Rules
Glossary. Expected values are copied from the books' tables and text, not
worked out from the code."""

import pytest

from rules.numbers import (
    ALL_LEVELS,
    MAX_ABILITY_MODIFIER,
    MAX_PROFICIENCY_BONUS,
    POINT_BUY_BUDGET,
    STANDARD_ARRAY,
    ability_modifier,
    bloodied_hit_points,
    initiative_score,
    monster_proficiency_bonus,
    point_buy_cost,
    proficiency_bonus,
)

# Character Advancement table: proficiency bonus by level.
PHB_PROFICIENCY_BONUS = {
    **{level: 2 for level in range(1, 5)},
    **{level: 3 for level in range(5, 9)},
    **{level: 4 for level in range(9, 13)},
    **{level: 5 for level in range(13, 17)},
    **{level: 6 for level in range(17, 21)},
}

# Ability Scores and Modifiers table.
PHB_ABILITY_MODIFIER = {
    1: -5,
    2: -4,
    3: -4,
    4: -3,
    5: -3,
    6: -2,
    7: -2,
    8: -1,
    9: -1,
    10: 0,
    11: 0,
    12: 1,
    13: 1,
    14: 2,
    15: 2,
    16: 3,
    17: 3,
    18: 4,
    19: 4,
    20: 5,
    21: 5,
    22: 6,
    23: 6,
    24: 7,
    25: 7,
    26: 8,
    27: 8,
    28: 9,
    29: 9,
    30: 10,
}

# Ability Score Point Costs table.
PHB_POINT_BUY_COST = {8: 0, 9: 1, 10: 2, 11: 3, 12: 4, 13: 5, 14: 7, 15: 9}


def test_levels_run_from_1_to_20():
    assert list(ALL_LEVELS) == list(range(1, 21))


@pytest.mark.parametrize("level", sorted(PHB_PROFICIENCY_BONUS))
def test_proficiency_bonus(level):
    assert proficiency_bonus(level) == PHB_PROFICIENCY_BONUS[level]


def test_max_proficiency_bonus():
    assert MAX_PROFICIENCY_BONUS == 6


@pytest.mark.parametrize("score", sorted(PHB_ABILITY_MODIFIER))
def test_ability_modifier(score):
    assert ability_modifier(score) == PHB_ABILITY_MODIFIER[score]


def test_max_ability_modifier():
    assert MAX_ABILITY_MODIFIER == 10


@pytest.mark.parametrize("score", sorted(PHB_POINT_BUY_COST))
def test_point_buy_cost(score):
    assert point_buy_cost(score) == PHB_POINT_BUY_COST[score]


def test_point_buy_budget():
    assert POINT_BUY_BUDGET == 27


def test_standard_array():
    assert sorted(STANDARD_ARRAY) == [8, 10, 12, 13, 14, 15]


# Monster Manual (2024), Proficiency Bonus by Challenge Rating: +2 for CR 0-4,
# +3 for 5-8, +4 for 9-12, +5 for 13-16, +6 for 17-20, +7 for 21-24, +8 for
# 25-28, +9 for 29-30.
MM_PROFICIENCY_BONUS_BY_CR = {
    "0": 2,
    "1/8": 2,
    "1/4": 2,
    "1/2": 2,
    "1": 2,
    "4": 2,
    "5": 3,
    "8": 3,
    "9": 4,
    "12": 4,
    "13": 5,
    "16": 5,
    "17": 6,
    "20": 6,
    "21": 7,
    "24": 7,
    "25": 8,
    "28": 8,
    "29": 9,
    "30": 9,
}


@pytest.mark.parametrize("cr", sorted(MM_PROFICIENCY_BONUS_BY_CR))
def test_monster_proficiency_bonus(cr):
    assert monster_proficiency_bonus(cr) == MM_PROFICIENCY_BONUS_BY_CR[cr]


@pytest.mark.parametrize("cr", ["31", "1/3", ""])
def test_monster_proficiency_bonus_rejects_an_unknown_cr(cr):
    with pytest.raises(ValueError):
        monster_proficiency_bonus(cr)


# Rules Glossary, Bloodied: "half its Hit Points or fewer remaining".
@pytest.mark.parametrize(
    "hit_point_maximum, most_while_bloodied", [(75, 37), (74, 37), (1, 0)]
)
def test_bloodied_hit_points(hit_point_maximum, most_while_bloodied):
    assert bloodied_hit_points(hit_point_maximum) == most_while_bloodied


# Monster Manual (2024): "Initiative +3 (13)", the score being 10 + the modifier.
@pytest.mark.parametrize("modifier, score", [(3, 13), (0, 10), (-1, 9)])
def test_initiative_score(modifier, score):
    assert initiative_score(modifier) == score
