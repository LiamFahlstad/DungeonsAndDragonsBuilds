"""A structured saving throw: a stat-block save sentence and its save row."""

from typing import Optional, Unpack

from Core.Definitions import Ability
from Model.Content.CombatArea import CombatArea
from Model.Content.CombatEffect import (
    CombatCondition,
    CombatDamage,
    CombatEffect,
    EffectRoll,
    RepeatSave,
)
from Model.Creatures.MonsterAbilities.Base import AbilityUse, MonsterAbility
from Model.Creatures.MonsterAbilities.StatBlockText import (
    _damage_type,
    _stat_block_dice,
)


class SavingThrowEffect(MonsterAbility):
    """A saving-throw-based effect (breath weapons, gazes, other area
    effects) whose arguments state each number once and build both what it
    says and what it does (Notes/monster-ability-effects-plan.md, Q2), as
    an AttackAbility does:
    - `description`: the stat-block sentence "<Ability> Saving Throw: DC N,
      <target>. Failure: ... Success: ...";
    - `combat_effects`: save_effect(), its one row.
    Neither is passed in.

    `damage` is what a failure deals, each with its type ("10 (3d6) Fire
    damage"), then `failure_effect`'s text after a comma; with no damage,
    `failure_effect` is the whole Failure text. `half_on_success` writes
    "Success: Half damage." ("Half damage only." when the failure says more
    than its damage); any other success is `success_effect`'s text. `dc` is
    prose instead of a number when the stat block doesn't fix one, e.g. a
    summon's "equals your spell save DC": its row then takes its source's.
    What the arguments can't say is added: `failure_conditions` (the
    conditions a failure gives), `save_notes` (the row's notes), `area` and
    `repeat_save` (as CombatEffect has them)."""

    def __init__(
        self,
        *,
        name: str,
        ability: Ability = Ability.DEXTERITY,
        dc: int | str = 10,
        target: str = "",
        damage: tuple[CombatDamage, ...] = (),
        half_on_success: bool = False,
        failure_effect: str = "",
        success_effect: str = "",
        extra_ruling: str = "",
        failure_conditions: tuple[CombatCondition, ...] = (),
        save_notes: tuple[str, ...] = (),
        area: Optional[CombatArea] = None,
        repeat_save: bool | RepeatSave = False,
        **use: Unpack[AbilityUse],
    ):
        self.ability = ability
        self.dc = dc
        self.target = target
        self.damage = tuple(damage)
        self.half_on_success = half_on_success
        self.failure_effect = failure_effect
        self.success_effect = success_effect
        self.extra_ruling = extra_ruling
        self.failure_conditions = failure_conditions
        self.save_notes = save_notes
        self.area = area
        self.repeat_save = repeat_save
        if half_on_success and (success_effect or not self.damage):
            raise ValueError(
                f"{name}: half_on_success writes its Success text, of its damage"
            )
        sentences = [f"{ability.value} Saving Throw: DC {dc}, {target}."]
        if self.damage:
            failure_text = " plus ".join(
                f"{_stat_block_dice(roll.dice)} {_damage_type(name, roll).value} damage"
                for roll in self.damage
            )
            if failure_effect:
                failure_text += f", {failure_effect}"
            failure_text += "."
        else:
            failure_text = failure_effect
        sentences.append(f"Failure: {failure_text}")
        if half_on_success:
            only = " only" if failure_effect else ""
            sentences.append(f"Success: Half damage{only}.")
        elif success_effect:
            sentences.append(f"Success: {success_effect}")
        if extra_ruling:
            sentences.append(extra_ruling)
        super().__init__(
            name,
            " ".join(sentences),
            combat_effects=(self.save_effect(),),
            **use,
        )

    def save_effect(self) -> CombatEffect:
        """Its save row, all from its arguments."""
        return CombatEffect(
            roll=EffectRoll.SAVE,
            save_ability=self.ability,
            dc=self.dc if isinstance(self.dc, int) else None,
            half_on_success=self.half_on_success,
            repeat_save=self.repeat_save,
            damage=self.damage,
            conditions=self.failure_conditions,
            notes=self.save_notes,
            area=self.area,
        )
