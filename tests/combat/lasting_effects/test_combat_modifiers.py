"""The rules conditions as data (combat_effects/rules_conditions.py) and what the
combat simulator makes of them (combat/lasting_effects/): the roll modes,
automatic failures, Critical Hits, AC, Resistance and immunities they give.
Expected values come from the 2024 Rules Glossary's condition entries
(SourceTexts/RulesGlossary/Conditions/), not from the table itself."""

import typing

import attr
import pytest

from combat.lasting_effects.armor_class import armor_class_bonus
from combat.lasting_effects.defenses import immune_to_condition, resists
from combat.lasting_effects.hits import hit_notes, makes_critical_hit
from combat.lasting_effects.modifiers import (
    has_condition,
    held_conditions,
    rules_condition,
)
from combat.lasting_effects.roll_modes import (
    ADVANTAGE,
    combine_modes,
    DISADVANTAGE,
    NEUTRAL,
)
from combat.lasting_effects.roll_plans import attack_plan, save_plan
from rules.abilities import Ability
from rules.conditions import Condition
from rules.damage import DamageType
from combat_effects import modifiers, rules_conditions
from combat_effects.modifiers import (
    ArmorClass,
    AutoFail,
    D20Bonus,
    D20Mode,
    D20Test,
    RollMode,
)
from combat_effects.rules_conditions import (
    CONDITION_RULES,
    conditions_given_by,
    conditions_with,
)


def _with(*conditions: str, name: str = "Tiger") -> dict:
    return {"name": name, "conditions": list(conditions)}


# ---------------------------------------------------------------------------
# The table


def test_every_rules_condition_has_its_rules():
    assert set(CONDITION_RULES) == set(Condition)


@pytest.mark.parametrize(
    "condition, given",
    [
        (Condition.PARALYZED, [Condition.PARALYZED, Condition.INCAPACITATED]),
        (Condition.PETRIFIED, [Condition.PETRIFIED, Condition.INCAPACITATED]),
        (Condition.STUNNED, [Condition.STUNNED, Condition.INCAPACITATED]),
        # "You have the Incapacitated and Prone conditions."
        (
            Condition.UNCONSCIOUS,
            [Condition.UNCONSCIOUS, Condition.INCAPACITATED, Condition.PRONE],
        ),
        (Condition.RESTRAINED, [Condition.RESTRAINED]),
    ],
)
def test_the_conditions_a_condition_gives(condition, given):
    assert conditions_given_by(condition) == given


def test_what_incapacitates():
    assert conditions_with(Condition.INCAPACITATED) == {
        Condition.INCAPACITATED,
        Condition.PARALYZED,
        Condition.PETRIFIED,
        Condition.STUNNED,
        Condition.UNCONSCIOUS,
    }


@pytest.mark.parametrize(
    "make",
    [
        lambda: D20Mode((), RollMode.ADVANTAGE),
        lambda: D20Mode(
            (D20Test.ATTACK_ROLL,), RollMode.ADVANTAGE, (Ability.DEXTERITY,)
        ),
        lambda: AutoFail((D20Test.INITIATIVE,), (Ability.DEXTERITY,)),
        lambda: D20Bonus((D20Test.SAVING_THROW,), ""),
        lambda: D20Bonus((D20Test.SAVING_THROW,), "-"),
    ],
)
def test_a_modifier_that_cant_be_true_is_refused(make):
    with pytest.raises(ValueError):
        make()


# ---------------------------------------------------------------------------
# Which conditions a combatant has


@pytest.mark.parametrize(
    "name, condition",
    [
        ("Restrained", Condition.RESTRAINED),
        ("Restrained by vines", Condition.RESTRAINED),
        ("Restrainedish", None),
        ("Bless", None),
    ],
)
def test_a_longer_name_is_the_rules_condition(name, condition):
    assert rules_condition(name) is condition


def test_a_condition_given_by_another_is_held_once():
    char = _with("Unconscious", "Prone")
    assert held_conditions(char) == [
        Condition.UNCONSCIOUS,
        Condition.INCAPACITATED,
        Condition.PRONE,
    ]
    assert has_condition(_with("Stunned"), Condition.INCAPACITATED)
    assert not has_condition(_with("Bless"), Condition.INCAPACITATED)


# ---------------------------------------------------------------------------
# The rules, condition by condition: attack rolls against it and by it

