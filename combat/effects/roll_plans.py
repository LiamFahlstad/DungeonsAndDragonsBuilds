"""How a d20 roll is made once the modifiers on a combatant count
(modifiers.py): an attack roll's plan and a saving throw's. Qt-free.

A D20Bonus's dice are rolled and added where the roll is made. A `once`
modifier counts for one attack roll, which uses its badge up
(used_up_by_attack); an AttacksAgainst `by_caster` (Vex) counts only for
that caster. One with a `when` is never counted, only noted. One that asks
how far the attacker is ("the attacker is within 5 feet of it") counts or
doesn't by the distance the battle map gives (`distance_ft`, None when
either creature is off it), and its note says which; one that asks whether
one of the two sees the other (its `sight`: Invisible's "the attacker can't
see it") the same way, by the map's `Sight` (sight.py). Either is noted, as
a `when` is, when the map doesn't know. A target in a space the
attacker can't see into (Heavily Obscured) is Blinded's Disadvantage for
it. A save's plan settles what the save is against (always_on.SaveAgainst).
A total rolled at the table counts as it is, so only the notes it can't have
known about come with it. A roll's mode is a DiceRollCondition
(roll_modes.py).
"""

from collections.abc import Iterable
from dataclasses import dataclass, replace

from attr import evolve

from rules.abilities import Ability
from rules.conditions import Condition
from rules.dice import DiceRollCondition, Dice
from utils.wording import if_clause
from model.content.combat_modifiers import (
    AttackerDistance,
    AttacksAgainst,
    AutoFail,
    D20Bonus,
    D20Mode,
    D20Test,
    MODE_MODIFIERS,
    Modifier,
    RollMode,
    SightGate,
    attacker_distance_text,
)

from .active_effects import ActiveEffect
from .always_on import SaveAgainst, settled_saves
from .modifiers import (
    asks_distance,
    at_distance_label,
    counted_badge_modifiers,
    has_condition,
    modifiers_on,
    settled_by_distance,
    source_label,
    whose_label,
)
from .roll_modes import NEUTRAL, combine_modes, mode_of
from .sides import on_party_side
from .sight import NO_SIGHT, Seen, Sight


@dataclass(frozen=True)
class RollBonus:
    """What adds to a d20 roll, by what gives it: Bless's 1d4, Half
    Cover's 2."""

    label: str
    amount: Dice


@dataclass(frozen=True)
class RollPlan:
    """How a d20 roll is made once the modifiers count: its mode, why it
    fails without a roll (if it does), what the GM should know, and what is
    added to it (`bonuses`), rolled where the roll is made."""

    mode: DiceRollCondition
    auto_fail: str = ""
    notes: tuple[str, ...] = ()
    bonuses: tuple[RollBonus, ...] = ()


def bonus_reminder(plan: RollPlan) -> tuple[int, str]:
    """What a roll made at the table adds for `plan`'s bonuses, to show
    before it: the numbers' total and the dice, (2, "+1d4 -1d4")."""
    amounts = [bonus.amount for bonus in plan.bonuses]
    flat = sum(amount.bonus for amount in amounts if amount.is_flat)
    dice = " ".join(amount.signed for amount in amounts if not amount.is_flat)
    return flat, dice


def _applies(modifier, test: D20Test, ability: Ability | None) -> bool:
    if test not in modifier.tests:
        return False
    return not modifier.abilities or ability in modifier.abilities


def _uncounted(modifier) -> str:
    """What a modifier with a `when`, or one not counted yet, says, for a
    note: "-2 a level", "Advantage if the attacker is within 5 feet of it"."""
    when = if_clause(modifier.when)
    if isinstance(modifier, D20Bonus):
        each = " a level" if modifier.per_level else ""
        return f"{modifier.amount.signed}{each}{when}"
    if isinstance(modifier, AutoFail):
        return f"automatic failure{when}"
    return f"{modifier.mode}{when}"


def _distance_asked(modifier: AttackerDistance):
    """A modifier whose attacker distance the map can't settle, as a `when`
    for the GM to judge: Prone's "the attacker is within 5 feet of it"."""
    return evolve(
        modifier,
        when=attacker_distance_text(modifier),
        within_ft=None,
        farther_than_ft=None,
    )


