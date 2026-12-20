"""An amount of dice as a value: `Dice`, instead of text like "2d6 + 3".

Text becomes a `Dice` once, where it enters (content as written, a fight
log, what the GM types, rules text), and turns back into text only for
display, as `str(dice)`. Notes/dice-object-plan.md has the whole plan.

    Dice(2, Die.D6, bonus=3)  # 2d6 + 3
    Dice(1, Die.D8) + 2       # 1d8 + 2
    Dice(bonus=5), Dice()     # 5, 0
    Dice.parse("1d8 - 1")     # text, at a boundary

Content keeps writing dice as text: an attrs field with
`converter=Dice.coerce` (the combat model, model/content/Combat*.py) turns
the text into a `Dice` as the object is built.
"""

from __future__ import annotations

import math
import random
import re
from typing import Iterable, Protocol

import attr
from enum import Enum

# "2d6", "d8", "5", each with its sign: the pieces an amount is a sum of.
# Spaces may go around a sign, not inside a term.
_TERM = re.compile(r"\s*([+-])?\s*(?:(\d*)d(\d+)|(\d+))\s*")
_MINUS_SIGNS = "−–"  # − and –, as rules text writes a minus


class _Random(Protocol):
    def randint(self, a: int, b: int) -> int: ...


@attr.frozen(init=False, repr=False)
class Dice:
    """An amount: groups of dice plus a flat bonus. "2d6 + 1d4 + 3" is
    terms ((2, D6), (1, D4)) with bonus 3; "5" is no terms and bonus 5.

        Dice(2, Die.D6, bonus=3)          # 2d6 + 3
        Dice(1, Die.D8) + Dice(1, Die.D6) # more than one kind of die
        Dice(bonus=5)                     # 5
        Dice()                            # 0

    Terms are normalised: groups with the same die and sign merge ("2d8 +
    1d8" is 3d8), in the order first seen, and the bonus is one number
    ("2d4 + 4 + 10" is 2d4 + 14). A negative count is dice taken away:
    Bane's -1d4. "1d8 - 1d4" keeps both, since it isn't 0d4 and a roll of
    it isn't a roll of 1d8 - 1d4 merged.

    There's no truthiness: `bool(dice)` raises TypeError, so code says
    `dice is None`, `dice.is_zero` or `dice.is_flat`.

    An attrs class, not a dataclass: dataclasses.asdict keeps it whole
    instead of opening it into terms and bonus. A writer of JSON must give
    its text (combat/fight/encounter_log.py does)."""

    terms: tuple[tuple[int, Die], ...]
    bonus: int

    def __init__(self, count: int = 0, die: Die | None = None, bonus: int = 0):
        if die is None and count:
            raise TypeError(f"{count} dice of what? Write Dice({count}, Die.D6)")
        self._set(() if die is None else ((count, die),), bonus)

    @classmethod
    def _of(cls, terms: Iterable[tuple[int, Die]], bonus: int) -> Dice:
        """A Dice of these terms and bonus: what the arithmetic builds."""
        dice = cls.__new__(cls)
        dice._set(terms, bonus)
        return dice

    def _set(self, terms: Iterable[tuple[int, Die]], bonus: int) -> None:
        merged: dict[tuple[Die, bool], int] = {}
        for count, die in terms:
            if isinstance(count, bool) or not isinstance(count, int):
                raise TypeError(f"a dice count is an int, got {count!r}")
            if not isinstance(die, Die):
                raise TypeError(f"a die is a Die, got {die!r}")
            if count:
                key = (die, count < 0)
                merged[key] = merged.get(key, 0) + count
        if isinstance(bonus, bool) or not isinstance(bonus, int):
            raise TypeError(f"a bonus is an int, got {bonus!r}")
        # Frozen: attrs' own way to set a field in a hand-written __init__.
        object.__setattr__(
            self, "terms", tuple((count, die) for (die, _), count in merged.items())
        )
        object.__setattr__(self, "bonus", bonus)

    # Building one from text

    @classmethod
    def parse(cls, text: str) -> Dice:
        """The amount `text` writes: "2d6 + 3", "2d6+3", "1d8 − 1", "+5",
        "-1d4", "d8" (one d8), "0". Raises ValueError for anything else,
        "" included: no amount is None, not a Dice."""
        if not isinstance(text, str):
            raise TypeError(f"Dice.parse takes text, got {text!r}")
        compact = re.sub(f"[{_MINUS_SIGNS}]", "-", text).strip()
        if not compact:
            raise ValueError("'' is not an amount; no amount is None")
        terms: list[tuple[int, Die]] = []
        bonus = 0
        position = 0
        while position < len(compact):
            match = _TERM.match(compact, position)
            # Every term after the first needs its sign: "2d6 3" isn't one.
            if match is None or (position and match[1] is None):
                raise ValueError(
                    f"{text!r} is not an amount like '2d6 + 3', '1d8', '-1d4' or '5'"
                )
            sign = -1 if match[1] == "-" else 1
            if match[4] is not None:
                bonus += sign * int(match[4])
            else:
                sides = int(match[3])
                try:
                    die = Die(sides)
                except ValueError:
                    raise ValueError(
                        f"{text!r} has a d{sides}; the dice are"
                        f" {', '.join(member.notation for member in Die)}"
                    ) from None
                terms.append((sign * int(match[2] or 1), die))
            position = match.end()
        return cls._of(terms, bonus)

    @classmethod
    def coerce(cls, value: Dice | str | int) -> Dice:
        """`value` as a Dice: a Dice as it is, text parsed, an int flat."""
        if isinstance(value, Dice):
            return value
        if isinstance(value, str):
            return cls.parse(value)
        if isinstance(value, int) and not isinstance(value, bool):
            return cls(bonus=value)
        raise TypeError(
            f"{value!r} is not dice: give a Dice, text like '2d6 + 3' or an int"
        )

    @classmethod
    def coerce_optional(cls, value: Dice | str | int | None) -> Dice | None:
        """As coerce, with None (or "", content's old way to say it) as None."""
        if value is None or (isinstance(value, str) and not value.strip()):
            return None
        return cls.coerce(value)

    # Reading one

    @property
    def is_zero(self) -> bool:
        """No dice and no bonus: "0"."""
        return not self.terms and self.bonus == 0

    @property
    def is_flat(self) -> bool:
        """No dice: a number, "5" or "0"."""
        return not self.terms

    @property
    def dice_count(self) -> int:
        """How many dice it rolls, taken-away ones counted too."""
        return sum(abs(count) for count, _ in self.terms)

    @property
    def average(self) -> float:
        """The exact average: 2d6 + 3 is 10.0, 1d8 4.5."""
        return sum(count * die.average for count, die in self.terms) + self.bonus

    @property
    def stat_block_average(self) -> int:
        """The average as a stat block writes it, rounded down: 1d8 + 2 is 6."""
        return math.floor(self.average)

    @property
    def minimum(self) -> int:
        return self.bonus + sum(
            count if count > 0 else count * die.value for count, die in self.terms
        )

    @property
    def maximum(self) -> int:
        return self.bonus + sum(
            count * die.value if count > 0 else count for count, die in self.terms
        )

    @property
    def critical(self) -> Dice:
        """What a Critical Hit rolls: the dice twice over, the bonus once.
        1d6 + 2 is 2d6 + 2."""
        return Dice._of(((count * 2, die) for count, die in self.terms), self.bonus)

    @property
    def signed(self) -> str:
        """The text with its sign always written: "+5", "+1d4", "-1d4"."""
        text = str(self)
        return text if text.startswith("-") else f"+{text}"

    def __str__(self) -> str:
        parts: list[str] = []
        for count, die in self.terms:
            parts.append(
                _signed_part(f"{abs(count)}{die.notation}", count < 0, not parts)
            )
        if self.bonus or not parts:
            parts.append(_signed_part(str(abs(self.bonus)), self.bonus < 0, not parts))
        return "".join(parts)

    def __repr__(self) -> str:
        return f"Dice({str(self)!r})"

    # Rolling one

    def roll(self, rng: _Random = random, critical: bool = False) -> int:
        """The total of one roll. A Critical Hit rolls the dice twice over,
        not the bonus. Rules such as "damage can't go below 0" are the
        applying code's."""
        times = 2 if critical else 1
        total = self.bonus
        for count, die in self.terms:
            rolled = sum(rng.randint(1, die.value) for _ in range(abs(count) * times))
            total += rolled if count > 0 else -rolled
        return total

    # Arithmetic

    def __add__(self, other: Dice | int) -> Dice:
        if isinstance(other, Dice):
            return Dice._of(self.terms + other.terms, self.bonus + other.bonus)
        if isinstance(other, int) and not isinstance(other, bool):
            return Dice._of(self.terms, self.bonus + other)
        return NotImplemented

    def __radd__(self, other: int) -> Dice:
        return self.__add__(other)

    def __neg__(self) -> Dice:
        return Dice._of(((-count, die) for count, die in self.terms), -self.bonus)

    def __sub__(self, other: Dice | int) -> Dice:
        if isinstance(other, (Dice, int)) and not isinstance(other, bool):
            return self + -other
        return NotImplemented

    def __rsub__(self, other: int) -> Dice:
        return -self + other

    def __mul__(self, times: int) -> Dice:
        """`times` of it: (1d6 + 1) * 3 is 3d6 + 3, as an upcast adds."""
        if isinstance(times, bool) or not isinstance(times, int):
            return NotImplemented
        return Dice._of(
            ((count * times, die) for count, die in self.terms), self.bonus * times
        )

    def __rmul__(self, times: int) -> Dice:
        return self.__mul__(times)

    def with_first_die(self, step: Dice) -> Dice:
        """Its first group of dice swapped for `step`'s dice, as a cantrip's
        grow: 1d10 + 3 with 2d10 is 2d10 + 3. With no dice ("0":
        Green-Flame Blade's before its first step) it's `step` added on."""
        rest = self.terms[1:] if self.terms else ()
        return Dice._of(step.terms + rest, self.bonus + step.bonus)

    def __bool__(self) -> bool:
        raise TypeError(
            f"{self!r} has no truth value: say `is None`, `.is_zero` or `.is_flat`"
        )