# "Attack rolls against you have Advantage."
_ATTACKED_WITH_ADVANTAGE = {
    Condition.BLINDED,
    Condition.PARALYZED,
    Condition.PETRIFIED,
    Condition.RESTRAINED,
    Condition.STUNNED,
    Condition.UNCONSCIOUS,
}
# "You have Disadvantage on attack rolls" (Frightened's and Grappled's only
# sometimes, Invisible's Advantage only sometimes: see below).
_ATTACKS_WITH_DISADVANTAGE = {
    Condition.BLINDED,
    Condition.POISONED,
    Condition.PRONE,
    Condition.RESTRAINED,
}


@pytest.mark.parametrize("condition", list(Condition))
def test_attack_rolls_against_each_condition(condition):
    plan = attack_plan(_with(name="Pirate"), _with(condition.value), NEUTRAL)
    expected = ADVANTAGE if condition in _ATTACKED_WITH_ADVANTAGE else NEUTRAL
    if condition == Condition.UNCONSCIOUS:
        # Its Prone's Disadvantage from farther than 5 feet is the GM's call.
        expected = ADVANTAGE
    assert plan.mode == expected


@pytest.mark.parametrize("condition", list(Condition))
def test_attack_rolls_by_each_condition(condition):
    plan = attack_plan(_with(condition.value, name="Pirate"), _with(), NEUTRAL)
    expected = DISADVANTAGE if condition in _ATTACKS_WITH_DISADVANTAGE else NEUTRAL
    if condition == Condition.UNCONSCIOUS:
        expected = DISADVANTAGE  # it's Prone too
    assert plan.mode == expected


# "You automatically fail Strength and Dexterity saving throws."
_FAILS_STRENGTH_AND_DEXTERITY = {
    Condition.PARALYZED,
    Condition.PETRIFIED,
    Condition.STUNNED,
    Condition.UNCONSCIOUS,
}


@pytest.mark.parametrize("condition", list(Condition))
@pytest.mark.parametrize("ability", list(Ability))
def test_saving_throws_with_each_condition(condition, ability):
    plan = save_plan(_with(condition.value), ability, NEUTRAL)
    fails = condition in _FAILS_STRENGTH_AND_DEXTERITY and ability in (
        Ability.STRENGTH,
        Ability.DEXTERITY,
    )
    assert bool(plan.auto_fail) is fails
    # Restrained: "You have Disadvantage on Dexterity saving throws."
    restrained_dex = condition == Condition.RESTRAINED and ability == Ability.DEXTERITY
    assert plan.mode == (DISADVANTAGE if restrained_dex else NEUTRAL)


def test_prone_depends_on_where_the_attacker_is():
    """ "An attack roll against you has Advantage if the attacker is within 5
    feet of you. Otherwise, that attack roll has Disadvantage." The simulator
    doesn't know where anyone is, so it counts neither and says both."""
    plan = attack_plan(_with(name="Pirate"), _with("Prone"), NEUTRAL)
    assert plan.mode == NEUTRAL
    (note,) = plan.notes
    assert note.startswith("Tiger is Prone (not counted): Advantage if the attacker")
    assert "Disadvantage if the attacker is farther than 5 feet" in note


@pytest.mark.parametrize(
    "feet, mode",
    [
        (5, ADVANTAGE),  # "within 5 feet of you"
        (0, ADVANTAGE),
        (10, DISADVANTAGE),  # "Otherwise, that attack roll has Disadvantage."
        (60, DISADVANTAGE),
    ],
)
def test_prone_counts_with_the_attackers_distance(feet, mode):
    """On the battle map the distance settles it (arena plan step 16), and
    the note says why."""
    plan = attack_plan(_with(name="Pirate"), _with("Prone"), NEUTRAL, distance_ft=feet)
    assert plan.mode == mode
    assert plan.notes == (f"Tiger is Prone, attacker {feet} ft. away: {mode.value}",)


def test_prone_without_an_attacker_or_a_distance_stays_a_note():
    for attacker, feet in ((None, 5), (_with(name="Pirate"), None)):
        plan = attack_plan(attacker, _with("Prone"), NEUTRAL, distance_ft=feet)
        assert plan.mode == NEUTRAL
        (note,) = plan.notes
        assert note.startswith("Tiger is Prone (not counted): Advantage if")


@pytest.mark.parametrize("feet, mode", [(5, ADVANTAGE), (30, NEUTRAL)])
def test_an_unconscious_target_with_the_attackers_distance(feet, mode):
    """Unconscious: "Attack rolls against you have Advantage", and it's
    Prone too: beside it that's Advantage again, from farther off Prone's
    Disadvantage cancels it."""
    plan = attack_plan(
        _with(name="Pirate"), _with("Unconscious"), NEUTRAL, distance_ft=feet
    )
    assert plan.mode == mode
    assert not any("not counted" in note for note in plan.notes)


