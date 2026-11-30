"""Core/Dice.py: the Dice value, its text form and the Converted field
(Notes/dice-object-plan.md, step 1)."""

import ast
import pickle
import random
import re
import copy
import json
from dataclasses import FrozenInstanceError, asdict, fields, replace
from pathlib import Path

import pytest

from Core.Definitions import Die
from Core.Dice import (
    Converted,
    Dice,
    coerce_steps,
    converting_dataclass,
    d,
    step_at,
)

_STRINGS = Path(__file__).with_name("dice_strings.txt")
DICE_STRINGS = [
    ast.literal_eval(line)
    for line in _STRINGS.read_text(encoding="utf-8").splitlines()
    if line and not line.startswith("#")
]
# Already written the way str() writes it: single spaces around a sign, no
# leading "+", one bonus at the end and each die once.
_CANONICAL = re.compile(r"-?\d+d\d+( [+-] \d+d\d+)*( [+-] \d+)?|-?\d+")


def _is_canonical(text: str) -> bool:
    if not _CANONICAL.fullmatch(text):
        return False
    dice = re.findall(r"d(\d+)", text)
    return len(dice) == len(set(dice))


# Text form


@pytest.mark.parametrize("text", DICE_STRINGS)
def test_every_dice_text_in_the_repo_round_trips(text):
    dice = Dice.parse(text)
    assert Dice.parse(str(dice)) == dice
    if _is_canonical(text):
        assert str(dice) == text


def test_the_fixture_has_the_repo_s_dice():
    assert len(DICE_STRINGS) > 400
    assert {"2d6 + 3", "1d8", "-1d6", "23d12+69", "2d4 + 4 + 10"} <= set(DICE_STRINGS)


@pytest.mark.parametrize(
    "dice, text",
    [
        (d(2, Die.D6) + 3, "2d6 + 3"),
        (d(1, Die.D8) - 1, "1d8 - 1"),
        (d(2, Die.D6), "2d6"),
        (Dice.flat(5), "5"),
        (Dice.flat(-2), "-2"),
        (Dice.ZERO, "0"),
        (-d(1, Die.D4), "-1d4"),
        (d(1, Die.D8) - d(1, Die.D4), "1d8 - 1d4"),
        (d(2, Die.D6) + d(1, Die.D4) + 3, "2d6 + 1d4 + 3"),
    ],
)
def test_str_writes_amounts_as_the_code_writes_them(dice, text):
    assert str(dice) == text
    assert Dice.parse(text) == dice


@pytest.mark.parametrize(
    "text, dice",
    [
        ("2d6+3", d(2, Die.D6, bonus=3)),
        ("  2d6  +  3 ", d(2, Die.D6, bonus=3)),
        ("1d8 − 1", d(1, Die.D8, bonus=-1)),
        ("1d8 – 1", d(1, Die.D8, bonus=-1)),
        ("+5", Dice.flat(5)),
        ("-1d4", -d(1, Die.D4)),
        ("d8", d(1, Die.D8)),
        ("0", Dice.ZERO),
        ("1d1", d(1, Die.D1)),
    ],
)
def test_parse_reads_the_ways_amounts_are_written(text, dice):
    assert Dice.parse(text) == dice


def test_signed_always_writes_the_sign():
    assert Dice.flat(5).signed == "+5"
    assert d(1, Die.D4).signed == "+1d4"
    assert (-d(1, Die.D4)).signed == "-1d4"
    assert Dice.flat(-2).signed == "-2"


def test_repr_shows_the_text():
    assert repr(d(2, Die.D6) + 3) == "Dice('2d6 + 3')"


# Normalising and arithmetic


def test_groups_of_the_same_die_merge_in_the_order_first_seen():
    assert Dice.parse("2d8 + 1d6 + 1d8") == Dice(((3, Die.D8), (1, Die.D6)))
    assert str(Dice.parse("2d8 + 1d6 + 1d8")) == "3d8 + 1d6"


def test_the_bonus_is_one_number():
    assert str(Dice.parse("2d4 + 4 + 10")) == "2d4 + 14"
    assert str(Dice.parse("6d8 + 3 + 2")) == "6d8 + 5"


def test_dice_taken_away_do_not_merge_with_dice_added():
    # 2d4 - 1d4 rolls three dice; it isn't 1d4.
    dice = d(2, Die.D4) - d(1, Die.D4)
    assert dice.terms == ((2, Die.D4), (-1, Die.D4))
    assert dice.dice_count == 3


def test_a_count_of_zero_drops_the_group():
    assert d(0, Die.D6) == Dice.ZERO
    assert (d(2, Die.D6) * 0).is_zero


def test_adding():
    assert d(2, Die.D6) + 3 == Dice.parse("2d6 + 3")
    assert 3 + d(2, Die.D6) == Dice.parse("2d6 + 3")
    assert d(2, Die.D6) + d(1, Die.D6) + d(1, Die.D4) == Dice.parse("3d6 + 1d4")
    assert Dice.parse("2d8 + 3") + Dice.parse("1d8 + 1") == Dice.parse("3d8 + 4")


