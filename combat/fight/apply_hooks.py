"""What applying an effect (combat/fight/apply.py) hands back to its caller
in the middle: what the creatures in the fight answer an attack, a hit, a
failed save or damage with (their triggered rows), and a spell's summon.
Those still ask with the combat window's pop-ups and menus, so the window
answers them (combat/ui/window_apply_hooks.py); a caller with no window
gives answers of its own."""

from dataclasses import dataclass
from typing import Protocol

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
        """One hit on target of each (amount, damage type) in parts, with
        what target answers it with and what it triggers: its Resistances
        and the like counted if `check_resistance`, halved if `halved` (a
        save made for half). `critical`: the hit is a Critical Hit, which
        fails two Death Saving Throws of a target at 0 Hit Points. Returns
        the damage target took."""
        ...
