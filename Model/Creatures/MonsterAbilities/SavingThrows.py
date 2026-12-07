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
from Model.Creatures.MonsterAbilities.StatBlockText import damage_text


class SavingThrowEffect(MonsterAbility):
    """A saving-throw effect (a breath weapon, a gaze, another area effect)
    whose arguments state each number once and build both what it says and
    what it does, as an attack does:
    - `description`: the stat-block sentence "<Ability> Saving Throw: DC N,
      <target>. Failure: ... Success: ...";
    - `combat_effects`: save_effect(), its one row.
    Neither is passed in.

    `dc` None is a summon's "DC equals your spell save DC": its row then takes
    its source's DC. `damage` is what a failure deals ("10 (3d6) Fire
    damage"), then `failure_effect`'s text after a comma; with no damage,
    `failure_effect` is the whole Failure text. `half_on_success` writes
    "Success: Half damage." ("Half damage only." when the failure says more
    than its damage); any other success is `success_effect`'s text. What the
    arguments can't say is added: `failure_conditions` (the conditions a
    failure gives), `save_notes` (the row's notes), `area` and `repeat_save`
    (as CombatEffect has them)."""

    derived_options = frozenset({"combat_effects"})

    def __init__(
        self,
        *,
        name: str,
        ability: Ability = Ability.DEXTERITY,
        dc: Optional[int] = 10,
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
        self.damage = damage
        self.half_on_success = half_on_success
        self.failure_effect = failure_effect
        self.success_effect = success_effect
        self.extra_ruling = extra_ruling
        self.failure_conditions = failure_conditions
        self.save_notes = save_notes
        self.area = area
        self.repeat_save = repeat_save
        if half_on_success and (success_effect or not damage):
            raise ValueError(
                f"{name}: half_on_success writes its Success text, of its damage"
            )
        sentences = [
            self._save_sentence(),
            self._failure_sentence(name),
            self._success_sentence(),
            extra_ruling,
        ]
        super().__init__(
            name,
            " ".join(sentence for sentence in sentences if sentence),
            combat_effects=(self.save_effect(),),
            **use,
        )

    def save_effect(self) -> CombatEffect:
        """Its save row, all from its arguments."""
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
        )

    def _save_sentence(self) -> str:
        """ "Dexterity Saving Throw: DC 13, each creature in a 15-foot Cone." """
        dc = "equals your spell save DC" if self.dc is None else self.dc
        return f"{self.ability.value} Saving Throw: DC {dc}, {self.target}."

    def _failure_sentence(self, name: str) -> str:
        """ "Failure: 10 (3d6) Fire damage, and ..." or "Failure: <failure_effect>" """
        if not self.damage:
            return f"Failure: {self.failure_effect}"
        effect = f", {self.failure_effect}" if self.failure_effect else ""
        return f"Failure: {damage_text(name, self.damage)}{effect}."

    def _success_sentence(self) -> str:
        """ "Success: Half damage.", "Success: <success_effect>" or nothing."""
        if self.half_on_success:
            only = " only" if self.failure_effect else ""
            return f"Success: Half damage{only}."
        if self.success_effect:
            return f"Success: {self.success_effect}"
        return ""