@pytest.mark.parametrize(
    "attacker, target, says",
    [
        # "Attack rolls against you have Disadvantage, and your attack rolls
        # have Advantage. If a creature can somehow see you, you don't gain
        # this benefit against that creature."
        ("Invisible", "", "Pirate is Invisible (not counted): Advantage"),
        ("", "Invisible", "Tiger is Invisible (not counted): Disadvantage"),
        # "... while the source of fear is within line of sight."
        ("Frightened", "", "Pirate is Frightened (not counted): Disadvantage"),
        # "... against any target other than the grappler."
        ("Grappled", "", "Pirate is Grappled (not counted): Disadvantage"),
    ],
)
def test_what_depends_on_sight_or_the_grappler_is_only_noted(attacker, target, says):
    plan = attack_plan(
        _with(*filter(None, [attacker]), name="Pirate"),
        _with(*filter(None, [target])),
        NEUTRAL,
    )
    assert plan.mode == NEUTRAL
    assert any(note.startswith(says) for note in plan.notes), plan.notes


@pytest.mark.parametrize("condition", ["Paralyzed", "Unconscious"])
def test_a_hit_from_within_5_feet_is_a_critical_hit(condition):
    """ "Any attack roll that hits you is a Critical Hit if the attacker is
    within 5 feet of you": noted on a hit, for the GM to judge."""
    (note,) = hit_notes(_with(condition))
    assert f"Tiger is {condition}: a Critical Hit if the attacker is within 5" in note
    assert hit_notes(_with("Stunned")) == []
    assert not makes_critical_hit(_with(condition))


@pytest.mark.parametrize("condition", ["Paralyzed", "Unconscious"])
@pytest.mark.parametrize("feet, critical", [(5, True), (0, True), (10, False)])
def test_the_attackers_distance_settles_the_critical_hit(condition, feet, critical):
    """With the distance from the battle map (arena plan step 16)."""
    target = _with(condition)
    assert makes_critical_hit(target, feet) is critical
    said = "a Critical Hit" if critical else "not a Critical Hit"
    assert hit_notes(target, feet) == [
        f"Tiger is {condition}, attacker {feet} ft. away: {said}"
    ]
    assert not makes_critical_hit(_with("Stunned"), 5)


def test_exhaustion_is_noted_on_every_d20_test():
    """ "When you make a D20 Test, the roll is reduced by 2 times your
    Exhaustion level." Its level isn't tracked, so it's a note."""
    assert save_plan(_with("Exhaustion"), Ability.WISDOM, NEUTRAL).notes == (
        "Exhaustion (not counted): -2 a level",
    )
    attack = attack_plan(_with("Exhaustion", name="Pirate"), _with(), NEUTRAL)
    assert attack.notes == ("Pirate's Exhaustion (not counted): -2 a level",)


def test_petrified_resists_all_damage_and_is_immune_to_poisoned():
    petrified = _with("Petrified")
    assert resists(petrified, DamageType.FIRE.value)
    assert immune_to_condition(petrified, "Poisoned")
    assert not immune_to_condition(petrified, "Prone")
    assert not resists(_with("Stunned"), DamageType.FIRE.value)


# ---------------------------------------------------------------------------
# Advantage and Disadvantage together


def test_advantage_and_disadvantage_cancel_out():
    """Poisoned attacker, Restrained target: "If multiple situations affect a
    roll and each one grants Advantage or imposes Disadvantage, you don't roll
    more than one additional d20"; one of each cancels out."""
    plan = attack_plan(_with("Poisoned", name="Pirate"), _with("Restrained"), NEUTRAL)
    assert plan.mode == NEUTRAL
    assert plan.notes == (
        "Pirate is Poisoned: Disadvantage",
        "Tiger is Restrained: Advantage",
        "Advantage and Disadvantage cancel out",
    )