def test_subtracting_and_negating():
    assert d(1, Die.D8) - 1 == Dice.parse("1d8 - 1")
    assert 10 - d(1, Die.D6) == Dice.parse("-1d6 + 10")
    assert -(d(1, Die.D4) + 2) == Dice.parse("-1d4 - 2")


def test_multiplying_is_more_of_the_same_as_an_upcast_adds():
    assert Dice.parse("1d6 + 1") * 3 == Dice.parse("3d6 + 3")
    assert 2 * Dice.flat(5) == Dice.flat(10)
    # Cure Wounds with Disciple of Life: 2d8 + 3, and 2d8 + 1 per level up.
    assert Dice.parse("2d8 + 3") + Dice.parse("2d8 + 1") * 2 == Dice.parse("6d8 + 5")


def test_with_first_die_swaps_the_first_group_as_a_cantrip_grows():
    assert d(1, Die.D10, bonus=3).with_first_die(d(2, Die.D10)) == Dice.parse(
        "2d10 + 3"
    )
    assert Dice.parse("1d8 + 1d6").with_first_die(d(3, Die.D8)) == Dice.parse(
        "3d8 + 1d6"
    )
    # Green-Flame Blade's "0" before its first step is that step.
    assert Dice.ZERO.with_first_die(d(1, Die.D8)) == d(1, Die.D8)


def test_arithmetic_refuses_what_is_not_an_amount():
    with pytest.raises(TypeError):
        d(1, Die.D6) + 1.5  # type: ignore[operator]
    with pytest.raises(TypeError):
        d(1, Die.D6) * True  # type: ignore[operator]
    with pytest.raises(TypeError):
        d(1, Die.D6) + "1d4"  # type: ignore[operator]


# Rolling and statistics


class _Fixed:
    """An RNG that rolls each die's highest face."""

    def randint(self, a, b):
        return b


def test_a_roll_stays_within_the_minimum_and_maximum():
    dice = Dice.parse("2d6 + 1d4 - 1")
    rng = random.Random(7)
    rolls = {dice.roll(rng) for _ in range(500)}
    assert min(rolls) == dice.minimum == 2
    assert max(rolls) == dice.maximum == 15


def test_a_critical_hit_doubles_the_dice_not_the_bonus():
    dice = Dice.parse("2d6 + 3")
    assert dice.roll(_Fixed()) == 15
    assert dice.roll(_Fixed(), critical=True) == 27


def test_a_seeded_roll_is_repeatable():
    dice = Dice.parse("8d6")
    assert dice.roll(random.Random(1)) == dice.roll(random.Random(1))


def test_dice_taken_away_are_subtracted():
    assert (-d(1, Die.D4)).roll(_Fixed()) == -4
    assert (-d(1, Die.D4)).minimum == -4
    assert (-d(1, Die.D4)).maximum == -1


def test_averages():
    assert Dice.parse("2d6 + 3").average == 10.0
    assert Dice.parse("1d8").average == 4.5
    assert Dice.parse("1d8 + 2").stat_block_average == 6
    assert Dice.parse("23d12 + 69").stat_block_average == 218  # an Ancient Red Dragon
    assert Dice.flat(5).average == 5


def test_a_flat_amount_rolls_itself():
    assert Dice.flat(7).roll(random.Random(3)) == 7
    assert Dice.ZERO.roll() == 0


def test_is_zero_and_is_flat():
    assert Dice.ZERO.is_zero and Dice.ZERO.is_flat
    assert Dice.flat(5).is_flat and not Dice.flat(5).is_zero
    assert not d(1, Die.D4).is_flat


# Mistakes fail loudly


@pytest.mark.parametrize(
    "text",
    ["", "   ", "2d6 +", "2d6 3", "five", "2d0", "1d7", "2d6 + x", "++2", "1d0 fi"],
)
def test_parse_refuses_what_is_not_an_amount(text):
    with pytest.raises(ValueError):
        Dice.parse(text)


def test_a_parse_error_names_the_text_and_an_example():
    with pytest.raises(ValueError, match=r"'2d6 \+'.*'2d6 \+ 3'"):
        Dice.parse("2d6 +")


def test_an_unknown_die_lists_the_known_ones():
    with pytest.raises(ValueError, match="d7.*d4, d6, d8"):
        Dice.parse("1d7")


def test_dice_has_no_truth_value():
    with pytest.raises(TypeError, match="is None"):
        bool(Dice.ZERO)
    with pytest.raises(TypeError):
        if d(1, Die.D6):
            pass


def test_dice_is_never_equal_to_text():
    with pytest.raises(TypeError, match="Dice.parse"):
        _ = Dice.ZERO == "0"
    with pytest.raises(TypeError):
        _ = d(2, Die.D6) != "2d6"


def test_dice_is_not_equal_to_a_number():
    assert Dice.flat(5) != 5


