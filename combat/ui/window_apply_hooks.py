"""The combat window's ApplyHooks (combat/fight/apply_hooks.py): each hands
over to the window's own method, which asks with its pop-ups and menus and
draws as it goes. So what the apply has left to draw so far is drawn
first, and the window reads the status line, the cards and the turn
column as they are at that point of the apply. Also what the window's
Settings make of the damage an apply deals (damage_settings)."""

from combat.lasting_effects.firings import HitFiring
from combat.lasting_effects.outcomes import Outcome, TriggerOutcome
from combat.fight.damage import DamageSettings
from combat.fight.saves import EffectOption
from combat.fight.step import Step

from .settings import CombatSettings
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

    def after_attack(self, outcome: Outcome):
        self._show_so_far()
        self._app._after_attack(outcome)

    def apply_row(
        self,
        owner: dict,
        target: dict,
        option: EffectOption,
        answers: TriggerOutcome | None,
        ticked: tuple[int, ...],
    ) -> bool:
        self._show_so_far()
        return self._app._apply_row(owner, target, option, answers, ticked)

    def edit_trigger(self, firing: HitFiring):
        self._show_so_far()
        self._app._edit_trigger(firing)


def damage_settings(settings: CombatSettings) -> DamageSettings:
    """What the GM's Settings say damage asks and rolls (damage.py's
    deal_hit)."""
    return DamageSettings(
        ask_triggers=settings.ask_triggers,
        ask_concentration_saves=settings.ask_concentration_saves,
        monsters_roll_concentration=settings.monsters_roll_concentration,
        monsters_roll_turn_dice=settings.monsters_roll_turn_dice,
    )
