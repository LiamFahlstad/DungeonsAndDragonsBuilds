"""Structured attacks: a stat-block attack sentence and its attack row."""

from typing import Optional, Unpack

from Model.Content.CombatEffect import (
    CombatCondition,
    CombatDamage,
    CombatEffect,
    EffectRoll,
)
from Model.Creatures.MonsterAbilities.Base import AbilityUse, MonsterAbility
from Model.Creatures.MonsterAbilities.StatBlockText import (
    _range_text,
    _stat_block_dice,
)


class AttackAbility(MonsterAbility):
    """A structured attack (MeleeAttack, RangedAttack, MeleeOrRangedAttack),
    whose arguments state each number once and build both what it says and
    what it does (Notes/monster-ability-effects-plan.md):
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

    A subclass keeps its distances (reach_ft, ...) before calling this
    __init__, which writes its sentence with _roll_text()."""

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
        **use: Unpack[AbilityUse],
    ):
        self.attack_bonus = attack_bonus
        self.damage = tuple(damage)
        self.additional_ruling = additional_ruling
        self.hit_conditions = hit_conditions
        self.hit_notes = hit_notes
        self.extra_effects = extra_effects
        if not self.damage:
            raise ValueError(f"{name}: an attack's hit deals some damage")
        parts = []
        for roll in self.damage:
            if roll.damage_type is None:
                raise ValueError(f"{name}: each damage needs its damage_type")
            parts.append(
                f"{_stat_block_dice(roll.dice)} {roll.damage_type.value} damage"
            )
        ruling = f" {additional_ruling}" if additional_ruling else ""
        super().__init__(
            name,
            f"{self._roll_text()} Hit: {' plus '.join(parts)}.{ruling}",
            combat_effects=(self.attack_effect(), *extra_effects),
            **use,
        )

    def attack_effect(self) -> CombatEffect:
        """Its attack row, all from its arguments."""
        reach, normal, far = self._distances()
        return CombatEffect(
            roll=EffectRoll.ATTACK,
            attack_bonus=self.attack_bonus,
            damage=self.damage,
            conditions=self.hit_conditions,
            notes=self.hit_notes,
            reach_ft=reach,
            range_ft=normal,
            long_range_ft=far,
        )

    def _roll_text(self) -> str:
        """The sentence's start, up to "Hit:" ("Melee Attack Roll: +5, reach
        5 ft.")."""
        raise NotImplementedError

    def _distances(self) -> tuple[Optional[int], Optional[int], Optional[int]]:
        """(reach_ft, range_ft, long_range_ft), a None for each it lacks."""
        raise NotImplementedError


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
            name=name,
            attack_bonus=attack_bonus,
            damage=damage,
            additional_ruling=additional_ruling,
            hit_conditions=hit_conditions,
            hit_notes=hit_notes,
            extra_effects=extra_effects,
            **use,
        )

    def _roll_text(self) -> str:
        return f"Melee Attack Roll: +{self.attack_bonus}, reach {self.reach_ft} ft."

    def _distances(self) -> tuple[Optional[int], Optional[int], Optional[int]]:
        return self.reach_ft, None, None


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
            name=name,
            attack_bonus=attack_bonus,
            damage=damage,
            additional_ruling=additional_ruling,
            hit_conditions=hit_conditions,
            hit_notes=hit_notes,
            extra_effects=extra_effects,
            **use,
        )

    def _roll_text(self) -> str:
        return (
            f"Ranged Attack Roll: +{self.attack_bonus}, range"
            f" {_range_text(self.range_ft, self.long_range_ft)}"
        )

    def _distances(self) -> tuple[Optional[int], Optional[int], Optional[int]]:
        return None, self.range_ft, self.long_range_ft


class MeleeOrRangedAttack(AttackAbility):
    """A combined "Melee or Ranged Attack Roll" action (AttackAbility): a
    weapon usable either way, e.g. a dagger, or a spirit's slam that can
    also lash out at range. `attack_bonus_note` covers a trailing qualifier
    appended directly after the bonus, e.g. " (with Advantage if the target
    is inside the revenant's space)"."""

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
            name=name,
            attack_bonus=attack_bonus,
            damage=damage,
            additional_ruling=additional_ruling,
            hit_conditions=hit_conditions,
            hit_notes=hit_notes,
            extra_effects=extra_effects,
            **use,
        )

    def _roll_text(self) -> str:
        return (
            f"Melee or Ranged Attack Roll: +{self.attack_bonus}{self.attack_bonus_note},"
            f" reach {self.reach_ft} ft. or range"
            f" {_range_text(self.range_ft, self.long_range_ft)}"
        )

    def _distances(self) -> tuple[Optional[int], Optional[int], Optional[int]]:
        return self.reach_ft, self.range_ft, self.long_range_ft
