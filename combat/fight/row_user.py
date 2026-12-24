"""The ApplyHooks (combat/fight/apply_hooks.py) base that every caller of
apply.py's apply_effect subclasses: apply_row uses a triggered row on the
caller's Step (use_row), and edit_trigger is the caller's own.

A caller that wraps each row in something of its own overrides apply_row
and calls use_row inside it: the combat window makes each row an undo step
of its own, so that one used as the fight starts, outside any other, can
be undone (combat/ui/window_apply_hooks.py)."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field

from combat.lasting_effects.firings import HitFiring
from combat.lasting_effects.outcomes import TriggerOutcome

from .apply import apply_row
from .damage import DamageSettings
from .saves import EffectOption
from .step import Step


@dataclass
class RowUser(ABC):
    """Uses a triggered row on `step` as the Use / Cast dialog would apply it
    picked and left as it is. `settings`: what the damage it deals asks and
    rolls. `last_save`: the DC and attack bonus a row that leaves them unset
    uses (the window's: the dialog's last; nobody else's has any)."""

    step: Step
    settings: DamageSettings
    last_save: dict = field(default_factory=dict)

    def apply_row(
        self,
        owner: dict,
        target: dict,
        option: EffectOption,
        answers: TriggerOutcome | None,
        ticked: tuple[int, ...],
    ) -> bool:
        """The hook a triggered row comes through: use_row."""
        return self.use_row(owner, target, option, answers, ticked)

    def use_row(
        self,
        owner: dict,
        target: dict,
        option: EffectOption,
        answers: TriggerOutcome | None,
        ticked: tuple[int, ...],
    ) -> bool:
        """Use owner's picker row `option` on target with apply.py's
        apply_row, as the answer to `answers` (a Critical Hit's dice twice),
        with the conditional parts `ticked` for target. Returns whether it
        was applied: not if owner is out of what it spends."""
        applied = apply_row(
            self.step,
            owner,
            target,
            option,
            answers,
            ticked,
            last_save=self.last_save,
            hooks=self,
            settings=self.settings,
        )
        return applied is not None

    @abstractmethod
    def edit_trigger(self, firing: HitFiring):
        """Open the Use / Cast dialog for firing's row, for the GM to fill
        in and apply or cancel."""
