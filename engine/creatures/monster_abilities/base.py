"""MonsterAbility, the dataclass every stat-block ability is; MonsterCast,
a spell one casts; AttackSet, attacks its Multiattack makes; and
AttackDistances, how far an attack goes.

Every ability is a dataclass, so `dataclasses.replace`, `==` and
`dataclasses.fields` work on all of them. A structured subclass writes some
fields itself (its text, its effects) from the others; see MonsterAbility."""

import math
from dataclasses import KW_ONLY, dataclass, fields
from typing import Optional

from combat_effects.combat_effect import CombatEffect, EffectRoll
from engine.creatures.monster_abilities.stat_block_text import (
    listed,
    number_word,
    range_text,
)


@dataclass(frozen=True)
class MonsterCast:
    """A spell a MonsterAbility casts: its name as the spell list has it,
    the level it's cast at when the text says ("level 3 version"), and its
    uses per day when its Spellcasting gives them ("2/Day each: ..."); None
    for at will, or as often as the ability is used."""

    spell: str
    level: Optional[int] = None
    per_day: Optional[int] = None


@dataclass(frozen=True)
class AttackSet:
    """Attacks a Multiattack makes: `count` of them, each with any one of
    `names`, the attacks' names without their "(Recharge ...)". AttackSet(2,
    ("Rend",)) is "two Rend attacks", AttackSet(2, ("Mace", "Sling")) "two
    attacks, using Mace or Sling in any combination".

    `hp_each`: a swarm's, which makes one attack for each so many Hit Points
    it has left, a part of them counting, and at most `count`: AttackSet(5,
    ("Smash",), hp_each=10) makes 3 attacks with 21 to 30 Hit Points left."""

    count: int
    names: tuple[str, ...]
    hp_each: Optional[int] = None

    def __post_init__(self) -> None:
        if self.count < 1:
            raise ValueError(f"an AttackSet makes at least 1 attack, not {self.count}")
        if not self.names:
            raise ValueError("an AttackSet needs the name of an attack")
        if self.hp_each is not None and self.hp_each < 1:
            raise ValueError(f"hp_each must be at least 1, not {self.hp_each}")

    def count_at(self, hp: int) -> int:
        """How many attacks it makes with `hp` Hit Points left."""
        if self.hp_each is None:
            return self.count
        return min(self.count, math.ceil(hp / self.hp_each))

    def text(self) -> str:
        """ "two Rend attacks", "one Bite attack" or "two attacks, using Mace or
        Sling in any combination". It doesn't say hp_each."""
        attacks = "attack" if self.count == 1 else "attacks"
        if len(self.names) == 1:
            return f"{number_word(self.count)} {self.names[0]} {attacks}"
        return (
            f"{number_word(self.count)} {attacks}, using"
            f" {listed(self.names, 'or')} in any combination"
        )


@dataclass(frozen=True)
class AttackDistances:
    """How far an attack reaches or shoots, None for what it lacks."""

    reach_ft: Optional[int] = None
    range_ft: Optional[int] = None
    long_range_ft: Optional[int] = None

    @classmethod
    def stated_by(cls, effect: CombatEffect) -> "AttackDistances | None":
        """The distances an attack effect states; None for an effect that
        isn't an attack or states neither a reach nor a range."""
        if effect.roll != EffectRoll.ATTACK:
            return None
        if effect.reach_ft is None and effect.range_ft is None:
            return None
        return cls(effect.reach_ft, effect.range_ft, effect.long_range_ft)

    def text(self) -> str:
        """ "reach 5 ft.", "range 80/320 ft." or "reach 5 ft. or range 30 ft." """
        parts = []
        if self.reach_ft is not None:
            parts.append(f"reach {self.reach_ft} ft.")
        if self.range_ft is not None:
            parts.append(f"range {range_text(self.range_ft, self.long_range_ft)}")
        return " or ".join(parts)


@dataclass(repr=False)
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
    - `attacks`: the attacks its Multiattack makes (AttackSet), all of them;
      empty when they don't fit an AttackSet, and for any other ability.

    The name keeps its "(Recharge 5-6)" or "(2/Day)" for display. Write a
    plain MonsterAbility for text no structured subclass fits.

    A structured subclass is a dataclass too (`@dataclass(kw_only=True,
    repr=False)`, so it keeps this repr). It declares its arguments as
    fields, then, under "Written by the class, not passed in", the fields it
    writes as `field(init=False)`: a fixed one with its value as default,
    the others set in `__post_init__` (pyright asks for a default on one that
    overrides a field with a default). Passing a written field is an error.
    Change an ability with `dataclasses.replace`, which writes them again;
    assigning a field would leave its text stale."""

    name: str
    description: str
    _: KW_ONLY
    combat_effects: tuple[CombatEffect, ...] = ()
    recharge: Optional[int] = None
    per_day: Optional[int] = None
    legendary_cost: int = 1
    at_turn_start: str = ""
    casts: tuple[MonsterCast, ...] = ()
    uses_ability: str = ""
    moves_first: bool = False
    attacks: tuple[AttackSet, ...] = ()

    def stated_distances(self) -> AttackDistances | None:
        """The distances of its first attack effect that states a reach or a
        range; None when no attack effect states either."""
        for effect in self.combat_effects:
            distances = AttackDistances.stated_by(effect)
            if distances is not None:
                return distances
        return None

    def __repr__(self) -> str:
        """As it would be written: the arguments it was made with, leaving out
        those at their default."""
        shown = ", ".join(
            f"{field.name}={getattr(self, field.name)!r}"
            for field in fields(self)
            if field.init and getattr(self, field.name) != field.default
        )
        return f"{type(self).__name__}({shown})"
