"""The combat window's ApplyHooks (combat/fight/apply_hooks.py): each hands
over to the window's own method, which asks with its pop-ups and menus and
draws as it goes. So what the apply has left to draw so far is drawn
first, and the window reads the status line, the cards and the turn
column as they are at that point of the apply."""

from combat.lasting_effects.outcomes import AttackOutcome, FailedSaveOutcome, Outcome
from combat.fight.apply_hooks import HitAnswer
from combat.fight.saves import CustomEffect
from combat.fight.step import Step

from .state import CombatWindowState
from .steps import show_step


class WindowApplyHooks:
    def __init__(self, app: CombatWindowState, step: Step):
        self._app = app
        self._step = step

    def _show_so_far(self):
        """Draw what the apply has left to draw up to now."""
        show_step(self._app, self._step.take_result())

    def summon_from_spell(self, caster: dict, spell_name: str, slot_level: int):
        self._show_so_far()
        self._app._summon_from_spell(caster, spell_name, slot_level)

    def before_attack_roll(self, attacker: dict | None, target: dict):
        self._show_so_far()
        self._app._before_attack_roll(attacker, target)

    def before_hit(self, outcome: AttackOutcome) -> HitAnswer:
        self._show_so_far()
        hits, reduction = self._app._before_hit(outcome)
        return HitAnswer(hits, reduction)

    def after_attack(self, outcome: Outcome):
        self._show_so_far()
        self._app._after_attack(outcome)

    def reroll_failed_save(
        self, failed: FailedSaveOutcome, effect: CustomEffect
    ) -> bool:
        self._show_so_far()
        return self._app._reroll_failed_save(failed, effect)

    def deal_damage(
        self,
        target: dict,
        parts: list[tuple[int, str]],
        source: dict | None,
        *,
        check_resistance: bool,
        halved: bool,
        critical: bool,
    ) -> int:
        self._show_so_far()
        return self._app._deal_damage(
            target, parts, source, check_resistance, halved, critical=critical
        )
