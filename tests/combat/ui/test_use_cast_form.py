"""The Use / Cast dialog's readers of rolls typed at the table, and its Times
copies (combat/combat_ui_qt/use_cast/form.py), without Qt.

What a GM types is read the way the dialog's hint says: one roll per time,
comma separated, a blank one rolled; a save total, not a natural roll; an
attack roll as a total, a sum or "nat 20"."""

from dataclasses import replace

import pytest

from combat.definitions import ActionCost
from core.definitions import Ability
from combat.fight.attack_rolls import AttackRoll
from model.content.combat_effect import EffectRoll
from combat.fight.saves import CustomEffect, AmountKind
from combat.combat_ui_qt.use_cast.form import (
    FormError,
    nth,
    read_or_say,
    repeated,
    rolls_in,
    typed_attacks,
    typed_extras,
    typed_maximum,
    typed_totals,
)


def test_one_roll_per_time_and_no_more():
    assert rolls_in("17, 9", 3) == ["17", "9"]
    with pytest.raises(FormError, match="3 rolls for Times 2"):
        rolls_in("1, 2, 3", 2)


def test_save_totals_take_a_total_or_a_sum_and_leave_blanks_to_roll():
    assert typed_totals({1: "14", 2: "9+5", 3: "  "}, 1) == {1: [14], 2: [14]}
    assert typed_totals({1: "-1, , 12"}, 3) == {1: [-1, None, 12]}


def test_a_natural_roll_is_no_save_total():
    with pytest.raises(FormError, match="natural roll is nothing special"):
        typed_totals({1: "nat 20"}, 1)
    with pytest.raises(FormError, match="isn't a saving throw total"):
        typed_totals({1: "high"}, 1)


def test_attack_rolls_take_totals_sums_and_naturals():
    rolls = typed_attacks({1: "17, nat 20", 2: "12+5"}, 2)
    assert rolls[1] == [AttackRoll(total=17), AttackRoll(natural=20)]
    assert rolls[2] == [AttackRoll(total=17)]
    with pytest.raises(FormError, match="isn't an attack roll"):
        typed_attacks({1: "lots"}, 1)


def test_extra_damage_is_a_non_negative_amount_per_target_and_label():
    texts = {(1, "Hunter's Mark"): "4, 2+1", (2, "Hunter's Mark"): ""}
    assert typed_extras(texts, 2) == {1: {"Hunter's Mark": [4, 3]}}
    with pytest.raises(FormError, match="for Hunter's Mark"):
        typed_extras({(1, "Hunter's Mark"): "-3"}, 1)


def test_a_hit_point_maximum_is_one_for_all_or_one_each():
    assert typed_maximum("", [1, 2]) == {}
    assert typed_maximum("40", [1, 2]) == {1: 40, 2: 40}
    assert typed_maximum("40, 35", [1, 2]) == {1: 40, 2: 35}
    with pytest.raises(FormError, match="one for each of the 2 targets"):
        typed_maximum("1, 2, 3", [1, 2])
    with pytest.raises(FormError, match="isn't a Hit Point maximum"):
        typed_maximum("2d10", [1])


def test_each_time_takes_its_own_roll_and_rolls_the_blanks():
    typed = {1: [17, None, 9], 2: [5], 3: {"Mark": [None, 4]}}
    assert nth(typed, 0) == {1: 17, 2: 5}
    assert nth(typed, 1) == {3: {"Mark": 4}}
    assert nth(typed, 2) == {1: 9}


def test_read_or_say_passes_the_problem_on():
    said: list[str] = []

    def bad():
        raise FormError("no good")

    assert read_or_say(bad, said.append) is None
    assert said == ["no good"]
    assert read_or_say(lambda: 3, said.append) == 3


def test_times_copies_cost_once_and_take_their_own_rolls():
    effect = CustomEffect(
        name="Scorching Ray",
        damage=[(7, "Fire")],
        slot_level=2,
        action_cost=ActionCost.ACTION,
        concentration=True,
        attack_bonus=5,
        typed_attacks={1: AttackRoll(total=17)},
    )
    rolls = {
        "attacks": {1: [AttackRoll(total=17), AttackRoll(natural=1)]},
        "totals": {},
        "extras": {},
    }
    copies = repeated(
        effect,
        3,
        amount_text="7 fire",
        damage_type=None,
        kind=AmountKind.DAMAGE,
        typed_rolls=rolls,
    )
    assert [c.name for c in copies] == [
        "Scorching Ray (1 of 3)",
        "Scorching Ray (2 of 3)",
        "Scorching Ray (3 of 3)",
    ]
    first, second, third = copies
    assert (first.slot_level, first.action_cost, first.concentration) == (
        2,
        "Action",
        True,
    )
    for copy in (second, third):
        assert (copy.slot_level, copy.action_cost, copy.concentration) == (
            None,
            None,
            False,
        )
        assert copy.damage == [(7, "Fire")]
        assert copy.critical_damage  # an attack's copy can crit too
    assert second.typed_attacks == {1: AttackRoll(natural=1)}
    assert third.typed_attacks == {}


