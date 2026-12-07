"""MonsterAbility, the options every ability takes, and the reflection that
reads a class's arguments from its signature.

The one convention the reflection relies on: a class keeps each `__init__`
argument as an attribute of the same name (`self.creature_name =
creature_name`). `arguments()`, `replace()`, `==` and `repr` are built on
it, and test_every_ability_keeps_the_arguments_it_is_made_with checks it."""

import functools
import inspect
import typing
from dataclasses import dataclass as dataclass_decorator
from typing import Any, ClassVar, Optional, Self, TypedDict

from Model.Content.CombatEffect import CombatEffect, EffectRoll


@dataclass_decorator(frozen=True)
class MonsterCast:
    """A spell a MonsterAbility casts: its name as the spell list has it,
    the level it's cast at when the text says ("level 3 version"), and its
    uses per day when its Spellcasting gives them ("2/Day each: ..."); None
    for at will, or as often as the ability is used."""

    spell: str
    level: Optional[int] = None
    per_day: Optional[int] = None


class AbilityUse(TypedDict, total=False):
    """How an ability is used, which every MonsterAbility takes as keywords
    (MonsterAbility explains each): what a structured subclass passes on
    with `**use`."""

    recharge: Optional[int]
    per_day: Optional[int]
    legendary_cost: int
    at_turn_start: str
    casts: tuple[MonsterCast, ...]
    uses_ability: str
    moves_first: bool


class AbilityOptions(AbilityUse, total=False):
    """AbilityUse and the ability's combat effects: what a structured
    subclass that doesn't build its effects (a fixed-text trait) passes on
    with `**options`."""

    combat_effects: tuple[CombatEffect, ...]


class MonsterAbility:
    """One entry of a stat block (a trait, action, reaction, ...): its name and
    text as written, and what the combat UI acts on, so the fight never reads
    the text.

    - `combat_effects`: what using it does, one CombatEffect per picker row
      (its attack or save first); empty when there is nothing to apply.
    - `recharge`: the lowest d6 that brings it back (5 for "Recharge 5-6").
    - `per_day`: its uses per day ("2/Day").
    - `legendary_cost`: the legendary actions it costs ("Costs 2 Actions").
    - `at_turn_start`: what it does at the start of the monster's turn, which
      the turn column reminds of.
    - `casts`: the spells it casts (MonsterCast), each a picker row.
    - `uses_ability`: the other ability it makes or uses when that is its
      whole point ("makes one Rend attack"), without its "(Recharge ...)".
    - `moves_first`: it moves before using that ability.

    The name keeps its "(Recharge 5-6)" or "(2/Day)" for display. Write a
    plain MonsterAbility for text no structured subclass fits."""

    # The options every ability takes that this class works out from its own
    # arguments (an attack's combat_effects, Regeneration's at_turn_start).
    # They aren't its arguments, and passing one is a TypeError.
    derived_options: ClassVar[frozenset[str]] = frozenset()

    # Mutable, and equal by value: not usable as a set member or dict key.
    __hash__ = None  # type: ignore[assignment]

    def __init__(
        self,
        name: str,
        description: str,
        *,
        combat_effects: tuple[CombatEffect, ...] = (),
        recharge: Optional[int] = None,
        per_day: Optional[int] = None,
        legendary_cost: int = 1,
        at_turn_start: str = "",
        casts: tuple[MonsterCast, ...] = (),
        uses_ability: str = "",
        moves_first: bool = False,
    ):
        self.name = name
        self.description = description
        self.combat_effects = combat_effects
        self.recharge = recharge
        self.per_day = per_day
        self.legendary_cost = legendary_cost
        self.at_turn_start = at_turn_start
        self.casts = casts
        self.uses_ability = uses_ability
        self.moves_first = moves_first

    @classmethod
    def builds_its_effects(cls) -> bool:
        """Whether the class builds its combat effects from its arguments (an
        attack or a saving throw), so none are passed in."""
        return "combat_effects" in cls.derived_options

    def stated_reach_and_range(
        self,
    ) -> tuple[Optional[int], Optional[int], Optional[int]] | None:
        """(reach_ft, range_ft, long_range_ft) of its first attack effect that
        states a reach or a range, a None for each it lacks; None when no
        attack effect states either."""
        for effect in self.combat_effects:
            if effect.roll != EffectRoll.ATTACK:
                continue
            if effect.reach_ft is not None or effect.range_ft is not None:
                return effect.reach_ft, effect.range_ft, effect.long_range_ft
        return None

    def arguments(self) -> dict[str, Any]:
        """The arguments it was made with (ability_arguments), as it holds
        them now: what makes the same ability again."""
        return {name: getattr(self, name) for name in ability_arguments(type(self))}

    def replace(self, **changes: Any) -> Self:
        """The same ability made again with `changes` to its arguments, as
        dataclasses.replace does: what a structured one builds from them
        (its text, an attack's effects) is built anew."""
        return type(self)(**{**self.arguments(), **changes})

    def __eq__(self, other: object) -> bool:
        if type(other) is not type(self):
            return NotImplemented
        return vars(self) == vars(other)

    def __repr__(self) -> str:
        """As it would be written: its arguments, leaving out the options every
        ability takes where they are at their defaults."""
        shown = ", ".join(
            f"{name}={value!r}"
            for name, value in self.arguments().items()
            if not _is_default(name, value)
        )
        return f"{type(self).__name__}({shown})"


@functools.cache
def ability_arguments(kind: type[MonsterAbility]) -> dict[str, Any]:
    """The arguments `kind` is made with, by name, with their types: its
    __init__'s own, then for the `**use` / `**options` it passes on to
    MonsterAbility the keys of that TypedDict (AbilityUse, AbilityOptions),
    leaving out the options `kind` works out itself (derived_options)."""
    init = kind.__init__
    hints = typing.get_type_hints(init)
    found: dict[str, Any] = {}
    for param in inspect.signature(init).parameters.values():
        if param.name == "self":
            continue
        if param.kind is inspect.Parameter.VAR_KEYWORD:
            (options,) = typing.get_args(hints[param.name])
            for option, hint in typing.get_type_hints(options).items():
                if option not in kind.derived_options:
                    found.setdefault(option, hint)
        else:
            found[param.name] = hints.get(param.name, Any)
    return found


@functools.cache
def use_defaults() -> dict[str, Any]:
    """The options every ability takes (MonsterAbility's keyword arguments),
    with their defaults."""
    return {
        param.name: param.default
        for param in inspect.signature(MonsterAbility.__init__).parameters.values()
        if param.kind is inspect.Parameter.KEYWORD_ONLY
    }


def _is_default(name: str, value: Any) -> bool:
    """Whether `name` is an option every ability takes, at its default."""
    defaults = use_defaults()
    return name in defaults and value == defaults[name]
