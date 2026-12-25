"""An attack roll's chance to hit and to be a Critical Hit (rules/odds.py).

Expected values come from the 2024 rules: an attack roll hits when the d20
plus its bonus is at least the target's Armor Class, but a 1 on the d20
always misses and a 20 always hits, as a Critical Hit (Player's Handbook,
"Rolling a 1"; the Rules Glossary's Critical Hit). With Advantage the
higher of two d20s is used, with Disadvantage the lower. A saving throw has
no such rule: a total of at least the DC succeeds."""

import pytest

from rules.dice import DiceRollCondition, Die
from rules.odds import attack_hit_chance, critical_hit_chance, probability_of_success

NEUTRAL = DiceRollCondition.NEUTRAL
ADVANTAGE = DiceRollCondition.ADVANTAGE
DISADVANTAGE = DiceRollCondition.DISADVANTAGE


@pytest.mark.parametrize(
    "armor_class, bonus, chance",
    [
        (15, 4, 10 / 20),  # 11-20 hit
        (5, 10, 19 / 20),  # only a 1 misses
        (12, 10, 19 / 20),  # a 2 hits: 12; a 1 still misses
        (30, 0, 1 / 20),  # only a 20 hits
        (21, 0, 1 / 20),  # a 20 totals 20, short of 21, and still hits
        (20, 0, 1 / 20),
    ],
)
def test_attack_hit_chance(armor_class, bonus, chance):
    assert attack_hit_chance(armor_class, bonus, NEUTRAL) == pytest.approx(chance)


def test_attack_hit_chance_with_advantage_or_disadvantage():
    # 10/20 on one die: Advantage misses only when both miss (1/4),
    # Disadvantage hits only when both hit.
    assert attack_hit_chance(15, 4, ADVANTAGE) == pytest.approx(3 / 4)
    assert attack_hit_chance(15, 4, DISADVANTAGE) == pytest.approx(1 / 4)
    # Only a 20 hits: with Advantage, a 20 on either die, 1 - (19/20)^2.
    assert attack_hit_chance(30, 0, ADVANTAGE) == pytest.approx(39 / 400)


def test_critical_hit_chance():
    assert critical_hit_chance(NEUTRAL) == pytest.approx(1 / 20)
    assert critical_hit_chance(ADVANTAGE) == pytest.approx(39 / 400)
    assert critical_hit_chance(DISADVANTAGE) == pytest.approx(1 / 400)


def test_a_saving_throw_has_no_natural_1_or_20():
    # DC 11 with +10: a 1 totals 11 and succeeds, so every face does.
    # DC 12 with +10: a 1 totals 11 and fails, every other face succeeds.
    assert probability_of_success(11, Die.D20, NEUTRAL, 10) == 1.0
    assert probability_of_success(12, Die.D20, NEUTRAL, 10) == pytest.approx(19 / 20)
    # DC 31 with +10: even a 20 totals 30 and fails.
    assert probability_of_success(31, Die.D20, NEUTRAL, 10) == 0.0
    assert probability_of_success(15, Die.D20, ADVANTAGE, 4) == pytest.approx(3 / 4)
