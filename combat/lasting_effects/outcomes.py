"""What happened in a fight that a creature's triggered rows can answer:
an attack roll's outcome against one target, damage dealt, a creature
reduced to 0 Hit Points or left Bloodied, a row used, a failed save, rolling
Initiative, damage about to be dealt or about to drop a creature to 0.

Each is a record extending TriggerOutcome, which says in one place whose
rows come with it, which events it answers and with whom, and how the GM's
question and the turn column's button say it. triggers.py decides which of
the rows fire. Qt-free.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import ClassVar

from rules.abilities import Ability
from utils.wording import joined
from combat_effects.modifiers import AttackKind
from combat_effects.triggers import CombatTrigger, TriggerEvent

from .hit_badges import HitBadges
from .stats_in_use import size_in_use


@dataclass(frozen=True)
class Sides:
    """Whose row fires (`owner`) and on whom (`target`)."""

    owner: dict
    target: dict


class TriggerOutcome(ABC):
    """Something that happened that triggered rows can answer. A subclass
    says whose rows come with it (`rows_owner`), the owner and target of a
    row it fires (`sides`), and how the firing reads (`question_head`,
    `prompt_note`, `in_target_column`)."""

    # Whether its rows fire on their owner itself (Bloodied, rolling
    # Initiative, a failed save). Otherwise a row whose owner is its own
    # target doesn't fire (Hellish Rebuke answers another's damage).
    on_itself: ClassVar[bool] = False

    @property
    @abstractmethod
    def rows_owner(self) -> dict:
        """The creature whose triggered rows come with it."""

    @abstractmethod
    def sides(self, trigger: CombatTrigger) -> Sides | None:
        """The owner and target of a row with `trigger` that this fires, or
        None when this doesn't fire it (another event, no damage taken, ...)."""

    @abstractmethod
    def question_head(self, event: TriggerEvent, owner: dict, target: dict) -> str:
        """What happened, as the pop-up's question starts: "Kivi hits Ogre
        (Large)"."""

    @abstractmethod
    def prompt_note(self, event: TriggerEvent, owner: dict, target: dict) -> str:
        """What the turn column's button says happened: "on a hit"."""

    def in_target_column(self, event: TriggerEvent) -> bool:
        """Whether the button sits in its target's column ("Ogre: Kivi's
        Hill's Tumble") rather than its owner's ("Clover: Shield")."""
        return False

    def armor_verdict(self, armor_bonus: int) -> str:
        """What `armor_bonus` more AC on the creature hit does to this, for
        the question: "AC 15 + 5 = 20: the 17 misses." "" when it can't be
        told."""
        return ""


