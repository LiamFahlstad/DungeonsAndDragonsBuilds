"""What applying an effect (combat/fight/apply.py) or dealing a hit
(damage.py's deal_hit) hands back to its caller in the middle: what the
creatures in the fight answer an attack, a hit, a failed save or damage
with (their triggered rows), and a spell's summon.
Those still ask with the combat window's pop-ups and menus, so the window
answers them (combat/ui/window_apply_hooks.py); a caller with no window
gives answers of its own."""

from dataclasses import dataclass
from typing import Protocol

from combat.lasting_effects.firings import HitFiring
from combat.lasting_effects.outcomes import AttackOutcome, FailedSaveOutcome, Outcome

from .saves import CustomEffect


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

    def before_attack_roll(self, attacker: dict | None, target: dict):
        """What the others in the fight answer attacker's attack roll
        against target with before it's rolled (Warding Flare)."""
        ...

    def before_hit(self, outcome: AttackOutcome) -> HitAnswer:
        """What the creature hit answers the hit with before its damage is
        dealt (Shield, Deflect Attacks)."""
        ...

    def after_attack(self, outcome: Outcome):
        """What an attack's outcome triggers, or what comes after a row of
        its source's (UsesOutcome: Ice Knife's explosion)."""
        ...

    def reroll_failed_save(
        self, failed: FailedSaveOutcome, effect: CustomEffect
    ) -> bool:
        """Whether the creature that failed a save rolled here rerolls it
        with a row of its own (Indomitable) and succeeds."""
        ...

    def use_trigger(self, firing: HitFiring, notes: list[str]) -> bool:
        """Apply the row of a firing that's used without asking (its mode
        AUTO) on its target, noting in `notes` why it couldn't be. Returns
        whether it was."""
        ...

    def answer_firings(
        self, asks: list[HitFiring], notes: list[str]
    ) -> list[tuple[HitFiring, int | None]]:
        """Ask about `asks` (Stone's Endurance, Relentless Endurance) and
        apply the ones used, noting in `notes` why one couldn't be. Returns
        the firings applied, each with what was rolled at the table for its
        own roll, if anything."""
        ...