def _settled_against(
    sources: Iterable[tuple[str, Modifier]], distance_ft: int | None
) -> list[tuple[str, Modifier]]:
    """The target's AttacksAgainst with the `when`s the distance settles:
    one that holds counts, its label saying how far the attacker is ("Tiger
    is Prone, attacker 5 ft. away"), and one that doesn't is left out. The
    rest stay as they are."""
    settled: list[tuple[str, Modifier]] = []
    for label, modifier in sources:
        if not (isinstance(modifier, AttacksAgainst) and asks_distance(modifier)):
            settled.append((label, modifier))
            continue
        holds = settled_by_distance(modifier, distance_ft)
        if holds is None:
            settled.append((label, _distance_asked(modifier)))
        elif holds:
            counted = evolve(modifier, within_ft=None, farther_than_ft=None)
            settled.append((at_distance_label(label, distance_ft), counted))
    return settled


def _plan(
    mode: DiceRollCondition,
    sources: Iterable[tuple[str, Modifier]],
    test: D20Test,
    ability: Ability | None,
    typed: bool,
) -> RollPlan:
    """The roll of `test` once `sources` count: (label, modifier) pairs, each
    a modifier on the roller (or, for AttacksAgainst, on its target)."""
    given: list[tuple[str, RollMode]] = []
    bonuses: list[RollBonus] = []
    # What isn't counted, by what gives it: "Exhaustion (not counted): -2 a
    # level", "Tiger is Prone (not counted): Advantage if ..., Disadvantage
    # if ...".
    uncounted: dict[str, list[tuple[str, DiceRollCondition | None]]] = {}
    for label, modifier in sources:
        if isinstance(modifier, AttacksAgainst):
            if test != D20Test.ATTACK_ROLL:
                continue
        elif isinstance(modifier, (D20Mode, AutoFail, D20Bonus)):
            if not _applies(modifier, test, ability):
                continue
        else:
            continue
        if isinstance(modifier, MODE_MODIFIERS) and modifier.sight is not None:
            modifier = _sight_asked(modifier)
        if isinstance(modifier, AutoFail) and not modifier.when:
            return RollPlan(mode, f"{label}: automatic failure")
        if typed:
            continue  # rolled at the table, the way the GM saw fit
        if isinstance(modifier, (D20Mode, AttacksAgainst)) and not modifier.when:
            given.append((label, modifier.mode))
        elif (
            isinstance(modifier, D20Bonus)
            and not modifier.when
            and not modifier.per_level
        ):
            bonuses.append(RollBonus(label, modifier.amount))
        else:
            # A `when` the GM judges; Exhaustion's bonus a level, which
            # isn't tracked.
            judged = (
                mode_of(modifier.mode) if isinstance(modifier, MODE_MODIFIERS) else None
            )
            uncounted.setdefault(label, []).append((_uncounted(modifier), judged))
    mode, notes = combine_modes(mode, given)
    for label, what in uncounted.items():
        # One that would cancel the mode counted says so: an Unconscious
        # target's Advantage, from farther than 5 feet, is a straight roll.
        texts = [
            (
                f"{text}, a straight roll then"
                if judged is not None and mode is not NEUTRAL and judged is not mode
                else text
            )
            for text, judged in what
        ]
        notes.append(f"{label} (not counted): {'; '.join(texts)}")
    return RollPlan(mode, "", tuple(notes), tuple(bonuses))


def attack_plan(
    attacker: dict | None,
    target: dict | None,
    mode: DiceRollCondition,
    typed: bool = False,
    distance_ft: int | None = None,
    extra: Iterable[tuple[str, Modifier]] = (),
    sight: Sight = NO_SIGHT,
) -> RollPlan:
    """An attack roll by attacker against target (either None: unknown, or
    several), asked for with `mode`: the attacker's own modifiers, then the
    target's AttacksAgainst. `typed`: rolled at the table, as save_plan.
    `distance_ft`: how far apart the two are on the map, None when that
    isn't known; it settles a `when` that asks only that (Prone's "within 5
    feet"), which otherwise stays a note. `extra`: what else counts, by
    label, as the map's range does (Long range's Disadvantage,
    combat/arena/ranges.py). `sight`: whether each sees the other on the
    map (combat/arena/senses.py), which settles a modifier's `sight`
    (Invisible's "the attacker can't see it", Faerie Fire's "the attacker
    can see it", Dodge's), and a target Heavily Obscured to the attacker
    gives Blinded's Disadvantage (and the other way round, its Advantage)."""
    if attacker is None or target is None:
        sight = NO_SIGHT
    sources: list[tuple[str, Modifier]] = list(extra)
    sources += _unseen_modifiers(attacker, target, sight)
    if attacker is not None:
        sources += [
            (whose_label(attacker, c), m)
            for c, m in modifiers_on(attacker)
            if not isinstance(m, AttacksAgainst)
        ]
    if target is not None:
        against: list[tuple[str, Modifier]] = [
            (whose_label(target, c), _as_seen(m, attacker, target, sight.target))
            for c, m in modifiers_on(target)
            if isinstance(m, AttacksAgainst) and not m.by_caster and not m.by_allies
        ]
        against += [
            (whose_label(target, effect["name"]), m)
            for effect, m in _by_caster_against(target, attacker)
        ]
        against += [
            (whose_label(target, effect["name"]), m)
            for effect, m in _by_allies_against(target, attacker)
        ]
        known = distance_ft if attacker is not None else None
        sources += _settled_against(against, known)
    sources, unseen = _settled_by_sight(sources, sight)
    plan = _plan(mode, sources, D20Test.ATTACK_ROLL, None, typed)
    return replace(plan, notes=(*plan.notes, *unseen)) if unseen else plan