@dataclass(frozen=True)
class AttackOutcome(TriggerOutcome):
    """One attack roll's outcome against one target, as a hit path saw it:
    `hit` (None: it couldn't be checked, so the GM applied it as a hit),
    a Critical Hit, the attack's `kind` (None: not known, as for a typed
    roll or a monster's attack), whether it was a melee or a ranged one
    (`delivery`, None: not known), the `row` and the `weapon` it was made
    with ("" if not known; True Strike's row is made with a Longsword), and
    the damage the target took after Resistance and Immunity (None).

    It fires the attacker's HIT, MISS and HIT_OR_MISS rows against the
    target, and the target's HIT_BY rows against the attacker."""

    attacker: dict
    target: dict
    hit: bool | None
    critical: bool = False
    kind: AttackKind | None = None
    delivery: AttackKind | None = None
    row: str = ""
    weapon: str = ""
    damage_dealt: int | None = None
    # The roll's total (None: not known, or a natural 20), and the AC it was
    # checked against, with what changes it (None: not checked), for what
    # the target can answer the hit with (Shield's +5).
    total: int | None = None
    armor: int | None = None
    # Its WhenHit badges as it landed, before its damage (hit_badges.py).
    badges_at_hit: HitBadges | None = None

    @property
    def hits(self) -> bool:
        """Whether it counts as a hit: a miss is the only thing that isn't."""
        return self.hit is not False

    @property
    def rows_owner(self) -> dict:
        return self.attacker

    def sides(self, trigger: CombatTrigger) -> Sides | None:
        event = trigger.event
        if event is TriggerEvent.HIT_BY:
            return Sides(self.target, self.attacker) if self.hits else None
        if event is TriggerEvent.HIT and not self.hits:
            return None
        if event is TriggerEvent.MISS and self.hits:
            return None
        if event in (TriggerEvent.HIT, TriggerEvent.MISS, TriggerEvent.HIT_OR_MISS):
            return Sides(self.attacker, self.target)
        return None

    def question_head(self, event: TriggerEvent, owner: dict, target: dict) -> str:
        if event is TriggerEvent.HIT_BY:
            return f"{target['name']} hits {owner['name']}"
        # The size it has now: Enlarge makes a Medium creature Large.
        size = size_in_use(target)
        shown = f" ({size.value})" if size else ""
        verb = "hits" if self.hits else "misses"
        return f"{owner['name']} {verb} {target['name']}{shown}"

    def prompt_note(self, event: TriggerEvent, owner: dict, target: dict) -> str:
        if event is TriggerEvent.HIT_BY:
            return f"hit by {target['name']}"
        return "on a hit" if self.hits else "on a miss"

    def in_target_column(self, event: TriggerEvent) -> bool:
        return event is not TriggerEvent.HIT_BY

    def armor_verdict(self, armor_bonus: int) -> str:
        if self.armor is None or self.total is None or self.critical:
            return ""
        armor = self.armor + armor_bonus
        verdict = "misses" if self.total < armor else "still hits"
        return f"AC {self.armor} + {armor_bonus} = {armor}: the {self.total} {verdict}."


@dataclass(frozen=True)
class AttackRollOutcome(TriggerOutcome):
    """`attacker` is about to make an attack roll against `target`, and
    `owner` (anyone else in the fight) can answer it before it's rolled
    (ATTACKS: Warding Flare, against the attacker). One per creature that
    could, made by attack_roll_firings."""

    attacker: dict
    target: dict
    owner: dict

    @property
    def rows_owner(self) -> dict:
        return self.owner

    def sides(self, trigger: CombatTrigger) -> Sides | None:
        if trigger.event is not TriggerEvent.ATTACKS:
            return None
        return Sides(self.owner, self.attacker)

    def question_head(self, event: TriggerEvent, owner: dict, target: dict) -> str:
        return f"{target['name']} makes an attack roll against {self.target['name']}"

    def prompt_note(self, event: TriggerEvent, owner: dict, target: dict) -> str:
        return "before its attack roll"

    def in_target_column(self, event: TriggerEvent) -> bool:
        return True


@dataclass(frozen=True)
class DamageOutcome(TriggerOutcome):
    """Damage `source` dealt `target`, as the window dealt it: `taken`
    after Resistance and Immunity (TAKES_DAMAGE: Hellish Rebuke, against
    the one that dealt it)."""

    source: dict
    target: dict
    taken: int

    @property
    def rows_owner(self) -> dict:
        return self.target

    def sides(self, trigger: CombatTrigger) -> Sides | None:
        if trigger.event is not TriggerEvent.TAKES_DAMAGE or self.taken <= 0:
            return None
        return Sides(self.target, self.source)

    def question_head(self, event: TriggerEvent, owner: dict, target: dict) -> str:
        return f"{target['name']} deals {owner['name']} {self.taken} damage"

    def prompt_note(self, event: TriggerEvent, owner: dict, target: dict) -> str:
        return f"damaged by {target['name']}"


