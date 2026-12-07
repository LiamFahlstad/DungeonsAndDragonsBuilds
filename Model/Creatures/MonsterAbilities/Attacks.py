"""Structured attacks: a stat-block attack sentence and its attack row."""

from dataclasses import dataclass
from typing import Optional, Unpack

from Model.Content.CombatEffect import (
    CombatCondition,
    CombatDamage,
    CombatEffect,
    EffectRoll,
)
from Model.Creatures.MonsterAbilities.Base import AbilityUse, MonsterAbility
from Model.Creatures.MonsterAbilities.StatBlockText import (
    damage_text,
    range_text,
    signed,
    then,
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


class AttackAbility(MonsterAbility):
    """A structured attack (MeleeAttack, RangedAttack, MeleeOrRangedAttack),
    whose arguments state each number once and build both what it says and
    what it does:
    - `description`: the stat-block sentence ("Melee Attack Roll: +5, reach
      5 ft. Hit: 7 (1d8 + 3) Slashing damage."), then `additional_ruling`;
    - `combat_effects`: attack_effect(), its attack row, then
      `extra_effects`.
    Neither is passed in. `damage` is what its hit deals, each with its
    type, as its attack row has it: `(CombatDamage("2d6 + 4",
    DamageType.BLUDGEONING), CombatDamage("1d6", DamageType.FIRE))` is "11
    (2d6 + 4) Bludgeoning damage plus 3 (1d6) Fire damage". What the
    arguments can't say is added: `hit_conditions`, a condition its hit
    gives, on the attack row; `hit_notes`, that row's notes (a rider the
    picker can't apply); and `extra_effects`, rows after it (a condition or
    save its hit brings, with its CombatTrigger, or a variant of the
    attack).

    A subclass passes its `roll` ("Melee", "Ranged", "Melee or Ranged"), its
    `distances` and any `bonus_note` on to this __init__; they aren't
    arguments of the subclass. Never build an AttackAbility itself: it
    doesn't keep those, so its repr and replace() wouldn't work."""

    derived_options = frozenset({"combat_effects"})

    def __init__(
        self,
        *,
        roll: str,
        distances: AttackDistances,
        bonus_note: str = "",
        name: str,
        attack_bonus: int = 0,
        damage: tuple[CombatDamage, ...],
        additional_ruling: str = "",
        hit_conditions: tuple[CombatCondition, ...] = (),
        hit_notes: tuple[str, ...] = (),
        extra_effects: tuple[CombatEffect, ...] = (),
        **use: Unpack[AbilityUse],
    ):
        self.attack_bonus = attack_bonus
        self.damage = damage
        self.additional_ruling = additional_ruling
        self.hit_conditions = hit_conditions
        self.hit_notes = hit_notes
        self.extra_effects = extra_effects
        self._distances = distances
        if not damage:
            raise ValueError(f"{name}: an attack's hit deals some damage")
        roll_text = (
            f"{roll} Attack Roll: {signed(attack_bonus)}{then(bonus_note)},"
            f" {distances.text()}"
        )
        hit = damage_text(name, damage)
        super().__init__(
            name,
            f"{roll_text} Hit: {hit}.{then(additional_ruling)}",
            combat_effects=(self.attack_effect(), *extra_effects),
            **use,
        )

    def attack_effect(self) -> CombatEffect:
        """Its attack row, all from its arguments."""
        return CombatEffect(
            roll=EffectRoll.ATTACK,
            attack_bonus=self.attack_bonus,
            damage=self.damage,
            conditions=self.hit_conditions,
            notes=self.hit_notes,
            reach_ft=self._distances.reach_ft,
            range_ft=self._distances.range_ft,
            long_range_ft=self._distances.long_range_ft,
        )


class MeleeAttack(AttackAbility):
    """A standard melee attack action (AttackAbility)."""

    def __init__(
        self,
        *,
        name: str,
        attack_bonus: int = 0,
        damage: tuple[CombatDamage, ...],
        additional_ruling: str = "",
        hit_conditions: tuple[CombatCondition, ...] = (),
        hit_notes: tuple[str, ...] = (),
        extra_effects: tuple[CombatEffect, ...] = (),
        reach_ft: int = 5,
        **use: Unpack[AbilityUse],
    ):
        self.reach_ft = reach_ft
        super().__init__(
            roll="Melee",
            distances=AttackDistances(reach_ft=reach_ft),
            name=name,
            attack_bonus=attack_bonus,
            damage=damage,
            additional_ruling=additional_ruling,
            hit_conditions=hit_conditions,
            hit_notes=hit_notes,
            extra_effects=extra_effects,
            **use,
        )


class RangedAttack(AttackAbility):
    """A standard ranged attack action (AttackAbility): thrown weapons, bows,
    ranged spell-like attacks."""

    def __init__(
        self,
        *,
        name: str,
        attack_bonus: int = 0,
        damage: tuple[CombatDamage, ...],
        additional_ruling: str = "",
        hit_conditions: tuple[CombatCondition, ...] = (),
        hit_notes: tuple[str, ...] = (),
        extra_effects: tuple[CombatEffect, ...] = (),
        range_ft: int = 30,
        long_range_ft: Optional[int] = None,
        **use: Unpack[AbilityUse],
    ):
        self.range_ft = range_ft
        self.long_range_ft = long_range_ft
        super().__init__(
            roll="Ranged",
            distances=AttackDistances(range_ft=range_ft, long_range_ft=long_range_ft),
            name=name,
            attack_bonus=attack_bonus,
            damage=damage,
            additional_ruling=additional_ruling,
            hit_conditions=hit_conditions,
            hit_notes=hit_notes,
            extra_effects=extra_effects,
            **use,
        )


class MeleeOrRangedAttack(AttackAbility):
    """A combined "Melee or Ranged Attack Roll" action (AttackAbility): a
    weapon usable either way, e.g. a dagger, or a spirit's slam that can
    also lash out at range. `attack_bonus_note` is a qualifier written after
    the bonus: "(with Advantage if the target is inside the revenant's
    space)"."""

    def __init__(
        self,
        *,
        name: str,
        attack_bonus: int = 0,
        damage: tuple[CombatDamage, ...],
        additional_ruling: str = "",
        hit_conditions: tuple[CombatCondition, ...] = (),
        hit_notes: tuple[str, ...] = (),
        extra_effects: tuple[CombatEffect, ...] = (),
        attack_bonus_note: str = "",
        reach_ft: int = 5,
        range_ft: int = 30,
        long_range_ft: Optional[int] = None,
        **use: Unpack[AbilityUse],
    ):
        self.attack_bonus_note = attack_bonus_note
        self.reach_ft = reach_ft
        self.range_ft = range_ft
        self.long_range_ft = long_range_ft
        super().__init__(
            roll="Melee or Ranged",
            distances=AttackDistances(
                reach_ft=reach_ft, range_ft=range_ft, long_range_ft=long_range_ft
            ),
            bonus_note=attack_bonus_note,
            name=name,
            attack_bonus=attack_bonus,
            damage=damage,
            additional_ruling=additional_ruling,
            hit_conditions=hit_conditions,
            hit_notes=hit_notes,
            extra_effects=extra_effects,
            **use,
        )