def _as_seen(
    modifier: AttacksAgainst, attacker: dict | None, target: dict, seen: Seen
) -> AttacksAgainst:
    """A `seen_attacker` AttacksAgainst (Dodge's Disadvantage) counts, unless
    the target may not see the attacker: an Invisible attacker, or a Blinded
    target. Then it's a `when` the GM judges (See Invisibility, Blindsight),
    which the map's sight settles when it knows (`seen`: whether the target
    sees the attacker)."""
    if not modifier.seen_attacker or modifier.when or attacker is None:
        return modifier
    if seen.can is False:
        # The map says the target doesn't see the attacker, so this gate is
        # settled (ruled out, with its note) and its phrase, which would read
        # "the target can see it" of the target itself, is never asked.
        return evolve(modifier, sight=SightGate.TARGET_SEES)
    if seen.can:
        return modifier
    if has_condition(attacker, Condition.INVISIBLE) or has_condition(
        target, Condition.BLINDED
    ):
        return evolve(modifier, when=f"{target['name']} can see the attacker")
    return modifier


def _sight_asked(modifier: D20Mode | AttacksAgainst) -> D20Mode | AttacksAgainst:
    """A modifier whose `sight` the map can't settle, as a `when` for the GM
    to judge: Faerie Fire's "the attacker can see it"."""
    assert modifier.sight is not None
    asked = " and ".join(part for part in (modifier.sight, modifier.when) if part)
    return evolve(modifier, sight=None, when=asked)


def _settled_by_sight(
    sources: list[tuple[str, Modifier]], sight: Sight
) -> tuple[list[tuple[str, Modifier]], list[str]]:
    """`sources` with the `sight`s the map settles: one that holds counts,
    its label saying who sees whom ("Ogre is Invisible, the target doesn't
    see it"); one that doesn't is left out, with a note saying why ("Ogre
    is Invisible: no Advantage, the target sees it (Truesight 60 ft.)").
    The rest stay as they are, and _plan asks the GM about a `sight` left."""
    settled: list[tuple[str, Modifier]] = []
    notes: list[str] = []
    for label, modifier in sources:
        if not isinstance(modifier, MODE_MODIFIERS) or modifier.sight is None:
            settled.append((label, modifier))
            continue
        gate = modifier.sight
        seen = sight.attacker if gate.attackers else sight.target
        if seen.can is None:
            settled.append((label, modifier))
            continue
        whose = "attacker" if gate.attackers else "target"
        how = f" ({seen.why})" if seen.why else ""
        sees = "sees" if seen.can else "doesn't see"
        who = f"the {whose} {sees} it{how}"
        if seen.can == gate.sees:
            settled.append((f"{label}, {who}", evolve(modifier, sight=None)))
        else:
            notes.append(f"{label}: no {modifier.mode}, {who}")
    return settled, notes


def _unseen_modifiers(
    attacker: dict | None, target: dict | None, sight: Sight
) -> list[tuple[str, Modifier]]:
    """What a Heavily Obscured space counts in an attack roll (Rules
    Glossary: "You have the Blinded condition while trying to see something
    in a Heavily Obscured space"): Blinded's Disadvantage for an attacker
    that can't see the target for where it is, and its Advantage against a
    target that can't see the attacker for where that is. Not again for one
    Blinded already."""
    if attacker is None or target is None:
        return []
    found: list[tuple[str, Modifier]] = []
    seen = sight.attacker
    if seen.can is False and seen.obscured:
        if not has_condition(attacker, Condition.BLINDED):
            found.append(
                (
                    f"{attacker['name']} can't see {target['name']} ({seen.why})",
                    D20Mode((D20Test.ATTACK_ROLL,), RollMode.DISADVANTAGE),
                )
            )
    seen = sight.target
    if seen.can is False and seen.obscured:
        if not has_condition(target, Condition.BLINDED):
            found.append(
                (
                    f"{target['name']} can't see {attacker['name']} ({seen.why})",
                    D20Mode((D20Test.ATTACK_ROLL,), RollMode.ADVANTAGE),
                )
            )
    return found


