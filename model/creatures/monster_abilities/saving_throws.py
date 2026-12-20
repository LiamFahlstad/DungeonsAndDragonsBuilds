"""A structured saving throw: a stat-block save sentence and its save row."""

from dataclasses import dataclass, field
from typing import Optional

from rules.abilities import Ability
from utils.wording import joined
from model.content.combat_area import CombatArea
from model.content.combat_effect import (
    CombatCondition,
    CombatDamage,
    CombatEffect,
    CombatPush,
    EffectRoll,
    RepeatSave,
)
from model.creatures.monster_abilities.base import MonsterAbility
from model.creatures.monster_abilities.stat_block_text import damage_text


@dataclass(kw_only=True, repr=False)
class SavingThrowEffect(MonsterAbility):
    """A saving-throw effect (a breath weapon, a gaze, another area effect)
    whose fields state each number once, from which it writes both what it
    says and what it does, as an attack does:
    - `description`: the stat-block sentence "<Ability> Saving Throw: DC N,
      <target>. Failure: ... Success: ...";
    - `combat_effects`: save_effect(), its one row.

    `dc` None is a summon's "DC equals your spell save DC": its row then takes
    its source's DC. `damage` is what a failure deals ("10 (3d6) Fire
    damage"), then `failure_effect`'s text after a comma; with no damage,
    `failure_effect` is the whole Failure text. `half_on_success` writes
    "Success: Half damage." ("Half damage only." when the failure says more
    than its damage); any other success is `success_effect`'s text. What the
    fields can't say is added: `failure_conditions` (the conditions a
    failure gives), `save_notes` (the row's notes), `area`, `repeat_save`
    and `push` (as CombatEffect has them: a failure's "pushed 10 feet
    straight away")."""

    ability: Ability = Ability.DEXTERITY
    dc: Optional[int] = 10
    target: str = ""
    damage: tuple[CombatDamage, ...] = ()
    half_on_success: bool = False
    failure_effect: str = ""
    success_effect: str = ""
    extra_ruling: str = ""
    failure_conditions: tuple[CombatCondition, ...] = ()
    save_notes: tuple[str, ...] = ()
    area: Optional[CombatArea] = None
    repeat_save: bool | RepeatSave = False
    push: Optional[CombatPush] = None
    # Written by the class, not passed in:
    description: str = field(init=False)
    combat_effects: tuple[CombatEffect, ...] = field(init=False, default=())

    def __post_init__(self) -> None:
        if self.half_on_success and (self.success_effect or not self.damage):
            raise ValueError(
                f"{self.name}: half_on_success writes its Success text, of its"
                " damage"
            )
        self.description = joined(
            self._save_sentence(),
            self._failure_sentence(),
            self._success_sentence(),
            self.extra_ruling,
        )
        self.combat_effects = (self.save_effect(),)

    def save_effect(self) -> CombatEffect:
        """Its save row, all from its fields."""
        return CombatEffect(
            roll=EffectRoll.SAVE,
            save_ability=self.ability,
            dc=self.dc,
            half_on_success=self.half_on_success,
            repeat_save=self.repeat_save,
            damage=self.damage,
            conditions=self.failure_conditions,
            notes=self.save_notes,
            area=self.area,
            push=self.push,
        )

    def _save_sentence(self) -> str:
        """ "Dexterity Saving Throw: DC 13, each creature in a 15-foot Cone." """
        dc = "equals your spell save DC" if self.dc is None else self.dc
        return f"{self.ability.value} Saving Throw: DC {dc}, {self.target}."

    def _failure_sentence(self) -> str:
        """ "Failure: 10 (3d6) Fire damage, and ..." or "Failure: <failure_effect>" """
        if not self.damage:
            return f"Failure: {self.failure_effect}"
        effect = f", {self.failure_effect}" if self.failure_effect else ""
        return f"Failure: {damage_text(self.name, self.damage)}{effect}."

    def _success_sentence(self) -> str:
        """ "Success: Half damage.", "Success: <success_effect>" or nothing."""
        if self.half_on_success:
            only = " only" if self.failure_effect else ""
            return f"Success: Half damage{only}."
        if self.success_effect:
            return f"Success: {self.success_effect}"
        return ""
