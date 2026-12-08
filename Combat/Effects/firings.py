"""What the combat window asks the GM and shows in the turn column when
something fires: a lasting effect's trigger coming with a turn (Firing), a
triggered row coming with an outcome (HitFiring, with its question and its
prompt), the row itself as the picker built it (TriggerRow), whether it's
applied without asking (TriggerMode), the GM's answer (TriggerChoice), an
Opportunity Attack, and an attack roll whose damage comes in the next step
(PendingAttack). Qt-free.
"""

from dataclasses import dataclass, field
from enum import StrEnum

from Combat.Definitions import ActionCost
from Core.Dice import Dice
from Model.Content.CombatEffect import HalfDamage
from Model.Content.CombatModifiers import AttackKind, Trigger
from Model.Content.CombatTriggers import CombatTrigger, TriggerAim, TriggerEvent

from .outcomes import (
    AttackOutcome,
    AttackRollOutcome,
    BloodiedOutcome,
    ComingDamage,
    DamageOutcome,
    DropOutcome,
    FailedSaveOutcome,
    UsesOutcome,
)
from .stats_in_use import size_in_use


@dataclass(frozen=True)
class Firing:
    """One trigger coming with one creature's turn: the badge's `bearer`
    has `badge` (its record's `source` and `caster`, if known), and
    `trigger` happens to `target`, whose turn it is."""

    bearer: dict
    badge: str
    source: str | None
    caster: str | None
    trigger: Trigger
    target: dict

    @property
    def is_prompt(self) -> bool:
        """Whether the GM decides it: it has a `when` (where creatures are)."""
        return bool(self.trigger.when)

    @property
    def prompt(self) -> str:
        """The question the turn column asks about it: "Tiger: if it ends its
        turn in the Emanation, Edmund's Spirit Guardians: damage"."""
        whose = f"{self.caster}'s " if self.caster else ""
        when = f"if {self.trigger.when}, " if self.trigger.when else ""
        return f"{self.target['name']}: {when}{whose}{self.trigger.effect}"

    @property
    def pick(self) -> str:
        """The row its prompt's button picks in the Custom Effect dialog."""
        return self.trigger.effect


@dataclass(frozen=True)
class PendingAttack:
    """An attack roll made in one step whose damage is applied in the next
    (a monster's action button, the main window's Attack roll field): who
    rolled it, whether it was a Critical Hit, the row it was made with, and
    the targets it hit (None: whoever is targeted as the damage is applied).
    `step` is the undo step that rolled it, to tell it's still the last."""

    attacker: dict
    critical: bool = False
    row: str = ""
    kind: AttackKind | None = None
    targets: tuple[dict, ...] | None = None
    step: object = field(default=None, compare=False)
    total: int | None = None  # the roll's total, for a target's Shield
    # What its hit gives each target it lands on (a monster action button's
    # Prone): the Custom Effect dialog's CustomEffect for its row, no damage.
    rider: object = field(default=None, compare=False)


@dataclass(frozen=True)
class TriggerRow:
    """A row a combatant has with a trigger, as the picker builds it for
    them now (effect_options.triggered_rows): its name, what it gives (the
    conditions by name, and a line saying what it does: "Prone"), its uses
    (left, at most) if it spends counted ones, whether using it costs
    anything (a use, a cast, a Reaction), and the picker's row itself, which
    the window applies. For a row that answers a hit (HIT_BY): the action it
    takes ("Reaction": not offered once that's used this round), what its
    badges add to its owner's AC (Shield's 5), and the dice it takes off the
    hit's damage (Deflect Attacks')."""

    name: str
    trigger: CombatTrigger
    conditions: tuple[str, ...] = ()
    what: str = ""
    uses: tuple[int, int] | None = None
    costs: bool = False
    option: object = field(default=None, compare=False)
    action: str | None = None
    armor_bonus: int = 0
    damage_reduction: Dice | HalfDamage | None = None
    on_self: bool = False  # what it gives goes on its owner (Shield)
    drops_to: int = 0  # the Hit Points it drops its owner to instead of 0
    # For a row that only restores (as a fight starts): whether it heals,
    # whether it gives feature uses back, and how many it would now.
    heals: bool = False
    regains: bool = False
    regainable: int = 0
    # A spell's or a weapon's row: what comes `after` a casting (its later
    # step) or a weapon's attack (its mastery) follows only the row picked in
    # the dialog, never a hit typed in (R137, R143).
    picked_only: bool = False
    reroll_save: int | None = None  # the bonus it rerolls a failed save with
    # What a once-per-turn use counts as, when it isn't `name`: one of a
    # feature's rows per weapon ("Horde Breaker (Longbow)") is its feature's.
    counted_as: str = ""

    @property
    def once_name(self) -> str:
        return self.counted_as or self.name

    @property
    def takes_reaction(self) -> bool:
        return self.trigger.reaction or self.action == ActionCost.REACTION


class TriggerMode(StrEnum):
    """AUTO: applied without asking (the rules say it happens, every gate
    is checked, nothing is spent). ASK: the GM decides."""

    AUTO = "auto"
    ASK = "ask"


