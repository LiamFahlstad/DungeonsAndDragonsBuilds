"""What applying an effect (combat/fight/apply.py), dealing a hit
(damage.py's deal_hit) or answering a trigger (trigger_answers.py,
outcome_triggers.py) hands back to its caller in the middle: using a
triggered row, opening the Use / Cast dialog for one, and a spell's summon.

Using a row is apply.py's apply_row, which applies an effect and so can
trigger rows again: the modules that use a row are below apply.py, so they
reach it through the caller's hooks, which call apply_row (the combat
window's draw it too: combat/ui/window_apply_hooks.py). The dialog and the
summon are still the window's own."""

from dataclasses import dataclass
from typing import Protocol

from combat.lasting_effects.firings import HitFiring
from combat.lasting_effects.outcomes import TriggerOutcome

from .saves import EffectOption


@dataclass(frozen=True)
class HitAnswer:
    """How a hit stands once the creature hit has answered it (Shield,
    Deflect Attacks): whether it still hits, and the damage taken off it."""

    hits: bool
    reduction: int = 0


class ApplyHooks(Protocol):
    def summon_from_spell(self, caster: dict, spell_name: str, slot_level: int):
        """caster has paid for a cast of `spell_name` with a slot of
        `slot_level`: what the spell summons comes into the fight."""
        ...

    def apply_row(
        self,
        owner: dict,
        target: dict,
        option: EffectOption,
        answers: TriggerOutcome | None,
        ticked: tuple[int, ...],
    ) -> bool:
        """Use owner's picker row `option` on target with apply.py's
        apply_row, as the answer to `answers` (a Critical Hit's dice
        twice), with the conditional parts `ticked` for target. Returns
        whether it was applied: not if owner is out of what it spends."""
        ...

    def edit_trigger(self, firing: HitFiring):
        """Open the Use / Cast dialog for firing's row, for the GM to fill
        in and apply or cancel."""
        ...
