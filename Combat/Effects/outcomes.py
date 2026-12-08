"""What happened in a fight that a creature's triggered rows can answer:
an attack roll's outcome against one target, damage dealt, a creature
reduced to 0 Hit Points or left Bloodied, a row used, a failed save, rolling
Initiative, damage about to be dealt or about to drop a creature to 0. Each
is one record; triggers.py decides which rows fire for it. Qt-free.
"""

from dataclasses import dataclass

from Model.Content.CombatModifiers import AttackKind

from .hit_badges import HitBadges

# ---------------------------------------------------------------------------
# What a hit or a miss triggers (Phase 6)


@dataclass(frozen=True)
class AttackOutcome:
    """One attack roll's outcome against one target, as a hit path saw it:
    `hit` (None: it couldn't be checked, so the GM applied it as a hit),
    a Critical Hit, the attack's `kind` (None: not known, as for a typed
    roll or a monster's attack), the `row` and the `weapon` it was made
    with ("" if not known; True Strike's row is made with a Longsword), and
    the damage the target took after Resistance and Immunity (None)."""

    attacker: dict
    target: dict
    hit: bool | None
    critical: bool = False
    kind: AttackKind | None = None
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


@dataclass(frozen=True)
class AttackRollOutcome:
    """`attacker` is about to make an attack roll against `target`, and
    `owner` (anyone else in the fight) can answer it before it's rolled
    (ATTACKS: Warding Flare, against the attacker). One per creature that
    could, made by attack_roll_firings."""

    attacker: dict
    target: dict
    owner: dict


@dataclass(frozen=True)
class DamageOutcome:
    """Damage `source` dealt `target`, as the window dealt it: `taken`
    after Resistance and Immunity (TAKES_DAMAGE: Hellish Rebuke)."""

    source: dict
    target: dict
    taken: int


@dataclass(frozen=True)
class KnockoutOutcome:
    """`source` reduced `target` to 0 Hit Points (REDUCES_TO_ZERO: Dark
    One's Blessing), as the window dealt the damage."""

    source: dict
    target: dict


@dataclass(frozen=True)
class BloodiedOutcome:
    """Damage, from `source` if known, left `target` Bloodied, though it
    wasn't, and not at 0 Hit Points (BLOODIED: Harvest Undead)."""

    target: dict
    source: dict | None = None


@dataclass(frozen=True)
class UsesOutcome:
    """`owner` used its row `row` on `target`, picked and applied in the
    Custom Effect dialog (USES: Ice Knife's explosion after its shard)."""

    owner: dict
    target: dict
    row: str


@dataclass(frozen=True)
class FailedSaveOutcome:
    """`char` failed a DC `dc` save of `ability` ("WIS") the window rolled,
    with `total`, against `against` ("Hold Person", "" if not known)
    (FAILS_SAVE: Indomitable)."""

    char: dict
    ability: str
    dc: int
    total: int
    against: str = ""


@dataclass(frozen=True)
class InitiativeOutcome:
    """`char` rolls Initiative, as the fight starts (ROLLS_INITIATIVE:
    Uncanny Metabolism, Superior Inspiration)."""

    char: dict


@dataclass(frozen=True)
class DropOutcome:
    """`damage` (after Resistance and Temporary Hit Points) would drop
    `target` to 0 Hit Points, with `left_over` of it past 0; from `source`,
    if known (DROPS_TO_ZERO: Relentless Endurance, asked before it drops)."""

    target: dict
    source: dict | None
    damage: int
    left_over: int = 0


@dataclass(frozen=True)
class ComingDamage:
    """`damage` of `types` ("" for a part of no type) is about to be dealt
    `target`, before Resistance and leaving out what it's immune to; from
    `source`, if known (WOULD_TAKE_DAMAGE: Absorb Elements, Stone's
    Endurance)."""

    target: dict
    source: dict | None
    damage: int
    types: tuple[str, ...] = ()


def still_hits(outcome: AttackOutcome, armor: int | None) -> bool:
    """Whether the attack of `outcome` hits AC `armor` (its target's AC now,
    after it answered the hit): a Critical Hit always does, and a roll or
    an AC that isn't known still hits, as the GM applied it."""
    if outcome.critical or outcome.total is None or armor is None:
        return True
    return outcome.total >= armor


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