@pytest.mark.parametrize(
    "asked, given, mode",
    [
        (NEUTRAL, [], NEUTRAL),
        (ADVANTAGE, [], ADVANTAGE),
        (NEUTRAL, [RollMode.ADVANTAGE, RollMode.ADVANTAGE], ADVANTAGE),
        (ADVANTAGE, [RollMode.ADVANTAGE], ADVANTAGE),
        (ADVANTAGE, [RollMode.DISADVANTAGE], NEUTRAL),
        (DISADVANTAGE, [RollMode.ADVANTAGE, RollMode.ADVANTAGE], NEUTRAL),
        (NEUTRAL, [RollMode.ADVANTAGE, RollMode.DISADVANTAGE], NEUTRAL),
    ],
)
def test_combine_modes(asked, given, mode):
    combined, _ = combine_modes(
        asked, [(f"Source {i}", m) for i, m in enumerate(given)]
    )
    assert combined == mode


def test_a_cancelled_mode_says_what_cancelled_it():
    plan = save_plan(_with("Restrained"), Ability.DEXTERITY, ADVANTAGE)
    assert plan.notes == ("Restrained: Disadvantage, cancelling Advantage",)


def test_a_typed_total_gets_only_its_automatic_failure():
    """A total rolled at the table was rolled as the GM saw fit."""
    assert (
        save_plan(
            _with("Restrained", "Exhaustion"), Ability.DEXTERITY, NEUTRAL, True
        ).notes
        == ()
    )
    assert save_plan(_with("Stunned"), Ability.DEXTERITY, NEUTRAL, True).auto_fail
    assert attack_plan(None, _with("Prone"), NEUTRAL, typed=True).notes == ()


def test_an_unknown_attacker_counts_only_the_target():
    plan = attack_plan(None, _with("Blinded"), NEUTRAL)
    assert plan.mode == ADVANTAGE
    assert plan.notes == ("Tiger is Blinded: Advantage",)


# ---------------------------------------------------------------------------
# AC


def test_ac_reads_the_modifiers(monkeypatch):
    """No rules condition changes AC; a modifier that does counts (Shield of
    Faith's +2, step 3.3)."""
    assert armor_class_bonus(_with("Restrained")) == 0
    monkeypatch.setitem(
        rules_conditions.CONDITION_RULES, Condition.DEAFENED, (ArmorClass(2),)
    )
    assert armor_class_bonus(_with("Deafened")) == 2


# ---------------------------------------------------------------------------
# What the rules-checker found (2026-11-09)


def test_an_unconscious_target_from_afar_is_a_straight_roll_and_says_so():
    """Unconscious gives Advantage and Prone; Prone's "Otherwise, that attack
    roll has Disadvantage" would cancel it, which the note has to say."""
    plan = attack_plan(_with(name="Pirate"), _with("Unconscious"), NEUTRAL)
    assert plan.mode == ADVANTAGE
    (prone,) = [n for n in plan.notes if "Prone" in n]
    assert (
        "Disadvantage if the attacker is farther than 5 feet, a straight roll then"
        in prone
    )
    assert "within 5 feet of it, a straight roll" not in prone


def test_an_attackers_own_conditions_count_without_a_target():
    plan = attack_plan(_with("Poisoned", name="Pirate"), None, NEUTRAL)
    assert plan.mode == DISADVANTAGE


def test_petrified_means_a_poisoned_it_had_does_nothing():
    """Immunity: "it doesn't affect you in any way"."""
    assert Condition.POISONED not in held_conditions(_with("Petrified", "Poisoned"))
    plan = attack_plan(_with("Petrified", "Poisoned", name="Pirate"), _with(), NEUTRAL)
    assert "Poisoned" not in " ".join(plan.notes)


@pytest.mark.parametrize(
    "capability, field, left_out",
    [
        (modifiers.DISTANCE_MODIFIERS, "farther_than_ft", ()),
        # WhenHit's within_ft is a trigger's distance, not an attacker's.
        (modifiers.DISTANCE_MODIFIERS, "within_ft", ("WhenHit",)),
        (modifiers.MODE_MODIFIERS, "mode", ()),
        (modifiers.WHEN_MODIFIERS, "when", ()),
        (modifiers.AMOUNT_MODIFIERS, "amount", ()),
        (modifiers.UNLESS_MODIFIERS, "unless_conditions", ()),
    ],
)
def test_each_capability_is_the_modifiers_with_its_field(capability, field, left_out):
    """A new modifier with the field joins its capability, so code that
    checks isinstance(m, CAPABILITY) instead of getattr sees it
    (Notes/active/getattr-cleanup-plan.md, step 2.1)."""
    having = {
        kind.__name__
        for kind in typing.get_args(modifiers.Modifier)
        if field in {f.name for f in attr.fields(kind)}
    }
    assert {kind.__name__ for kind in capability} == having - set(left_out)
