"""Each outcome record says whose rows come with it (rows_owner) and, for a
row of the event it answers, whose row that is (sides): outcome_firings
reads the first and fires a row only for the second, so the two must name
the same creature, or the outcome's rows never fire. An attack's outcome is
the one that differs: the attacker's rows answer its hit or miss, and the
creature hit answers the hit (HIT_BY) through hit_by_firings."""

import pytest

from rules.abilities import Ability
from combat.lasting_effects.outcomes import (
    AttackOutcome,
    AttackRollOutcome,
    BloodiedOutcome,
    ComingDamage,
    DamageOutcome,
    DropOutcome,
    FailedSaveOutcome,
    InitiativeOutcome,
    KnockoutOutcome,
    TriggerOutcome,
    UsesOutcome,
)
from combat_effects.triggers import CombatTrigger, TriggerEvent

A = {"name": "Kivi", "conditions": [], "hp": 27, "max_hp": 27}
B = {"name": "Ogre", "conditions": [], "hp": 59, "max_hp": 59}
C = {"name": "Goblin", "conditions": [], "hp": 7, "max_hp": 7}


@pytest.mark.parametrize(
    "outcome, trigger",
    [
        (AttackRollOutcome(B, C, A), CombatTrigger(TriggerEvent.ATTACKS)),
        (DamageOutcome(B, A, 6), CombatTrigger(TriggerEvent.TAKES_DAMAGE)),
        (KnockoutOutcome(A, B), CombatTrigger(TriggerEvent.REDUCES_TO_ZERO)),
        (BloodiedOutcome(A, B), CombatTrigger(TriggerEvent.BLOODIED)),
        (
            UsesOutcome(A, B, "Ice Knife"),
            CombatTrigger(TriggerEvent.USES, after="Ice Knife"),
        ),
        (
            FailedSaveOutcome(A, Ability.WISDOM, 13, 9),
            CombatTrigger(TriggerEvent.FAILS_SAVE),
        ),
        (InitiativeOutcome(A), CombatTrigger(TriggerEvent.ROLLS_INITIATIVE)),
        (DropOutcome(A, B, 12), CombatTrigger(TriggerEvent.DROPS_TO_ZERO)),
        (ComingDamage(A, B, 10), CombatTrigger(TriggerEvent.WOULD_TAKE_DAMAGE)),
    ],
)
def test_an_outcomes_rows_are_those_of_the_owner_it_gives(
    outcome: TriggerOutcome, trigger: CombatTrigger
):
    sides = outcome.sides(trigger)
    assert sides is not None
    assert sides.owner is outcome.rows_owner


def test_an_attacks_hit_by_rows_are_the_hit_creatures_not_its_rows_owners():
    hit = AttackOutcome(A, B, True)
    assert hit.rows_owner is A
    on_hit = hit.sides(CombatTrigger(TriggerEvent.HIT))
    hit_by = hit.sides(CombatTrigger(TriggerEvent.HIT_BY))
    assert on_hit is not None and on_hit.owner is A
    assert hit_by is not None and hit_by.owner is B
