"""Core/Dice.py: the Dice value, its text form, and a field that converts
text to it (Notes/dice-object-plan.md, steps 1 and 5)."""

import ast
import pickle
import random
import re
import copy
import json
from dataclasses import asdict, dataclass
from pathlib import Path

import attr
import pytest

from Core.Definitions import Die
from Core.Dice import Dice, coerce_steps, step_at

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
        (Dice(2, Die.D6) + 3, "2d6 + 3"),
        (Dice(1, Die.D8) - 1, "1d8 - 1"),
        (Dice(2, Die.D6), "2d6"),
        (Dice(bonus=5), "5"),
        (Dice(bonus=-2), "-2"),
        (Dice(), "0"),
        (-Dice(1, Die.D4), "-1d4"),
        (Dice(1, Die.D8) - Dice(1, Die.D4), "1d8 - 1d4"),
        (Dice(2, Die.D6) + Dice(1, Die.D4) + 3, "2d6 + 1d4 + 3"),
    ],
)
def test_str_writes_amounts_as_the_code_writes_them(dice, text):
    assert str(dice) == text
    assert Dice.parse(text) == dice


@pytest.mark.parametrize(
    "text, dice",
    [
        ("2d6+3", Dice(2, Die.D6, bonus=3)),
        ("  2d6  +  3 ", Dice(2, Die.D6, bonus=3)),
        ("1d8 − 1", Dice(1, Die.D8, bonus=-1)),
        ("1d8 – 1", Dice(1, Die.D8, bonus=-1)),
        ("+5", Dice(bonus=5)),
        ("-1d4", -Dice(1, Die.D4)),
        ("d8", Dice(1, Die.D8)),
        ("0", Dice()),
        ("1d1", Dice(1, Die.D1)),
    ],
)
def test_parse_reads_the_ways_amounts_are_written(text, dice):
    assert Dice.parse(text) == dice


def test_signed_always_writes_the_sign():
    assert Dice(bonus=5).signed == "+5"
    assert Dice(1, Die.D4).signed == "+1d4"
    assert (-Dice(1, Die.D4)).signed == "-1d4"
    assert Dice(bonus=-2).signed == "-2"


def test_repr_shows_the_text():
    assert repr(Dice(2, Die.D6) + 3) == "Dice('2d6 + 3')"


# Normalising and arithmetic


def test_groups_of_the_same_die_merge_in_the_order_first_seen():
    assert Dice.parse("2d8 + 1d6 + 1d8") == Dice(3, Die.D8) + Dice(1, Die.D6)
    assert str(Dice.parse("2d8 + 1d6 + 1d8")) == "3d8 + 1d6"


def test_the_bonus_is_one_number():
    assert str(Dice.parse("2d4 + 4 + 10")) == "2d4 + 14"
    assert str(Dice.parse("6d8 + 3 + 2")) == "6d8 + 5"


def test_dice_taken_away_do_not_merge_with_dice_added():
    # 2d4 - 1d4 rolls three dice; it isn't 1d4.
    dice = Dice(2, Die.D4) - Dice(1, Die.D4)
    assert dice.terms == ((2, Die.D4), (-1, Die.D4))
    assert dice.dice_count == 3


def test_a_count_of_zero_drops_the_group():
    assert Dice(0, Die.D6) == Dice()
    assert (Dice(2, Die.D6) * 0).is_zero


def test_adding():
    assert Dice(2, Die.D6) + 3 == Dice.parse("2d6 + 3")
    assert 3 + Dice(2, Die.D6) == Dice.parse("2d6 + 3")
    assert Dice(2, Die.D6) + Dice(1, Die.D6) + Dice(1, Die.D4) == Dice.parse(
        "3d6 + 1d4"
    )
    assert Dice.parse("2d8 + 3") + Dice.parse("1d8 + 1") == Dice.parse("3d8 + 4")


