"""What the modifiers on the two creatures make of a hit: whether it's a
Critical Hit whatever the d20 showed (Paralyzed's, from within 5 feet), and
the extra damage that comes with it: the attacker's ExtraDamageOnHit, and
the target's ExtraDamageFrom when the attacker is the caster of the effect
it's on. The extra damage is rolled with the hit's and doubled on a Critical
Hit. Qt-free.
"""

from collections.abc import Mapping
from dataclasses import dataclass

from Core.Definitions import DamageType
from Core.Dice import Dice
from Core.Wording import if_clause
from Model.Content.CombatModifiers import (
    AttackKind,
    CriticalHitsAgainst,
    ExtraDamageFrom,
    ExtraDamageOnHit,
    attacker_distance_text,
)

from .modifiers import (
    asks_distance,
    at_distance_label,
    counted_badge_modifiers,
    modifiers_on,
    settled_by_distance,
    whose_label,
)


@dataclass(frozen=True)
class CriticalHitReading:
    """One CriticalHitsAgainst on a target, by what gives it (`label`), and
    whether it makes a hit a Critical Hit: True or False, or None when the GM
    is to judge (a `when`, or a distance the map doesn't know)."""

    label: str
    modifier: CriticalHitsAgainst
    holds: bool | None


def _critical_hits_against(
    target: dict, distance_ft: int | None
) -> list[CriticalHitReading]:
    """Each CriticalHitsAgainst on target, read for a hit by an attacker
    `distance_ft` away: it holds without a `when` or a distance, its
    distance is settled by the map's (Paralyzed's "within 5 feet"), and a
    `when` is the GM's."""
    readings: list[CriticalHitReading] = []
    for source, modifier in modifiers_on(target):
        if not isinstance(modifier, CriticalHitsAgainst):
            continue
        if asks_distance(modifier):
            holds = settled_by_distance(modifier, distance_ft)
        else:
            holds = None if modifier.when else True
        readings.append(
            CriticalHitReading(whose_label(target, source), modifier, holds)
        )
    return readings


def hit_notes(target: dict, distance_ft: int | None = None) -> list[str]:
    """What the GM should know about a hit on target: a Critical Hit the
    simulator can't tell (Paralyzed: "if the attacker is within 5 feet"),
    or, with the attacker `distance_ft` away on the map, whether it is one
    and why ("Tiger is Paralyzed, attacker 5 ft. away: a Critical Hit")."""
    notes = []
    for reading in _critical_hits_against(target, distance_ft):
        label = reading.label
        if reading.holds is None:
            asked = attacker_distance_text(reading.modifier)
            notes.append(f"{label}: a Critical Hit if {asked} (not counted)")
        elif not asks_distance(reading.modifier):
            notes.append(f"{label}: a Critical Hit")
        elif reading.holds:
            notes.append(f"{at_distance_label(label, distance_ft)}: a Critical Hit")
        else:
            notes.append(f"{at_distance_label(label, distance_ft)}: not a Critical Hit")
    return notes


def makes_critical_hit(target: dict, distance_ft: int | None = None) -> bool:
    """Whether a hit on target is a Critical Hit by what it has, whatever
    the d20 showed: Paralyzed's and Unconscious's, from an attacker within
    5 feet (`distance_ft`, the attacker's distance on the map; None when
    that isn't known, which leaves it to the GM, hit_notes)."""
    return any(reading.holds for reading in _critical_hits_against(target, distance_ft))


HitExtra = ExtraDamageFrom | ExtraDamageOnHit


def hit_extras(
    attacker: dict | None, target: dict | None
) -> list[tuple[str, HitExtra]]:
    """The extra damage that can come with a hit by attacker on target, by
    what gives it ("Gabriel's Hunter's Mark"): the attacker's own
    ExtraDamageOnHit, and the target's ExtraDamageFrom of an effect the
    attacker gave it (the record's `caster`, a combatant's name, as every
    path that gives a badge fills it in). None without an attacker; only
    the attacker's own without a target (unknown, or several)."""
    if attacker is None:
        return []
    name = attacker["name"]
    pairs: list[tuple[str, HitExtra]] = [
        (f"{name}'s {effect['name']}", m)
        for effect, m in counted_badge_modifiers(attacker)
        if isinstance(m, ExtraDamageOnHit)
    ]
    if target is not None:
        pairs += [
            (f"{name}'s {effect['name']}", m)
            for effect, m in counted_badge_modifiers(target)
            if isinstance(m, ExtraDamageFrom) and effect["caster"] == name
        ]
    return pairs


def extra_text(modifier: HitExtra) -> str:
    """What a hit's extra damage is, to show: "+1d6 Force on a hit",
    "+1d4 Radiant on a weapon hit"."""
    hit = "a weapon hit" if modifier.attacks == AttackKind.WEAPON else "a hit"
    when = if_clause(modifier.when)
    return f"+{modifier.amount} {modifier.damage_type.value} on {hit}{when}"


@dataclass(frozen=True)
class ExtraDamage:
    """Damage a hit deals on top of its own, by what gives it: Gabriel's
    Hunter's Mark's 1d6 Force."""

    label: str
    amount: Dice
    damage_type: DamageType


@dataclass(frozen=True)
class HitPlan:
    """What a hit deals on top of its own damage: `extras`, rolled where the
    damage is, and doubled on a Critical Hit; and what could come with it
    but isn't counted, for the GM. `at_table`: the labels whose amount is a
    total rolled at the table (4), to add as it is."""

    extras: tuple[ExtraDamage, ...] = ()
    notes: tuple[str, ...] = ()
    at_table: tuple[str, ...] = ()


def hit_plan(
    attacker: dict | None,
    target: dict | None,
    weapon_attack: bool | None,
    rolled: Mapping[str, int] | None = None,
) -> HitPlan:
    """The extra damage a hit by attacker on target deals (hit_extras).
    `weapon_attack`: whether the attack was made with a weapon, None when
    that isn't known (a monster's attack, a spell, an effect typed in).
    What only comes with a weapon attack adds nothing to one that isn't,
    and is noted, not counted, when that isn't known; one with a `when` is
    noted too (plan principle 8). `rolled`: totals rolled at the table, by
    label (principle 13); one counts whatever the rest would decide, as
    the GM typing it is the GM deciding it applies."""
    rolled = rolled or {}
    extras: list[ExtraDamage] = []
    notes: list[str] = []
    at_table: list[str] = []
    for label, modifier in hit_extras(attacker, target):
        kind = modifier.damage_type
        if label in rolled:
            extras.append(ExtraDamage(label, Dice(bonus=rolled[label]), kind))
            at_table.append(label)
            continue
        weapons_only = modifier.attacks == AttackKind.WEAPON
        if weapons_only and weapon_attack is False:
            continue
        if modifier.when or (weapons_only and weapon_attack is None):
            notes.append(f"{label} (not counted): {extra_text(modifier)}")
        else:
            extras.append(ExtraDamage(label, modifier.amount, kind))
    return HitPlan(tuple(extras), tuple(notes), tuple(at_table))


def reduced_damage(
    parts: list[tuple[int, str]], reduction: int
) -> list[tuple[int, str]]:
    """A hit's damage with `reduction` taken off it (Deflect Attacks' roll),
    before Resistance: off its parts in turn, each part left out once it's
    0, so [] when nothing is left."""
    left = []
    for amount, damage_type in parts:
        taken = min(amount, max(reduction, 0))
        reduction -= taken
        if amount - taken > 0:
            left.append((amount - taken, damage_type))
    return left