def _signed_part(text: str, negative: bool, first: bool) -> str:
    if first:
        return f"-{text}" if negative else text
    return f" - {text}" if negative else f" + {text}"


def coerce_steps(
    steps: Iterable[tuple[int, Dice | str]],
) -> tuple[tuple[int, Dice], ...]:
    """A track of (level, dice) steps with each step's dice as a Dice, for a
    cantrip's dice or a feature's dice track: ((5, "2d8"), ...)."""
    return tuple((level, Dice.coerce(dice)) for level, dice in steps)


def step_at(steps: Iterable[tuple[int, Dice]], level: int) -> Dice | None:
    """The dice of the last step reached at `level`, or None before the
    first: ((5, 2d8), (11, 3d8)) at level 7 is 2d8."""
    reached = [dice for at, dice in steps if at <= level]
    return reached[-1] if reached else None


class DiceRollCondition(str, Enum):
    ADVANTAGE = "Advantage"
    DISADVANTAGE = "Disadvantage"
    NEUTRAL = "Neutral"


def combine_roll_conditions(conditions) -> DiceRollCondition:
    """The roll to make given every Advantage/Disadvantage source: having both
    cancels out to a straight roll, however many of each there are."""
    advantage = DiceRollCondition.ADVANTAGE in conditions
    disadvantage = DiceRollCondition.DISADVANTAGE in conditions
    if advantage == disadvantage:
        return DiceRollCondition.NEUTRAL
    return DiceRollCondition.ADVANTAGE if advantage else DiceRollCondition.DISADVANTAGE


class Die(int, Enum):
    D1 = 1
    D4 = 4
    D6 = 6
    D8 = 8
    D10 = 10
    D12 = 12
    D20 = 20

    @property
    def average(self) -> float:
        return (self.value + 1) / 2

    @property
    def notation(self) -> str:
        """The die as dice text writes it: "d6"."""
        return f"d{self.value}"

    @classmethod
    def die_from_value(cls, value: int) -> "Die":
        for die in Die:
            if die.value == value:
                return die
        raise ValueError(f"No Die found with value {value}")

    def average_with_advantage(self) -> float:
        sides = self.value
        return sum(
            k * ((k / sides) ** 2 - ((k - 1) / sides) ** 2) for k in range(1, sides + 1)
        )

    def average_with_disadvantage(self) -> float:
        sides = self.value
        return sum(
            k * (((sides - k + 1) / sides) ** 2 - ((sides - k) / sides) ** 2)
            for k in range(1, sides + 1)
        )