def test_subtracting_and_negating():
    assert Dice(1, Die.D8) - 1 == Dice.parse("1d8 - 1")
    assert 10 - Dice(1, Die.D6) == Dice.parse("-1d6 + 10")
    assert -(Dice(1, Die.D4) + 2) == Dice.parse("-1d4 - 2")


def test_multiplying_is_more_of_the_same_as_an_upcast_adds():
    assert Dice.parse("1d6 + 1") * 3 == Dice.parse("3d6 + 3")
    assert 2 * Dice(bonus=5) == Dice(bonus=10)
    # Cure Wounds with Disciple of Life: 2d8 + 3, and 2d8 + 1 per level up.
    assert Dice.parse("2d8 + 3") + Dice.parse("2d8 + 1") * 2 == Dice.parse("6d8 + 5")


def test_with_first_die_swaps_the_first_group_as_a_cantrip_grows():
    assert Dice(1, Die.D10, bonus=3).with_first_die(Dice(2, Die.D10)) == Dice.parse(
        "2d10 + 3"
    )
    assert Dice.parse("1d8 + 1d6").with_first_die(Dice(3, Die.D8)) == Dice.parse(
        "3d8 + 1d6"
    )
    # Green-Flame Blade's "0" before its first step is that step.
    assert Dice().with_first_die(Dice(1, Die.D8)) == Dice(1, Die.D8)


def test_arithmetic_refuses_what_is_not_an_amount():
    with pytest.raises(TypeError):
        Dice(1, Die.D6) + 1.5  # type: ignore[operator]
    with pytest.raises(TypeError):
        Dice(1, Die.D6) * True  # type: ignore[operator]
    with pytest.raises(TypeError):
        Dice(1, Die.D6) + "1d4"  # type: ignore[operator]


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
    assert (-Dice(1, Die.D4)).roll(_Fixed()) == -4
    assert (-Dice(1, Die.D4)).minimum == -4
    assert (-Dice(1, Die.D4)).maximum == -1


def test_averages():
    assert Dice.parse("2d6 + 3").average == 10.0
    assert Dice.parse("1d8").average == 4.5
    assert Dice.parse("1d8 + 2").stat_block_average == 6
    assert Dice.parse("23d12 + 69").stat_block_average == 218  # an Ancient Red Dragon
    assert Dice(bonus=5).average == 5


def test_a_flat_amount_rolls_itself():
    assert Dice(bonus=7).roll(random.Random(3)) == 7
    assert Dice().roll() == 0


def test_is_zero_and_is_flat():
    assert Dice().is_zero and Dice().is_flat
    assert Dice(bonus=5).is_flat and not Dice(bonus=5).is_zero
    assert not Dice(1, Die.D4).is_flat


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
        bool(Dice())
    with pytest.raises(TypeError):
        if Dice(1, Die.D6):
            pass


def test_dice_is_not_equal_to_text():
    assert Dice() != "0"
    assert Dice(2, Die.D6) != "2d6"
    assert "2d6" not in (Dice(2, Die.D6),)


def test_dice_is_not_equal_to_a_number():
    assert Dice(bonus=5) != 5


def test_the_constructor_checks_its_types():
    with pytest.raises(TypeError):
        Dice(2, 6)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        Dice(2.0, Die.D6)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        Dice(bonus=True)
    with pytest.raises(TypeError, match="Die.D6"):
        Dice(2)


def test_dice_is_frozen_and_hashable():
    dice = Dice(2, Die.D6)
    with pytest.raises(AttributeError):
        dice.bonus = 3  # type: ignore[misc]
    with pytest.raises(AttributeError):
        del dice.terms  # type: ignore[misc]
    assert {Dice.parse("2d6"): "a"}[dice] == "a"
    assert hash(Dice.parse("1d6 + 1d6")) == hash(dice)
    assert pickle.loads(pickle.dumps(dice)) == dice
    assert copy.deepcopy(dice) == dice


@dataclass(frozen=True)
class _Holder:
    dice: Dice


