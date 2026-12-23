"""Distances in triggers, counted from the battle map (Notes/done/combat-arena-plan.md,
step 27; DI-085), with no Qt: a `when` that asks how far the other creature
is (Fire Shield's "within 5 feet of you", Hellish Rebuke's "you can see it
within 60 feet") is settled by the distance when it's known, and Dark
One's Blessing also answers a knockout someone else makes within 10 feet of
its owner (combat-effects plan Q63). The distance and the sight are fields
(`within_ft`, `sees`: explicit-attributes plan Phase 2), never read from a
`when`."""

import pytest

from combat.fight.picker.trigger_rows import badge_trigger_row
from combat.lasting_effects.active_effects import give_modifiers
from combat.lasting_effects.firings import TriggerMode, TriggerRow
from combat.lasting_effects.outcomes import (
    AttackOutcome,
    DamageOutcome,
    KnockoutOutcome,
)
from combat.lasting_effects.triggers import badge_hit_firings, outcome_firings
from combat_effects.modifiers import AttackKind, WhenHit
from combat_effects.triggers import CombatTrigger, TriggerEvent, trigger_problems
from combat_effects.combat_effect import CombatEffect

TAKES_DAMAGE = TriggerEvent.TAKES_DAMAGE


@pytest.mark.parametrize(
    "trigger, asks",
    [
        (CombatTrigger(TAKES_DAMAGE, within_ft=5), "it's within 5 feet of you"),
        (
            CombatTrigger(TAKES_DAMAGE, within_ft=60, sees=True),
            "you can see it within 60 feet of you",
        ),
        (CombatTrigger(TAKES_DAMAGE, sees=True), "you can see it"),
        (
            CombatTrigger(TAKES_DAMAGE, within_ft=5, when="it's a Fiend"),
            "it's within 5 feet of you and it's a Fiend",
        ),
        (CombatTrigger(TAKES_DAMAGE), ""),
    ],
)
def test_a_trigger_asks_its_fields_in_words(trigger, asks):
    assert trigger.asks == asks


def test_distance_and_sight_need_another_creature():
    with pytest.raises(ValueError):
        CombatTrigger(TriggerEvent.BLOODIED, within_ft=5)
    with pytest.raises(ValueError):
        CombatTrigger(TriggerEvent.BLOODIED, sees=True)
    with pytest.raises(ValueError):
        CombatTrigger(TAKES_DAMAGE, within_ft=0)


def test_they_round_trip_through_a_log():
    effect = CombatEffect(
        trigger=CombatTrigger(TAKES_DAMAGE, within_ft=60, sees=True), name="Rebuke"
    )
    assert CombatEffect.from_dict(effect.to_dict()) == effect
    blessing = CombatEffect(
        trigger=CombatTrigger(TriggerEvent.REDUCES_TO_ZERO, others_within_ft=10)
    )
    assert CombatEffect.from_dict(blessing.to_dict()) == blessing


def test_a_when_saying_a_distance_or_sight_is_flagged():
    worded = CombatEffect(
        trigger=CombatTrigger(TAKES_DAMAGE, when="you can see it within 60 feet")
    )
    (problem,) = trigger_problems("Rebuke", [worded])
    assert "within_ft / sees" in problem
    judged = CombatEffect(trigger=CombatTrigger(TAKES_DAMAGE, when="it's a Fiend"))
    assert trigger_problems("Rebuke", [judged]) == []


def _creature(name: str, party: bool = False) -> dict:
    char = {"name": name, "hp": 30, "max_hp": 30, "conditions": []}
    if party:
        char["_is_player"] = True
    return char


def _distance(feet):
    return lambda a, b: feet


# ---------------------------------------------------------------------------
# Fire Shield (a badge's WhenHit)


@pytest.fixture
def fire_shield():
    wizard, ogre = _creature("Wizard", party=True), _creature("Ogre")
    warm = WhenHit("Fire Shield: warm flames", within_ft=5)
    wizard["conditions"].append("Fire Shield")
    give_modifiers(wizard, "Fire Shield", (warm,))
    record = next(e for e in wizard["active_effects"] if e["name"] == "Fire Shield")
    record["source"], record["caster"] = "Fire Shield", "Wizard"
    return wizard, ogre


def _shield_firings(wizard, ogre, feet):
    return badge_hit_firings(
        AttackOutcome(ogre, wizard, True, kind=AttackKind.MELEE),
        lambda bearer, record, modifier: badge_trigger_row(
            bearer, record.get("source"), modifier
        ),
        distance_of=_distance(feet),
    )