@dataclass(frozen=True)
class KnockoutOutcome(TriggerOutcome):
    """`source` reduced `target` to 0 Hit Points (REDUCES_TO_ZERO: Dark
    One's Blessing), as the window dealt the damage."""

    source: dict
    target: dict

    @property
    def rows_owner(self) -> dict:
        return self.source

    def sides(self, trigger: CombatTrigger) -> Sides | None:
        if trigger.event is not TriggerEvent.REDUCES_TO_ZERO:
            return None
        return Sides(self.source, self.target)

    def question_head(self, event: TriggerEvent, owner: dict, target: dict) -> str:
        return f"{owner['name']} reduces {target['name']} to 0 Hit Points"

    def prompt_note(self, event: TriggerEvent, owner: dict, target: dict) -> str:
        return "on a knockout"

    def in_target_column(self, event: TriggerEvent) -> bool:
        return True


@dataclass(frozen=True)
class BloodiedOutcome(TriggerOutcome):
    """Damage, from `source` if known, left `target` Bloodied, though it
    wasn't, and not at 0 Hit Points (BLOODIED: Harvest Undead)."""

    target: dict
    source: dict | None = None

    on_itself: ClassVar[bool] = True

    @property
    def rows_owner(self) -> dict:
        return self.target

    def sides(self, trigger: CombatTrigger) -> Sides | None:
        if trigger.event is not TriggerEvent.BLOODIED:
            return None
        return Sides(self.target, self.target)

    def question_head(self, event: TriggerEvent, owner: dict, target: dict) -> str:
        by = self.source
        whose = f"{by['name']}'s damage" if by is not None else "Damage"
        return f"{whose} leaves {owner['name']} Bloodied"

    def prompt_note(self, event: TriggerEvent, owner: dict, target: dict) -> str:
        by_whom = f" by {self.source['name']}" if self.source is not None else ""
        return f"Bloodied{by_whom}"


@dataclass(frozen=True)
class UsesOutcome(TriggerOutcome):
    """`owner` used its row `row` on `target`, picked and applied in the
    Custom Effect dialog (USES: Ice Knife's explosion after its shard)."""

    owner: dict
    target: dict
    row: str

    @property
    def rows_owner(self) -> dict:
        return self.owner

    def sides(self, trigger: CombatTrigger) -> Sides | None:
        if trigger.event is not TriggerEvent.USES or trigger.after != self.row:
            return None
        return Sides(self.owner, self.target)

    def question_head(self, event: TriggerEvent, owner: dict, target: dict) -> str:
        return f"{owner['name']} uses {self.row} on {target['name']}"

    def prompt_note(self, event: TriggerEvent, owner: dict, target: dict) -> str:
        return f"after {self.row}"

    def in_target_column(self, event: TriggerEvent) -> bool:
        return True


@dataclass(frozen=True)
class FailedSaveOutcome(TriggerOutcome):
    """`char` failed a DC `dc` save of `ability` the window rolled,
    with `total`, against `against` ("Hold Person", "" if not known)
    (FAILS_SAVE: Indomitable)."""

    char: dict
    ability: Ability
    dc: int
    total: int
    against: str = ""

    on_itself: ClassVar[bool] = True

    @property
    def rows_owner(self) -> dict:
        return self.char

    def sides(self, trigger: CombatTrigger) -> Sides | None:
        if trigger.event is not TriggerEvent.FAILS_SAVE:
            return None
        return Sides(self.char, self.char)

    def question_head(self, event: TriggerEvent, owner: dict, target: dict) -> str:
        against = f" against {self.against}" if self.against else ""
        return (
            f"{owner['name']} fails a DC {self.dc} {self.ability.short_name} save"
            f"{against}"
            f" with {self.total}"
        )

    def prompt_note(self, event: TriggerEvent, owner: dict, target: dict) -> str:
        return "a failed save"