def test_asdict_keeps_dice_whole_and_json_refuses_it():
    """Not a dataclass: a walker of dataclasses doesn't open it into terms
    and bonus, so a writer that forgets its text fails loudly."""
    holder = _Holder(Dice(2, Die.D6, bonus=3))
    assert asdict(holder)["dice"] == Dice(2, Die.D6, bonus=3)
    with pytest.raises(TypeError):
        json.dumps(asdict(holder))


# Coercing


def test_coerce_takes_a_dice_text_or_a_number():
    dice = Dice(1, Die.D8)
    assert Dice.coerce(dice) is dice
    assert Dice.coerce("1d8") == dice
    assert Dice.coerce(5) == Dice(bonus=5)
    with pytest.raises(TypeError):
        Dice.coerce(None)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        Dice.coerce(True)


def test_coerce_optional_reads_empty_text_as_none():
    assert Dice.coerce_optional(None) is None
    assert Dice.coerce_optional("") is None
    assert Dice.coerce_optional("1d6") == Dice(1, Die.D6)


def test_step_at_is_the_last_step_reached():
    steps = coerce_steps(((5, "2d8"), (11, "3d8"), (17, "4d8")))
    assert step_at(steps, 4) is None
    assert step_at(steps, 5) == Dice(2, Die.D8)
    assert step_at(steps, 16) == Dice(3, Die.D8)
    assert step_at(steps, 20) == Dice(4, Die.D8)
    assert step_at((), 20) is None


def test_coerce_steps():
    assert coerce_steps(((5, "2d8"), (11, Dice(3, Die.D8)))) == (
        (5, Dice(2, Die.D8)),
        (11, Dice(3, Die.D8)),
    )


# A field that converts text, as the combat model declares it


@attr.frozen
class _Damage:
    dice: Dice = attr.field(converter=Dice.coerce)
    kind: str
    upcast: Dice | None = attr.field(default=None, converter=Dice.coerce_optional)
    cantrip: tuple[tuple[int, Dice], ...] = attr.field(
        default=(), converter=coerce_steps
    )
    when: str = ""


def test_a_converted_field_takes_text_and_holds_dice():
    damage = _Damage("2d6 + 3", "fire", upcast="1d6", cantrip=((5, "2d6"),))
    assert damage.dice == Dice(2, Die.D6, bonus=3)
    assert damage.upcast == Dice(1, Die.D6)
    assert damage.cantrip == ((5, Dice(2, Die.D6)),)


def test_a_converted_field_takes_dice_too():
    dice = Dice(1, Die.D8)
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
    with pytest.raises(ValueError, match=r"2d6 \+"):
        _Damage("2d6 +", "fire")


def test_evolve_fields_and_freezing_work_on_converted_fields():
    damage = _Damage("2d6", "fire")
    assert [f.name for f in attr.fields(_Damage)] == [
        "dice",
        "kind",
        "upcast",
        "cantrip",
        "when",
    ]
    bigger = attr.evolve(damage, dice="3d6")
    assert bigger.dice == Dice(3, Die.D6) and bigger.kind == "fire"
    assert attr.evolve(damage, kind="cold").dice == damage.dice
    with pytest.raises(attr.exceptions.FrozenInstanceError):
        damage.dice = Dice(1, Die.D4)  # type: ignore[misc]


def test_converted_classes_compare_hash_and_pickle_by_value():
    assert _Damage("2d6", "fire") == _Damage(Dice(2, Die.D6), "fire")
    assert hash(_Damage("2d6", "fire")) == hash(_Damage("1d6 + 1d6", "fire"))
    damage = _Damage("2d6", "fire", upcast="1d6")
    assert pickle.loads(pickle.dumps(damage)) == damage
    assert "Dice('2d6')" in repr(damage)


def test_die_notation():
    assert Die.D6.notation == "d6"
    assert [die.notation for die in Die][-1] == "d20"
