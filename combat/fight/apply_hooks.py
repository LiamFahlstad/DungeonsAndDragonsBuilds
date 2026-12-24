"""What applying an effect (combat/fight/apply.py), dealing a hit
(damage.py's deal_hit) or answering a trigger (trigger_answers.py) hands
back to its caller in the middle: using a triggered row as the Use / Cast
dialog would, opening that dialog for one, what an attack's outcome
triggers once it's over, and a spell's summon. Those still go through the
combat window's own Apply, dialog and menus, so the window answers them
(combat/ui/window_apply_hooks.py); a caller with no window gives answers of
its own."""

from dataclasses import dataclass
from typing import Protocol

from combat.lasting_effects.firings import HitFiring
from combat.lasting_effects.outcomes import Outcome, TriggerOutcome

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

    def after_attack(self, outcome: Outcome):
        """What an attack's outcome triggers, or what comes after a row of
        its source's (UsesOutcome: Ice Knife's explosion)."""
        ...

    def apply_row(
        self,
        owner: dict,
        target: dict,
        option: EffectOption,
        answers: TriggerOutcome | None,
        ticked: tuple[int, ...],
    ) -> bool:
        """Use owner's picker row `option` on target, as picking it in the
        Use / Cast dialog and applying it as it's filled in would, as the
        answer to `answers` (a Critical Hit's dice twice), with the
        conditional parts `ticked` for target. Returns whether it was
        applied: not if owner is out of what it spends."""
        ...

    def edit_trigger(self, firing: HitFiring):
        """Open the Use / Cast dialog for firing's row, for the GM to fill
        in and apply or cancel."""
        ...