def test_fire_shield_answers_a_hit_from_5_feet_by_itself(fire_shield):
    (firing,) = _shield_firings(fire_shield[0], fire_shield[1], 5)
    assert firing.mode is TriggerMode.AUTO and firing.why == ""


def test_fire_shield_doesnt_answer_a_reach_weapon_from_10_feet(fire_shield):
    assert _shield_firings(fire_shield[0], fire_shield[1], 10) == []


def test_fire_shield_still_asks_off_the_map(fire_shield):
    (firing,) = _shield_firings(fire_shield[0], fire_shield[1], None)
    assert firing.mode is TriggerMode.ASK
    assert firing.why == "if it's within 5 feet of you"


# ---------------------------------------------------------------------------
# A row's trigger (Hellish Rebuke)

REBUKE = TriggerRow(
    name="Hellish Rebuke",
    trigger=CombatTrigger(
        TriggerEvent.TAKES_DAMAGE, reaction=True, within_ft=60, sees=True
    ),
)


def _rebukes(feet):
    warlock, ogre = _creature("Warlock", party=True), _creature("Ogre")
    found, _ = outcome_firings(
        [DamageOutcome(ogre, warlock, 7)],
        lambda char: [REBUKE] if char is warlock else [],
        distance_of=_distance(feet),
    )
    return found


def test_hellish_rebuke_asks_only_whether_it_can_see_the_attacker():
    (firing,) = _rebukes(25)
    assert firing.mode is TriggerMode.ASK
    assert firing.why == "if you can see it (25 ft. away)"


def test_hellish_rebuke_is_not_offered_past_60_feet():
    assert _rebukes(65) == []


def test_off_the_map_it_asks_as_before():
    (firing,) = _rebukes(None)
    assert firing.why == "if you can see it within 60 feet of you"


def test_the_maps_sight_settles_it_even_off_the_map():
    """Sight known, distance not: only the distance is left to ask."""
    warlock, ogre = _creature("Warlock", party=True), _creature("Ogre")
    found, _ = outcome_firings(
        [DamageOutcome(ogre, warlock, 7)],
        lambda char: [REBUKE] if char is warlock else [],
        distance_of=_distance(None),
        sees_of=lambda owner, target: True,
    )
    (firing,) = found
    assert firing.why == "if it's within 60 feet of you"
    unseen, _ = outcome_firings(
        [DamageOutcome(ogre, warlock, 7)],
        lambda char: [REBUKE] if char is warlock else [],
        distance_of=_distance(25),
        sees_of=lambda owner, target: False,
    )
    assert unseen == []


# ---------------------------------------------------------------------------
# Dark One's Blessing for someone else's knockout (Q63)

BLESSING = TriggerRow(
    name="Dark One's Blessing",
    trigger=CombatTrigger(
        TriggerEvent.REDUCES_TO_ZERO,
        optional=False,
        enemy_only=True,
        others_within_ft=10,
    ),
)


def _blessings(feet, who_drops: str = "fighter"):
    warlock = _creature("Warlock", party=True)
    fighter = _creature("Fighter", party=True)
    goblin = _creature("Goblin")
    goblin["hp"] = 0
    source = warlock if who_drops == "warlock" else fighter
    found, _ = outcome_firings(
        [KnockoutOutcome(source, goblin)],
        lambda char: [BLESSING] if char is warlock else [],
        distance_of=_distance(feet),
        others=[warlock, fighter, goblin],
    )
    return found, warlock, goblin


def test_a_knockout_within_10_feet_of_the_warlock_blesses_it():
    (firing,), warlock, goblin = _blessings(10)
    assert firing.owner is warlock and firing.target is goblin
    assert firing.mode is TriggerMode.AUTO


def test_a_knockout_farther_off_gives_nothing():
    found, *_ = _blessings(15)
    assert found == []


def test_off_the_map_it_asks():
    (firing,), *_ = _blessings(None)
    assert firing.mode is TriggerMode.ASK
    assert firing.why == "if it was within 10 feet of you"


def test_the_warlocks_own_knockout_counts_whatever_the_distance():
    (firing,), warlock, _ = _blessings(40, who_drops="warlock")
    assert firing.owner is warlock and firing.mode is TriggerMode.AUTO


def test_others_within_ft_is_for_knockouts_only():
    with pytest.raises(ValueError):
        CombatTrigger(TriggerEvent.HIT, others_within_ft=10)
    with pytest.raises(ValueError):
        CombatTrigger(TriggerEvent.REDUCES_TO_ZERO, others_within_ft=0)