@dataclass(frozen=True)
class HitFiring:
    """One triggered row of `owner` coming with an attack on `target`, how
    it's used (`mode`) and, when it asks because a gate couldn't be checked,
    why ("Ogre's size isn't known")."""

    owner: dict
    target: dict
    row: TriggerRow
    mode: TriggerMode
    why: str = ""
    # What it answers (an AttackOutcome or a DamageOutcome), for its question.
    outcome: object = field(default=None, compare=False)
    # For a row aimed at another creature (TriggerAim), who it can go on: the
    # window fills them in before it asks.
    others: tuple[dict, ...] = field(default=(), compare=False)

    @property
    def caster(self) -> str:
        """Who uses it (a turn-column prompt's source)."""
        return self.owner["name"]

    @property
    def pick(self) -> str:
        """The row the Custom Effect dialog starts with picked (Edit)."""
        return self.row.name

    @property
    def question(self) -> str:
        """Its line in the pop-up: "Kivi hits Ogre (Large): use Hill's
        Tumble? Prone. 2 of 2 uses left."; for what the owner answers, the
        other way round: "Ogre hits Clover: use Shield? Shield. AC 15 + 5 =
        20: the 17 misses." """
        event = self.row.trigger.event
        owner, target = self.owner["name"], self.target["name"]
        outcome = self.outcome
        if event is TriggerEvent.DROPS_TO_ZERO:
            drop = outcome if isinstance(outcome, DropOutcome) else None
            by = drop.source if drop is not None else None
            amount = f"{drop.damage} damage" if drop is not None else "damage"
            if by is not None and by is not self.owner:
                head = f"{by['name']}'s {amount} would drop {owner} to 0 Hit Points"
            else:
                head = f"{amount.capitalize()} would drop {owner} to 0 Hit Points"
        elif event is TriggerEvent.REDUCES_TO_ZERO:
            head = f"{owner} reduces {target} to 0 Hit Points"
        elif event is TriggerEvent.WOULD_TAKE_DAMAGE:
            coming = outcome if isinstance(outcome, ComingDamage) else None
            by = coming.source if coming is not None else None
            kinds = " and ".join(t for t in coming.types if t) if coming else ""
            amount = f"{coming.damage} {kinds} damage" if coming else "damage"
            amount = " ".join(amount.split())
            if by is not None and by is not self.owner:
                head = f"{by['name']} is about to deal {owner} {amount}"
            else:
                head = f"{owner} is about to take {amount}"
        elif event is TriggerEvent.USES:
            used = outcome.row if isinstance(outcome, UsesOutcome) else "it"
            head = f"{owner} uses {used} on {target}"
        elif event is TriggerEvent.FAILS_SAVE and isinstance(
            outcome, FailedSaveOutcome
        ):
            against = f" against {outcome.against}" if outcome.against else ""
            head = (
                f"{owner} fails a DC {outcome.dc} {outcome.ability} save{against}"
                f" with {outcome.total}"
            )
        elif event is TriggerEvent.FAILS_SAVE:
            head = f"{owner} fails a save"
        elif event is TriggerEvent.ROLLS_INITIATIVE:
            head = f"{owner} rolls Initiative"
        elif event is TriggerEvent.BLOODIED:
            by = outcome.source if isinstance(outcome, BloodiedOutcome) else None
            whose = f"{by['name']}'s damage" if by is not None else "Damage"
            head = f"{whose} leaves {owner} Bloodied"
        elif event is TriggerEvent.HIT_BY:
            head = f"{target} hits {owner}"
        elif event is TriggerEvent.ATTACKS:
            attacked = (
                outcome.target["name"]
                if isinstance(outcome, AttackRollOutcome)
                else "a creature"
            )
            head = f"{target} makes an attack roll against {attacked}"
        elif event is TriggerEvent.TAKES_DAMAGE:
            taken = outcome.taken if isinstance(outcome, DamageOutcome) else None
            amount = f" {taken}" if taken is not None else ""
            head = f"{target} deals {owner}{amount} damage"
        else:
            # The size it has now: Enlarge makes a Medium creature Large.
            size = size_in_use(self.target)
            shown = f" ({size.value})" if size else ""
            hits = outcome.hits if isinstance(outcome, AttackOutcome) else event.hits
            verb = "hits" if hits else "misses"
            head = f"{owner} {verb} {target}{shown}"
        parts = [f"{head}: use {self.row.name}?"]
        if self.row.what:
            parts.append(f"{self.row.what}.")
        if (
            self.row.armor_bonus
            and isinstance(outcome, AttackOutcome)
            and outcome.armor is not None
            and outcome.total is not None
            and not outcome.critical
        ):
            armor = outcome.armor + self.row.armor_bonus
            verdict = "misses" if outcome.total < armor else "still hits"
            parts.append(
                f"AC {outcome.armor} + {self.row.armor_bonus} = {armor}:"
                f" the {outcome.total} {verdict}."
            )
        if self.row.damage_reduction is not None:
            parts.append(f"Takes {self.row.damage_reduction} off the damage.")
        if self.row.uses is not None:
            left, most = self.row.uses
            parts.append(f"{left} of {most} uses left.")
        aim = self.row.trigger.aim
        if aim is TriggerAim.ANOTHER:
            parts.append(f"It goes on another creature near {target}: pick it.")
        elif aim is TriggerAim.ALSO_OTHERS:
            parts.append(f"On {target}, and any creature near it you add.")
        if self.why:
            parts.append(f"Check: {self.why}.")
        return " ".join(parts)

    @property
    def prompt(self) -> str:
        """Its button in the turn column: "Ogre: Kivi's Hill's Tumble (on a
        hit)"; "Clover: Clover's Shield (hit by Ogre)"."""
        event = self.row.trigger.event
        why = f"; {self.why}" if self.why else ""
        if event is TriggerEvent.DROPS_TO_ZERO:
            drop = self.outcome if isinstance(self.outcome, DropOutcome) else None
            by = drop.source if drop is not None else None
            by_whom = (
                f" by {by['name']}" if by is not None and by is not self.owner else ""
            )
            return f"{self.caster}: {self.row.name} (dropped to 0{by_whom}{why})"
        if event is TriggerEvent.REDUCES_TO_ZERO:
            return (
                f"{self.target['name']}: {self.caster}'s {self.row.name}"
                f" (on a knockout{why})"
            )
        if event is TriggerEvent.ROLLS_INITIATIVE:
            return f"{self.caster}: {self.row.name} (on rolling Initiative{why})"
        if event is TriggerEvent.WOULD_TAKE_DAMAGE:
            return f"{self.caster}: {self.row.name} (before damage{why})"
        if event is TriggerEvent.FAILS_SAVE:
            return f"{self.caster}: {self.row.name} (a failed save{why})"
        if event is TriggerEvent.USES:
            return (
                f"{self.target['name']}: {self.caster}'s {self.row.name}"
                f" (after {self.row.trigger.after}{why})"
            )
        if event is TriggerEvent.BLOODIED:
            by = (
                self.outcome.source
                if isinstance(self.outcome, BloodiedOutcome)
                else None
            )
            by_whom = f" by {by['name']}" if by is not None else ""
            return f"{self.caster}: {self.row.name} (Bloodied{by_whom}{why})"
        if event in (TriggerEvent.HIT_BY, TriggerEvent.TAKES_DAMAGE):
            how = "hit by" if event is TriggerEvent.HIT_BY else "damaged by"
            return (
                f"{self.caster}: {self.row.name}" f" ({how} {self.target['name']}{why})"
            )
        if event is TriggerEvent.ATTACKS:
            return (
                f"{self.target['name']}: {self.caster}'s {self.row.name}"
                f" (before its attack roll{why})"
            )
        attack = self.outcome if isinstance(self.outcome, AttackOutcome) else None
        on = "a hit" if (attack.hits if attack else event.hits) else "a miss"
        return f"{self.target['name']}: {self.caster}'s {self.row.name} (on {on}{why})"