def test_healing_copies_heal_and_deal_nothing():
    copies = repeated(
        CustomEffect(name="Heal", healing=5),
        2,
        amount_text="5",
        damage_type=None,
        kind=AmountKind.HEALING,
        typed_rolls={"attacks": {}, "totals": {}, "extras": {}},
    )
    assert copies[1].healing == 5 and copies[1].damage == []


# ---- Apply: the form read, checked and built into an effect (step 3d) ----

from combat.fight.saves import EffectOption, OptionKind
from combat.combat_ui_qt.use_cast.form import (  # noqa: E402
    Amount,
    FormValues,
    TypedRolls,
    build_effect,
    check_applicable,
    condition_of,
    read_amount,
)

# A blank form: a saving throw with no ability (no roll), a target picked.
_BLANK = FormValues(
    roll=EffectRoll.SAVE,
    ability=None,
    condition_text="",
    suggestions=["Stunned", "Frightened", "Incapacitated", "Prone"],
    amount_kind=AmountKind.DAMAGE,
    amount_text="",
    damage_type=None,
    pick=None,
    pick_damage="",
    has_caster=True,
    has_targets=True,
    on_itself=False,
    keeps_area=False,
)


def _form(**changes) -> FormValues:
    return replace(_BLANK, **changes)


def test_the_damage_box_is_read_once_as_damage_or_hit_points():
    assert read_amount(_form(amount_text="12 fire")) == Amount([(12, "Fire")], 0)
    assert read_amount(
        _form(amount_kind=AmountKind.HEALING, amount_text="7")
    ) == Amount([], 7)
    with pytest.raises(FormError):
        read_amount(_form(amount_text="12 zz"))


def test_typed_conditions_are_named_as_the_rules_name_them():
    assert condition_of(_form(condition_text="stunned")) == "Stunned"
    both = condition_of(_form(condition_text="frightened + Incapacitated"))
    assert both == "Frightened + Incapacitated"
    assert condition_of(_form(condition_text="Hexed")) == "Hexed"


def test_apply_needs_someone_to_use_it_on():
    nothing = Amount([(5, "Fire")], 0)
    with pytest.raises(FormError, match="Target missing"):
        check_applicable(_form(has_targets=False), nothing)
    assert check_applicable(_form(has_targets=False, on_itself=True), nothing)
    assert check_applicable(_form(has_targets=False, keeps_area=True), nothing)


def test_apply_needs_something_to_do():
    none = Amount([], 0)
    with pytest.raises(FormError, match="Add a saving throw"):
        check_applicable(_form(), none)
    assert check_applicable(_form(ability=Ability.WISDOM), none)
    assert check_applicable(_form(roll=EffectRoll.ATTACK), none)
    assert check_applicable(_form(condition_text="Prone"), none)
    # A spell picked is enough: casting it spends the slot (Search, Bless...).
    spell = EffectOption(name="Bless", kind=OptionKind.SPELL)
    assert check_applicable(_form(pick=spell), none)
    # ... but only when there's a caster to spend it.
    with pytest.raises(FormError):
        check_applicable(_form(pick=spell, has_caster=False), none)


def test_the_effect_carries_the_form():
    values = _form(
        ability=Ability.DEXTERITY,
        dc=15,
        name="  Fireball ",
        condition_text="prone",
        amount_text="8d6 fire",
        slot_level=3,
        action_cost=ActionCost.ACTION,
        concentration=False,
        shields={1: True},
    )
    effect = build_effect(
        values, Amount([(28, "Fire")], 0), TypedRolls(totals={1: [12, 9]})
    )
    assert (effect.name, effect.ability, effect.dc, effect.condition) == (
        "Fireball",
        Ability.DEXTERITY,
        15,
        "Prone",
    )
    assert effect.damage == [(28, "Fire")] and effect.critical_damage == []
    assert (effect.slot_level, effect.action_cost) == (3, "Action")
    assert effect.typed_totals == {1: 12}  # the first time's; repeated gives the rest
    assert effect.shields == {}  # Shield boxes count for an attack only
    assert effect.attack_bonus is None
    assert not effect.typed_damage  # dice in the box: rolled here, not at the table