def test_terms_must_be_dice():
    with pytest.raises(TypeError):
        Dice(((2, 6),))  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        Dice(((2.0, Die.D6),))  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        Dice((), bonus=True)


def test_dice_is_frozen_and_hashable():
    dice = d(2, Die.D6)
    with pytest.raises(AttributeError):
        dice.bonus = 3  # type: ignore[misc]
    with pytest.raises(AttributeError):
        del dice.terms
    assert {Dice.parse("2d6"): "a"}[dice] == "a"
    assert hash(Dice.parse("1d6 + 1d6")) == hash(dice)
    assert pickle.loads(pickle.dumps(dice)) == dice
    assert copy.deepcopy(dice) == dice


def test_asdict_keeps_dice_whole_and_json_refuses_it():
    """Not a dataclass: a walker of dataclasses doesn't open it into terms
    and bonus, so a writer that forgets its text fails loudly."""
    damage = _Damage("2d6 + 3", "fire")
    assert asdict(damage)["dice"] == d(2, Die.D6, bonus=3)
    with pytest.raises(TypeError):
        json.dumps(asdict(damage))


# Coercing


def test_coerce_takes_a_dice_text_or_a_number():
    dice = d(1, Die.D8)
    assert Dice.coerce(dice) is dice
    assert Dice.coerce("1d8") == dice
    assert Dice.coerce(5) == Dice.flat(5)
    with pytest.raises(TypeError):
        Dice.coerce(None)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        Dice.coerce(True)


def test_coerce_optional_reads_empty_text_as_none():
    assert Dice.coerce_optional(None) is None
    assert Dice.coerce_optional("") is None
    assert Dice.coerce_optional("1d6") == d(1, Die.D6)


def test_step_at_is_the_last_step_reached():
    steps = coerce_steps(((5, "2d8"), (11, "3d8"), (17, "4d8")))
    assert step_at(steps, 4) is None
    assert step_at(steps, 5) == d(2, Die.D8)
    assert step_at(steps, 16) == d(3, Die.D8)
    assert step_at(steps, 20) == d(4, Die.D8)
    assert step_at((), 20) is None


def test_coerce_steps():
    assert coerce_steps(((5, "2d8"), (11, d(3, Die.D8)))) == (
        (5, d(2, Die.D8)),
        (11, d(3, Die.D8)),
    )


# The Converted field


@converting_dataclass(frozen=True)
class _Damage:
    dice: Converted[Dice | str, Dice] = Converted(Dice.coerce)
    kind: str
    upcast: Converted[Dice | str | None, Dice | None] = Converted(
        Dice.coerce_optional, default=None
    )
    cantrip: Converted[
        tuple[tuple[int, Dice | str], ...], tuple[tuple[int, Dice], ...]
    ] = Converted(coerce_steps, default=())
    when: str = ""


def test_a_converted_field_takes_text_and_holds_dice():
    damage = _Damage("2d6 + 3", "fire", upcast="1d6", cantrip=((5, "2d6"),))
    assert damage.dice == d(2, Die.D6, bonus=3)
    assert damage.upcast == d(1, Die.D6)
    assert damage.cantrip == ((5, d(2, Die.D6)),)


def test_a_converted_field_takes_dice_too():
    dice = d(1, Die.D8)
    assert _Damage(dice, "cold").dice is dice


def test_converted_defaults():
    damage = _Damage("1d4", "acid")
    assert damage.upcast is None
    assert damage.cantrip == ()
    assert damage.when == ""


def test_a_converted_field_without_a_default_is_required():
    with pytest.raises(TypeError, match="dice"):
        _Damage(kind="fire")  # type: ignore[call-arg]


def test_bad_text_fails_as_the_object_is_built():
    with pytest.raises(ValueError, match="2d6 \\+"):
        _Damage("2d6 +", "fire")


def test_replace_fields_and_freezing_work_on_converted_fields():
    damage = _Damage("2d6", "fire")
    assert [f.name for f in fields(damage)] == [
        "dice",
        "kind",
        "upcast",
        "cantrip",
        "when",
    ]
    bigger = replace(damage, dice="3d6")
    assert bigger.dice == d(3, Die.D6) and bigger.kind == "fire"
    assert replace(damage, kind="cold").dice == damage.dice
    with pytest.raises(FrozenInstanceError):
        damage.dice = d(1, Die.D4)  # type: ignore[misc]


def test_converted_dataclasses_compare_hash_and_pickle_by_value():
    assert _Damage("2d6", "fire") == _Damage(d(2, Die.D6), "fire")
    assert hash(_Damage("2d6", "fire")) == hash(_Damage("1d6 + 1d6", "fire"))
    damage = _Damage("2d6", "fire", upcast="1d6")
    assert pickle.loads(pickle.dumps(damage)) == damage
    assert "Dice('2d6')" in repr(damage)


def test_die_notation():
    assert Die.D6.notation == "d6"
    assert [die.notation for die in Die][-1] == "d20"