@dataclass(frozen=True)
class TriggerChoice:
    """What the GM answered the pop-up: the firings to apply now, and those
    to open the Custom Effect dialog for. The rest were declined. `rolled`:
    what was rolled at the table for a firing's own roll (Deflect Attacks'
    1d10 + 8), by firing; the rest are rolled here (plan principle 13)."""

    apply: tuple[HitFiring, ...] = ()
    edit: tuple[HitFiring, ...] = ()
    rolled: tuple[tuple[HitFiring, int], ...] = ()
    # For a firing aimed at other creatures (TriggerAim), those picked.
    aimed: tuple[tuple[HitFiring, tuple[dict, ...]], ...] = ()

    def rolled_for(self, firing: HitFiring) -> int | None:
        """What was rolled at the table for firing, if it was."""
        return next((n for f, n in self.rolled if f is firing), None)

    def aimed_at(self, firing: HitFiring) -> tuple[dict, ...]:
        """The other creatures picked for firing (none if none were)."""
        return next((chars for f, chars in self.aimed if f is firing), ())


@dataclass(frozen=True)
class OpportunityAttack:
    """An Opportunity Attack `attacker` can make on `target`, whose walk took
    it out of attacker's reach (Rules Glossary, Opportunity Attacks): a
    turn-column prompt whose Use / Cast dialog spends attacker's Reaction
    (`action`) on one melee attack, `pick` picked ("" for the GM to pick).
    `name` is what the attack is: "Reactive Strike" for Polearm Master's,
    made as a walk enters its reach (arena step 23)."""

    attacker: dict
    target: dict
    pick: str = ""
    action: str = ActionCost.REACTION
    name: str = "Opportunity Attack"

    @property
    def caster(self) -> str:
        """Who makes it (the prompt's source)."""
        return self.attacker["name"]

    @property
    def prompt(self) -> str:
        """Its button in the turn column: "Tiger: Opportunity Attack on Kivi
        (Reaction)"."""
        return (
            f"{self.caster}: {self.name} on {self.target['name']}" f" ({self.action})"
        )