def test_an_attack_rolls_its_critical_damage_and_takes_typed_rolls():
    values = _form(
        roll=EffectRoll.ATTACK,
        ability=Ability.STRENGTH,
        attack_bonus=5,
        amount_text="1d8+3 slashing",
        shields={1: False},
    )
    effect = build_effect(
        values,
        Amount([(7, "Slashing")], 0),
        TypedRolls(attacks={1: [AttackRoll(natural=20)]}),
    )
    assert effect.ability is None  # an attack, not a save
    assert effect.attack_bonus == 5
    assert effect.critical_damage  # rolled for a Critical Hit
    assert effect.typed_attacks == {1: AttackRoll(natural=20)}
    assert effect.shields == {1: False}


def test_a_total_typed_at_the_table_is_marked_as_typed():
    typed = _form(amount_text="14 fire", pick_damage="8d6 Fire")
    assert build_effect(typed, Amount([(14, "Fire")], 0), TypedRolls()).typed_damage
    as_picked = _form(amount_text="14 fire", pick_damage="14 fire")
    assert not build_effect(
        as_picked, Amount([(14, "Fire")], 0), TypedRolls()
    ).typed_damage


def test_temporary_hit_points_go_to_temp_hp():
    effect = build_effect(
        _form(amount_kind=AmountKind.TEMP_HP, amount_text="5"),
        Amount([], 5),
        TypedRolls(),
    )
    assert (effect.temp_hp, effect.healing, effect.damage) == (5, 0, [])


# ---- Damage only some targets take (CombatDamage.when: Divine Smite) ----

from combat.fight.saves import ConditionalDamage  # noqa: E402
from combat.combat_ui_qt.use_cast.form import roll_conditional  # noqa: E402

# Divine Smite's "1d8 Radiant more if the target is a Fiend or an Undead",
# ticked for the target keyed 2.
_SMITE_MORE = ConditionalDamage(
    when="the target is a Fiend or an Undead",
    text="1d8 Radiant",
    damage_type="Radiant",
    target_keys=frozenset({2}),
)


def _max_dice(monkeypatch):
    """Every die rolls its highest face."""
    import random

    monkeypatch.setattr(random, "randint", lambda low, high: high)


def test_conditional_damage_is_rolled_once_and_twice_over_for_an_attack(monkeypatch):
    """Critical Hit (Rules Glossary): "roll the attack's damage dice twice"."""
    _max_dice(monkeypatch)
    rolled = roll_conditional(_SMITE_MORE, None, is_attack=True)
    assert rolled.damage == ((8, "Radiant"),)
    assert rolled.critical_damage == ((16, "Radiant"),)
    assert roll_conditional(_SMITE_MORE, None, is_attack=False).critical_damage == ()


def test_conditional_damage_with_no_type_takes_the_dropdowns(monkeypatch):
    _max_dice(monkeypatch)
    untyped = replace(_SMITE_MORE, text="1d8", damage_type=None)
    assert roll_conditional(untyped, "Necrotic", False).damage == ((8, "Necrotic"),)
    with pytest.raises(FormError, match="If the target is a Fiend or an Undead"):
        roll_conditional(untyped, None, False)


def test_conditional_damage_goes_to_the_targets_ticked_only(monkeypatch):
    _max_dice(monkeypatch)
    fiend, human = {"name": "Imp"}, {"name": "Bandit"}
    ticked = replace(_SMITE_MORE, target_keys=frozenset({id(fiend)}))
    values = _form(amount_text="2d8 radiant", conditional=(ticked,))
    effect = build_effect(values, read_amount(values), TypedRolls())
    assert effect.damage == [(16, "Radiant")]
    assert effect.conditional_on(fiend) == [(8, "Radiant")]
    assert effect.conditional_on(human) == []


def test_conditional_damage_alone_is_something_to_do(monkeypatch):
    _max_dice(monkeypatch)
    values = _form(conditional=(_SMITE_MORE,))
    assert check_applicable(values, read_amount(values))


def test_times_copies_roll_their_conditional_damage_again(monkeypatch):
    rolls = iter([3, 5, 7, 2])
    import random

    monkeypatch.setattr(random, "randint", lambda low, high: next(rolls))
    values = _form(amount_text="1d8 radiant", conditional=(_SMITE_MORE,))
    first = build_effect(values, read_amount(values), TypedRolls())
    copies = repeated(
        first,
        2,
        amount_text="1d8 radiant",
        damage_type=None,
        kind=AmountKind.DAMAGE,
        typed_rolls={"attacks": {}, "totals": {}, "extras": {}},
    )
    assert [c.damage for c in copies] == [[(3, "Radiant")], [(7, "Radiant")]]
    assert [c.conditional_damage[0].damage for c in copies] == [
        ((5, "Radiant"),),
        ((2, "Radiant"),),
    ]
