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

from combat.turns import ActionCost
from rules.dice import Dice
from combat_effects.combat_effect import HalfDamage
from combat_effects.modifiers import AttackKind, Trigger
from combat_effects.triggers import CombatTrigger, TriggerAim

from .outcomes import TriggerOutcome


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
class Uses:
    """A row's counted uses: how many are left, and how many at most."""

    left: int
    most: int


@dataclass(frozen=True)
class TriggerRow:
    """A row a combatant has with a trigger, as the picker builds it for
    them now (picker/trigger_rows.py's triggered_rows): its name, what it gives (the
    conditions by name, and a line saying what it does: "Prone"), its uses
    (left, at most) if it spends counted ones, for a spell's row the slots
    that can pay for it (left, and when rested), whether using it costs
    anything (a use, a cast, a Reaction), and the picker's row itself, which
    the window applies. For a row that answers a hit (HIT_BY): the action it
    takes ("Reaction": not offered once that's used this round), what its
    badges add to its owner's AC (Shield's 5), and the dice it takes off the
    hit's damage (Deflect Attacks')."""

    name: str
    trigger: CombatTrigger
    conditions: tuple[str, ...] = ()
    what: str = ""
    # The conditions its owner must have for it to fire (Frenzy's Rage).
    needs_conditions: tuple[str, ...] = ()
    uses: Uses | None = None
    # Not offering a row with none left is `uses`'s alone: a spell can still
    # be cast with no slot (a ritual, an item).
    slots: Uses | None = None
    costs: bool = False
    option: object = field(default=None, compare=False)
    action: ActionCost | None = None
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
    # the dialog, never a hit typed in.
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

    @property
    def reaction_unsaid(self) -> bool:
        """Whether it takes a Reaction its row's action doesn't say
        (`CombatTrigger.reaction`), which the window then spends itself, as
        the row's own action is spent by applying it."""
        return self.trigger.reaction and self.action != ActionCost.REACTION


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
    # What happened that it answers, which says how it reads.
    outcome: TriggerOutcome = field(compare=False)
    why: str = ""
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
        head = self.outcome.question_head(event, self.owner, self.target)
        parts = [f"{head}: use {self.row.name}?"]
        if self.row.what:
            parts.append(f"{self.row.what}.")
        if self.row.armor_bonus:
            verdict = self.outcome.armor_verdict(self.row.armor_bonus)
            if verdict:
                parts.append(verdict)
        if self.row.damage_reduction is not None:
            parts.append(f"Takes {self.row.damage_reduction} off the damage.")
        if self.row.uses is not None:
            uses = self.row.uses
            parts.append(f"{uses.left} of {uses.most} uses left.")
        target = self.target["name"]
        aim = self.row.trigger.aim
        if aim is TriggerAim.ANOTHER:
            parts.append(f"It goes on another creature near {target}: pick it.")
        elif aim is TriggerAim.ALSO_OTHERS:
            parts.append(f"On {target}, and any creature near it you add.")
        elif aim is TriggerAim.OTHERS:
            parts.append(f"It goes on the creatures near {target}: pick them.")
        if self.why:
            parts.append(f"Check: {self.why}.")
        return " ".join(parts)

    def aimed_targets(self, picked: tuple[dict, ...]) -> list[dict]:
        """Who it goes on once applied, `picked` being the others the GM
        checked in the pop-up: its target; for a row aimed at another
        creature the one picked; its target and those added (ALSO_OTHERS);
        or those picked alone (OTHERS: a Death Burst)."""
        aim = self.row.trigger.aim
        if aim is TriggerAim.ANOTHER:
            return list(picked[:1])
        if aim is TriggerAim.OTHERS:
            return list(picked)
        if aim is TriggerAim.ALSO_OTHERS:
            return [self.target, *(c for c in picked if c is not self.target)]
        return [self.target]

    @property
    def prompt(self) -> str:
        """Its button in the turn column: "Ogre: Kivi's Hill's Tumble (on a
        hit)"; "Clover: Shield (hit by Ogre)"."""
        event = self.row.trigger.event
        note = self.outcome.prompt_note(event, self.owner, self.target)
        why = f"; {self.why}" if self.why else ""
        if self.outcome.in_target_column(event):
            return (
                f"{self.target['name']}: {self.caster}'s {self.row.name}"
                f" ({note}{why})"
            )
        return f"{self.caster}: {self.row.name} ({note}{why})"


@dataclass(frozen=True)
class TriggerChoice:
    """What the GM answered the pop-up: the firings to apply now, and those
    to open the Custom Effect dialog for. The rest were declined. `rolled`:
    what was rolled at the table for a firing's own roll (Deflect Attacks'
    1d10 + 8), by firing; the rest are rolled here."""

    apply: tuple[HitFiring, ...] = ()
    edit: tuple[HitFiring, ...] = ()
    rolled: tuple[tuple[HitFiring, int], ...] = ()
    # For a firing aimed at other creatures (TriggerAim), those picked.
    aimed: tuple[tuple[HitFiring, tuple[dict, ...]], ...] = ()
    # For a firing with damage only some targets take (EffectOption.
    # conditional: Divine Smite's 1d8 more for a Fiend or an Undead), the
    # indexes of the parts the GM ticked for its target.
    conditional: tuple[tuple[HitFiring, tuple[int, ...]], ...] = ()

    def rolled_for(self, firing: HitFiring) -> int | None:
        """What was rolled at the table for firing, if it was."""
        return next((n for f, n in self.rolled if f is firing), None)

    def aimed_at(self, firing: HitFiring) -> tuple[dict, ...]:
        """The other creatures picked for firing (none if none were)."""
        return next((chars for f, chars in self.aimed if f is firing), ())

    def conditional_for(self, firing: HitFiring) -> tuple[int, ...]:
        """The conditional parts ticked for firing's target (none if none
        were)."""
        return next((parts for f, parts in self.conditional if f is firing), ())


@dataclass(frozen=True)
class OpportunityAttack:
    """An Opportunity Attack `attacker` can make on `target`, whose walk took
    it out of attacker's reach (Rules Glossary, Opportunity Attacks): a
    turn-column prompt whose Use / Cast dialog spends attacker's Reaction
    (`action`) on one melee attack, `pick` picked ("" for the GM to pick).
    `name` is what the attack is: "Reactive Strike" for Polearm Master's,
    made as a walk enters its reach."""

    attacker: dict
    target: dict
    pick: str = ""
    action: ActionCost = ActionCost.REACTION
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
