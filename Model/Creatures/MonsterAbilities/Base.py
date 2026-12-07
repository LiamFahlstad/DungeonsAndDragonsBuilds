"""A creature's stat-block abilities (traits, actions, reactions, ...): the
free-form MonsterAbility and the structured subclasses that build the
standard 5e stat-block sentence from fields (MeleeAttack, SavingThrowEffect,
...). Shared by the monster catalog (Combat/Monsters), companions and wild
shapes (CharacterContent) and the combat engine.

They are plain classes. Each one's `__init__` names the arguments it is
made with and keeps each under its own name (`self.creature_name =
creature_name`); a structured one builds its name, text and combat effects
from them and passes those to MonsterAbility.__init__, with the options
every ability takes (AbilityOptions). ability_arguments() reads those
arguments from the signature: replace, == and repr rely on it."""

import functools
import inspect
import typing
from dataclasses import dataclass as dataclass_decorator
from typing import Any, Optional, Self, TypedDict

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
    """A single ability (trait, action, etc.) from a monster's stat block.

    `combat_effects` says what using it does in a fight, for the combat UI's
    Custom Effect picker and the turn column's buttons: one CombatEffect
    (Model/Content/CombatEffect.py) per way to use it, each a row of its own,
    the first its attack or save, then any applied as it hits (a condition
    its hit gives in a sentence of its own, a save its hit forces). The fight
    never reads the description (Notes/explicit-attributes-plan.md, Phase
    4.3): empty means nothing to apply (Multiattack). generate_monsters.py
    writes them from the standard stat-block sentences ("Melee Attack Roll:
    +5 ... Hit: 7 (1d8 + 3) Slashing damage";
    Combat/Fight/monster_effect_text.py). A hand-written stat block or a
    structured subclass below sets them by hand, also where the text says
    more than the reader would (an old-style "must succeed on a DC 11 Wisdom
    saving throw or ...", healing from a pool, a badge, a condition the text
    only gives sometimes) or for an ability with several uses (a cleric's
    Life Domain Magic: Cure Wounds, Bless, ...). An attack's effect says
    its reach and range (CombatEffect.reach_ft, range_ft, long_range_ft),
    which a structured attack below has as fields of its own instead.
    tests/test_monster_effect_text.py fails for an ability whose text has a
    roll and no effects, or an attack whose reach and range aren't its
    text's.

    The arguments after it are what the combat UI acts on, so it never
    reads them back out of the text (Notes/explicit-attributes-plan.md,
    Phase 4.2). generate_monsters.py fills them from the text
    (Model/Creatures/MonsterAbilityText.py); a hand-written stat block sets
    them by hand. The name keeps its "(Recharge 5-6)" or "(2/Day)" for
    display:
    - `recharge`: the lowest d6 that brings it back (5 for "Recharge 5-6");
    - `per_day`: its uses per day ("2/Day");
    - `legendary_cost`: the legendary actions it costs ("Costs 2 Actions");
    - `at_turn_start`: a trait's sentence saying what it does at the start
      of the monster's turn, which the turn column reminds of;
    - `casts`: the spells it casts (MonsterCast), each a picker row;
    - `uses_ability`: the name of the other ability it makes or uses, when
      that is its whole point ("The dragon makes one Rend attack"), without that
      ability's "(Recharge ...)"; `moves_first` if it moves before."""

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
        """As it would be written: its arguments, but the options every
        ability takes only where they aren't at their defaults."""
        shown = ", ".join(
            f"{k}={v!r}"
            for k, v in self.arguments().items()
            if not (k in _ABILITY_DEFAULTS and v == _ABILITY_DEFAULTS[k])
            and not (k == "combat_effects" and not v)
        )
        return f"{type(self).__name__}({shown})"


@functools.cache
def ability_arguments(kind: type[MonsterAbility]) -> dict[str, Any]:
    """The arguments `kind` is made with, by name, with their types: its
    __init__'s own, then for the `**use` / `**options` it passes on to
    MonsterAbility the keys of that TypedDict (AbilityUse, AbilityOptions).
    An ability keeps each under its own name."""
    init = kind.__init__
    hints = typing.get_type_hints(init)
    found: dict[str, Any] = {}
    for param in inspect.signature(init).parameters.values():
        if param.name == "self":
            continue
        if param.kind is inspect.Parameter.VAR_KEYWORD:
            (options,) = typing.get_args(hints[param.name])
            found.update(typing.get_type_hints(options))
        else:
            found[param.name] = hints.get(param.name, Any)
    return found


def builds_its_effects(ability: MonsterAbility) -> bool:
    """Whether `ability`'s class builds its combat effects from its
    arguments (an AttackAbility), so none are passed in."""
    return "combat_effects" not in ability_arguments(type(ability))


# The arguments every ability has for the combat UI, at their defaults: what
# repr leaves out.
_ABILITY_DEFAULTS = {
    param.name: param.default
    for param in inspect.signature(MonsterAbility.__init__).parameters.values()
    if param.kind is inspect.Parameter.KEYWORD_ONLY and param.name != "combat_effects"
}


def stated_reach_and_range(
    ability: MonsterAbility,
) -> tuple[Optional[int], Optional[int], Optional[int]] | None:
    """(reach_ft, range_ft, long_range_ft) of an ability's attack, a None for
    each it doesn't have: its first attack effect's fields
    (CombatEffect.reach_ft, ...: Notes/explicit-attributes-plan.md, Phase
    4.5; a structured attack's effect has its own fields'). None for one
    that states neither a reach nor a range."""
    for effect in ability.combat_effects:
        if effect.roll != EffectRoll.ATTACK:
            continue
        if effect.reach_ft is not None or effect.range_ft is not None:
            return effect.reach_ft, effect.range_ft, effect.long_range_ft
    return None
