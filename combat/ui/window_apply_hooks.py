"""The combat window's ApplyHooks (combat/fight/apply_hooks.py): each hands
over to the window's own method, which asks with its pop-ups and menus and
draws as it goes. So what the apply has left to draw so far is drawn
first, and the window reads the status line, the cards and the turn
column as they are at that point of the apply. Also what the window's
Settings make of the damage an apply deals (damage_settings)."""

from combat.lasting_effects.firings import HitFiring
from combat.lasting_effects.outcomes import TriggerOutcome
from combat.fight.damage import DamageSettings
from combat.fight.row_user import RowUser
from combat.fight.saves import EffectOption
from combat.fight.step import Step

from .settings import CombatSettings
from .state import CombatWindowState
from .steps import show_step


class WindowApplyHooks(RowUser):
    """A row is used as the window's own undo step (ConditionsMixin's
    _apply_row, which calls use_row), with the Use / Cast dialog's last DC
    and attack bonus for one the row leaves unset, as they are when the
    hooks are made. So use_row is called only on hooks made for that one
    row, as _apply_row makes them."""

    def __init__(self, app: CombatWindowState, step: Step):
        super().__init__(step, damage_settings(app.settings), app._custom_save)
        self._app = app

    def _show_so_far(self):
        """Draw what the apply has left to draw up to now."""
        show_step(self._app, self.step.take_result())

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