def _by_allies_against(
    target: dict, attacker: dict | None
) -> list[tuple[ActiveEffect, AttacksAgainst]]:
    """The target's AttacksAgainst that count only for the allies of the
    creature that gave them (Help), with their effect: for an attacker that
    isn't the giver and isn't on the target's side (the target being the
    giver's enemy), or, with no attacker known, each as a `when` the GM
    judges ("the attacker is one of Edmund's allies")."""
    found = []
    for effect, m in counted_badge_modifiers(target):
        if not isinstance(m, AttacksAgainst) or not m.by_allies:
            continue
        caster = effect["caster"]
        if attacker is None:
            who = f"one of {caster}'s allies" if caster else "an ally of its giver"
            found.append((effect, evolve(m, when=m.when or f"the attacker is {who}")))
        elif attacker.get("name") != caster and on_party_side(
            attacker
        ) != on_party_side(target):
            found.append((effect, m))
    return found


def _by_caster_against(
    target: dict, attacker: dict | None
) -> list[tuple[ActiveEffect, AttacksAgainst]]:
    """The target's AttacksAgainst that count only for the creature that
    gave them (Vex), with their effect: those attacker gave it, or, with no
    attacker known, each as a `when` the GM judges ("the attacker is
    Edmund")."""
    found = []
    for effect, m in counted_badge_modifiers(target):
        if not isinstance(m, AttacksAgainst) or not m.by_caster:
            continue
        caster = effect["caster"]
        if attacker is None:
            who = caster or "the creature that gave it"
            found.append((effect, evolve(m, when=m.when or f"the attacker is {who}")))
        elif caster == attacker.get("name"):
            found.append((effect, m))
    return found


def used_up_by_attack(
    attacker: dict | None, target: dict | None
) -> list[tuple[dict, str]]:
    """The badges an attack roll by attacker against target uses up, as
    (who has it, its name): the attacker's own `once` D20Mode on attack
    rolls (Sap: "its next attack roll", whoever it's against), and the
    target's `once` AttacksAgainst that counted for it (Guiding Bolt; Vex,
    only for the attacker that gave it). Rolled here or at the table, the
    roll was made. One with a `when` or a `sight` is the GM's to take off,
    as it may not have counted."""
    used: list[tuple[dict, str]] = []
    if attacker is not None:
        used += [
            (attacker, effect["name"])
            for effect, m in counted_badge_modifiers(attacker)
            if isinstance(m, D20Mode) and m.once and not m.when and m.sight is None
        ]
    if target is not None:
        used += [
            (target, effect["name"])
            for effect, m in counted_badge_modifiers(target)
            if isinstance(m, AttacksAgainst)
            and m.once
            and not m.when
            and m.sight is None
            and not m.by_caster
            and not m.by_allies
        ]
        if attacker is not None:
            used += [
                (target, effect["name"])
                for effect, m in [
                    *_by_caster_against(target, attacker),
                    *_by_allies_against(target, attacker),
                ]
                if m.once and not m.when
            ]
    unique: list[tuple[dict, str]] = []
    for char, name in used:
        if not any(char is c and name == n for c, n in unique):
            unique.append((char, name))
    return unique


def save_plan(
    char: dict,
    ability: Ability,
    mode: DiceRollCondition,
    typed: bool = False,
    against: SaveAgainst | None = None,
    extra: Iterable[tuple[str, Modifier]] = (),
) -> RollPlan:
    """Char's saving throw of `ability`, asked for with `mode`.
    `typed`: a total rolled at the table, which only an automatic failure
    changes; its mode and bonuses are the GM's. `against`: what the save is
    against, which settles a modifier that counts only against some (Magic
    Resistance's spells, Brave's Frightened, War Caster's Concentration);
    None: not known, so those are only noted. `extra`: more (label,
    modifier) sources, already settled (an effect's save gates)."""
    sources = settled_saves(
        ((source_label(c), m) for c, m in modifiers_on(char)), against
    )
    sources += extra
    return _plan(mode, sources, D20Test.SAVING_THROW, ability, typed)
