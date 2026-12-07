"""Structured attacks: a stat-block attack sentence and its attack row."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import ClassVar, Optional

from Model.Content.CombatEffect import (
    CombatCondition,
    CombatDamage,
    CombatEffect,
    EffectRoll,
)
from Model.Creatures.MonsterAbilities.Base import MonsterAbility
from Model.Creatures.MonsterAbilities.StatBlockText import (
    damage_text,
    joined,
    range_text,
    signed,
)


@dataclass(frozen=True)
class AttackDistances:
    """How far an attack reaches or shoots, None for what it lacks."""

    reach_ft: Optional[int] = None
    range_ft: Optional[int] = None
    long_range_ft: Optional[int] = None

    def text(self) -> str:
        """ "reach 5 ft.", "range 80/320 ft." or "reach 5 ft. or range 30 ft." """
        parts = []
        if self.reach_ft is not None:
            parts.append(f"reach {self.reach_ft} ft.")
        if self.range_ft is not None:
            parts.append(f"range {range_text(self.range_ft, self.long_range_ft)}")
        return " or ".join(parts)


@dataclass(kw_only=True, repr=False)
class AttackAbility(MonsterAbility, ABC):
    """What MeleeAttack, RangedAttack and MeleeOrRangedAttack share: fields
    that state each number once, from which it writes both what it says and
    what it does:
    - `description`: the stat-block sentence ("Melee Attack Roll: +5, reach
      5 ft. Hit: 7 (1d8 + 3) Slashing damage."), then `additional_ruling`;
    - `combat_effects`: attack_effect(), its attack row, then
      `extra_effects`.

    `damage` is what its hit deals, each with its type, as its attack row has
    it: `(CombatDamage("2d6 + 4", DamageType.BLUDGEONING), CombatDamage("1d6",
    DamageType.FIRE))` is "11 (2d6 + 4) Bludgeoning damage plus 3 (1d6) Fire
    damage". `attack_bonus_note` is a qualifier written after the bonus:
    "(with Advantage if the target is inside the revenant's space)". What the
    fields can't say is added: `hit_conditions`, a condition its hit gives,
    on the attack row; `hit_notes`, that row's notes (a rider the picker
    can't apply); and `extra_effects`, rows after it (a condition or save its
    hit brings, with its CombatTrigger, or a variant of the attack)."""

    attack_bonus: int = 0
    attack_bonus_note: str = ""
    damage: tuple[CombatDamage, ...]
    additional_ruling: str = ""
    hit_conditions: tuple[CombatCondition, ...] = ()
    hit_notes: tuple[str, ...] = ()
    extra_effects: tuple[CombatEffect, ...] = ()
    # Written by the class, not passed in:
    description: str = field(init=False)
    combat_effects: tuple[CombatEffect, ...] = field(init=False, default=())

    # Its kind of attack roll, as the sentence starts: "Melee", "Ranged".
    roll: ClassVar[str]

    @property
    @abstractmethod
    def distances(self) -> AttackDistances:
        """How far it reaches or shoots, from its own fields."""

    def __post_init__(self) -> None:
        if not self.damage:
            raise ValueError(f"{self.name}: an attack's hit deals some damage")
        bonus = joined(signed(self.attack_bonus), self.attack_bonus_note)
        hit = damage_text(self.name, self.damage)
        self.description = joined(
            f"{self.roll} Attack Roll: {bonus}, {self.distances.text()}"
            f" Hit: {hit}.",
            self.additional_ruling,
        )
        self.combat_effects = (self.attack_effect(), *self.extra_effects)

    def attack_effect(self) -> CombatEffect:
        """Its attack row, all from its fields."""
        return CombatEffect(
            roll=EffectRoll.ATTACK,
            attack_bonus=self.attack_bonus,
            damage=self.damage,
            conditions=self.hit_conditions,
            notes=self.hit_notes,
            reach_ft=self.distances.reach_ft,
            range_ft=self.distances.range_ft,
            long_range_ft=self.distances.long_range_ft,
        )


@dataclass(kw_only=True, repr=False)
class MeleeAttack(AttackAbility):
    """A standard melee attack action (AttackAbility)."""

    roll: ClassVar[str] = "Melee"

    reach_ft: int = 5

    @property
    def distances(self) -> AttackDistances:
        return AttackDistances(reach_ft=self.reach_ft)


@dataclass(kw_only=True, repr=False)
class RangedAttack(AttackAbility):
    """A standard ranged attack action (AttackAbility): thrown weapons, bows,
    ranged spell-like attacks."""

    roll: ClassVar[str] = "Ranged"

    range_ft: int = 30
    long_range_ft: Optional[int] = None

    @property
    def distances(self) -> AttackDistances:
        return AttackDistances(range_ft=self.range_ft, long_range_ft=self.long_range_ft)


@dataclass(kw_only=True, repr=False)
class MeleeOrRangedAttack(AttackAbility):
    """A combined "Melee or Ranged Attack Roll" action (AttackAbility): a
    weapon usable either way, e.g. a dagger, or a spirit's slam that can
    also lash out at range."""

    roll: ClassVar[str] = "Melee or Ranged"

    reach_ft: int = 5
    range_ft: int = 30
    long_range_ft: Optional[int] = None

    @property
    def distances(self) -> AttackDistances:
        return AttackDistances(
            reach_ft=self.reach_ft,
            range_ft=self.range_ft,
            long_range_ft=self.long_range_ft,
        )