@dataclass(frozen=True)
class InitiativeOutcome(TriggerOutcome):
    """`char` rolls Initiative, as the fight starts (ROLLS_INITIATIVE:
    Uncanny Metabolism, Superior Inspiration)."""

    char: dict

    on_itself: ClassVar[bool] = True

    @property
    def rows_owner(self) -> dict:
        return self.char

    def sides(self, trigger: CombatTrigger) -> Sides | None:
        if trigger.event is not TriggerEvent.ROLLS_INITIATIVE:
            return None
        return Sides(self.char, self.char)

    def question_head(self, event: TriggerEvent, owner: dict, target: dict) -> str:
        return f"{owner['name']} rolls Initiative"

    def prompt_note(self, event: TriggerEvent, owner: dict, target: dict) -> str:
        return "on rolling Initiative"


@dataclass(frozen=True)
class DropOutcome(TriggerOutcome):
    """`damage` (after Resistance and Temporary Hit Points) would drop
    `target` to 0 Hit Points, with `left_over` of it past 0; from `source`,
    if known (DROPS_TO_ZERO: Relentless Endurance, asked before it drops)."""

    target: dict
    source: dict | None
    damage: int
    left_over: int = 0

    on_itself: ClassVar[bool] = True

    @property
    def rows_owner(self) -> dict:
        return self.target

    def sides(self, trigger: CombatTrigger) -> Sides | None:
        if trigger.event is not TriggerEvent.DROPS_TO_ZERO:
            return None
        return Sides(self.target, self.target)

    def question_head(self, event: TriggerEvent, owner: dict, target: dict) -> str:
        amount = f"{self.damage} damage"
        by = self.source
        if by is not None and by is not owner:
            return f"{by['name']}'s {amount} would drop {owner['name']} to 0 Hit Points"
        return f"{amount.capitalize()} would drop {owner['name']} to 0 Hit Points"

    def prompt_note(self, event: TriggerEvent, owner: dict, target: dict) -> str:
        by = self.source
        by_whom = f" by {by['name']}" if by is not None and by is not owner else ""
        return f"dropped to 0{by_whom}"


@dataclass(frozen=True)
class ComingDamage(TriggerOutcome):
    """`damage` of `types` ("" for a part of no type) is about to be dealt
    `target`, before Resistance and leaving out what it's immune to; from
    `source`, if known (WOULD_TAKE_DAMAGE: Absorb Elements, Stone's
    Endurance)."""

    target: dict
    source: dict | None
    damage: int
    types: tuple[str, ...] = ()

    on_itself: ClassVar[bool] = True

    @property
    def rows_owner(self) -> dict:
        return self.target

    def sides(self, trigger: CombatTrigger) -> Sides | None:
        if trigger.event is not TriggerEvent.WOULD_TAKE_DAMAGE:
            return None
        return Sides(self.target, self.target)

    def question_head(self, event: TriggerEvent, owner: dict, target: dict) -> str:
        kinds = " and ".join(t for t in self.types if t)
        amount = joined(str(self.damage), kinds, "damage")
        by = self.source
        if by is not None and by is not owner:
            return f"{by['name']} is about to deal {owner['name']} {amount}"
        return f"{owner['name']} is about to take {amount}"

    def prompt_note(self, event: TriggerEvent, owner: dict, target: dict) -> str:
        return "before damage"


def still_hits(outcome: AttackOutcome, armor: int | None) -> bool:
    """Whether the attack of `outcome` hits AC `armor` (its target's AC now,
    after it answered the hit): a Critical Hit always does, and a roll or
    an AC that isn't known still hits, as the GM applied it."""
    if outcome.critical or outcome.total is None or armor is None:
        return True
    return outcome.total >= armor


# The outcomes outcome_firings takes. DropOutcome and ComingDamage are
# damage_firings.py's, asked before the damage is dealt.
Outcome = (
    AttackOutcome
    | DamageOutcome
    | KnockoutOutcome
    | BloodiedOutcome
    | InitiativeOutcome
    | UsesOutcome
    | FailedSaveOutcome
    | AttackRollOutcome
)
