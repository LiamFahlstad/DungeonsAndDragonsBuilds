"""Which triggers fire, and how: what lasting effects do as a turn starts or
ends (turn_firings: the AtTurnStart and AtTurnEnd a badge's modifiers hold),
and which triggered rows come with an outcome (outcomes.py): an attacker's
for its hits and misses (Hill's Tumble), a creature's for damage it took,
for reducing another to 0 Hit Points (Dark One's Blessing), for being left
Bloodied, for a failed save or rolling Initiative, and a creature's answer
to a hit (Shield) or to another's attack roll (Warding Flare). Each with
its gates checked and its mode (AUTO: applied without asking; ASK: the GM
decides) and why it asks. What a creature answers damage with before it's
dealt is damage_firings.py's; what its badges answer a hit with,
badge_hit_firings here (hit_badges.py).

A trigger of WhoseTurn.BEARER comes with each turn of whoever has the badge
(Heroism's target). One of WhoseTurn.ENEMY comes with each turn of every
creature not on the side of the badge's caster (Spirit Guardians'), once
however many creatures have the badge: Cast Spell puts it on the targets a
spell is aimed at, the Custom Effect dialog on whoever is targeted, and
neither says where the Emanation is. A trigger counts only while its badge is
on, as a modifier does. Nothing here imports Qt.
"""

from collections.abc import Callable, Collection, Iterable
from dataclasses import replace

from Combat.Definitions import ActionCost
from Core.Definitions import Condition
from Model.Content.CombatModifiers import (
    AttackKind,
    AtTurnEnd,
    AtTurnStart,
    WhenHit,
    WhoseTurn,
)
from Model.Content.CombatTriggers import TriggerAim, TriggerEvent, asked_text, size_fits
from Model.Content.RulesConditions import conditions_with

from .active_effects import ActiveEffect
from .firings import Firing, HitFiring, TriggerMode, TriggerRow
from .hit_badges import when_hit_badges
from .modifiers import counted_badge_modifiers, rules_condition
from .outcomes import (
    AttackOutcome,
    AttackRollOutcome,
    BloodiedOutcome,
    DamageOutcome,
    FailedSaveOutcome,
    InitiativeOutcome,
    KnockoutOutcome,
    Outcome,
    UsesOutcome,
)
from .sides import on_party_side
from .stats_in_use import hit_point_maximum, size_in_use

# How far two creatures are on the battle map, in feet, or None when it
# isn't known (either off it, or the map not in use: the arena plan's
# Decision 29). The window's _attacker_distance_ft.
DistanceOf = Callable[[dict, dict], int | None]


# Whether the first creature sees the second on the battle map, or None when
# it isn't known (arena plan step 28; the window's _sees_of).
SeesOf = Callable[[dict, dict], bool | None]


def turn_firings(
    chars: Iterable[dict],
    turn: Iterable[dict],
    kind: type[AtTurnStart] | type[AtTurnEnd],
    find: Callable[[str], dict | None],
) -> list[Firing]:
    """The triggers of `kind` that come with the turn of the creatures in
    `turn`, from the badges every one of `chars` has. `find` gives a
    combatant by name (the caster of an enemy-turn trigger, to know its
    side); a caster that isn't in the fight has no enemy's turn."""
    chars = list(chars)
    turn = list(turn)
    found: list[Firing] = []
    seen: set[tuple] = set()
    for bearer in chars:
        for effect, modifier in counted_badge_modifiers(bearer):
            if not isinstance(modifier, kind):
                continue
            caster = effect.get("caster")
            if modifier.whose is WhoseTurn.BEARER:
                targets = [c for c in turn if c is bearer]
            else:
                whose = find(caster) if caster else None
                if whose is None:
                    continue
                targets = [
                    c
                    for c in turn
                    if c is not whose and on_party_side(c) != on_party_side(whose)
                ]
            for target in targets:
                key = (caster, effect["name"], modifier, target["name"])
                if modifier.whose is WhoseTurn.ENEMY and key in seen:
                    continue
                seen.add(key)
                found.append(
                    Firing(
                        bearer=bearer,
                        badge=effect["name"],
                        source=effect.get("source"),
                        caster=caster,
                        trigger=modifier,
                        target=target,
                    )
                )
    return found


# For an attack of a known kind (the key), the kinds a trigger can ask for
# that it surely is, and those it surely isn't; the rest can't be told (a
# weapon attack may be melee or ranged).
_KINDS: dict[AttackKind, tuple[set[AttackKind], set[AttackKind]]] = {
    AttackKind.WEAPON: ({AttackKind.WEAPON}, {AttackKind.UNARMED, AttackKind.SPELL}),
    AttackKind.UNARMED: (
        {AttackKind.UNARMED, AttackKind.MELEE},
        {AttackKind.WEAPON, AttackKind.SPELL, AttackKind.RANGED},
    ),
    AttackKind.SPELL: ({AttackKind.SPELL}, {AttackKind.WEAPON, AttackKind.UNARMED}),
    AttackKind.MELEE: ({AttackKind.MELEE}, {AttackKind.RANGED}),
    AttackKind.RANGED: (
        {AttackKind.RANGED},
        {AttackKind.MELEE, AttackKind.UNARMED},
    ),
}


def kind_fits(wanted: AttackKind, kind: AttackKind | None) -> bool | None:
    """Whether an attack of `kind` is one of the `wanted` kind; None when
    that can't be told (the kind isn't known, or doesn't say: a weapon
    attack asked about being melee)."""
    if wanted is AttackKind.ANY or wanted is kind:
        return True
    if kind is None or kind is AttackKind.ANY:
        return None
    surely, never = _KINDS[kind]
    if wanted in surely:
        return True
    if wanted in never:
        return False
    return None


def _a(text: str) -> str:
    return f"an {text}" if text[:1] in "aeiou" else f"a {text}"


def is_down(char: dict) -> bool:
    """Whether char is dead, as far as these plain dicts tell: at 0 HP and
    not one who makes Death Saving Throws (CardsMixin._char_death_state)."""
    if char.get("hp", 1) > 0 or char.get("max_hp", 1) <= 0:
        return False
    if char.get("_is_player") or char.get("death_saves", False):
        return char.get("death_saves_fail", 0) >= 3
    return True


# The conditions that give Incapacitated: a creature with one takes no
# Reaction (Paralyzed, Petrified, Stunned, Unconscious too).
_INCAPACITATING = conditions_with(Condition.INCAPACITATED)


def reaction_lack(char: dict) -> str | None:
    """Why char can't take a Reaction now: it's used this round, or char is
    Incapacitated (or worse). None when it can."""
    if (char.get("action_uses") or {}).get(ActionCost.REACTION, 0) >= 1:
        return "Reaction used"
    if any(rules_condition(c) in _INCAPACITATING for c in char.get("conditions", [])):
        return "Incapacitated"
    return None


# The outcomes whose rows are the owner's own and fire on itself.
_OWN = (BloodiedOutcome, InitiativeOutcome, FailedSaveOutcome)


def _owner_of(outcome: Outcome) -> dict:
    """Whose rows come with outcome: the attacker's (HIT, MISS), those of
    the creature that took the damage (TAKES_DAMAGE), or of the one that
    reduced a creature to 0 Hit Points (REDUCES_TO_ZERO)."""
    if isinstance(outcome, DamageOutcome):
        return outcome.target
    if isinstance(outcome, KnockoutOutcome):
        return outcome.source
    if isinstance(outcome, BloodiedOutcome):
        return outcome.target
    if isinstance(outcome, InitiativeOutcome):
        return outcome.char
    if isinstance(outcome, UsesOutcome):
        return outcome.owner
    if isinstance(outcome, FailedSaveOutcome):
        return outcome.char
    if isinstance(outcome, AttackRollOutcome):
        return outcome.owner
    return outcome.attacker


def outcome_firings(
    outcomes: Iterable[Outcome],
    rows_of: Callable[[dict], list[TriggerRow]],
    *,
    is_dead: Callable[[dict], bool] = is_down,
    used_this_turn: Collection[tuple[str, str]] = (),
    distance_of: DistanceOf | None = None,
    sees_of: SeesOf | None = None,
    others: Iterable[dict] = (),
) -> tuple[list[HitFiring], list[str]]:
    """The triggered rows (`rows_of`, effect_options.triggered_rows) that
    come with `outcomes` (one Apply's: Times 3 is three, Multiattack's two
    attacks two): an attacker's for its hits and misses, for damage a
    creature took, that creature's (Hellish Rebuke, against the one that
    dealt it), for a creature reduced to 0 Hit Points, the one that did
    it (Dark One's Blessing), and for one damage left Bloodied, its own
    (Harvest Undead). Each once per (owner, target, row), and a once-per-turn row
    once in all, nor if it's in `used_this_turn` ((owner, row) names).

    A row is left out when its event isn't what happened (HIT, MISS,
    TAKES_DAMAGE), it comes `after` another row that it wasn't, its attack
    kind isn't the attack's, it needs a Critical Hit or damage dealt that the
    attack didn't have, the target is bigger than `largest_target`, not an
    enemy of the owner (`enemy_only`), dead (but for a knockout's), or
    already has every condition the row gives, or it takes a Reaction its
    owner can't take (used this round, Incapacitated). With no uses left
    it's left out too, and said in the second list ("Hill's Tumble: no uses
    left", Q42).

    A row is AUTO when it isn't optional, has no `when`, costs nothing and
    every gate was checked; otherwise ASK, with `why` for each gate that
    couldn't be (the target's size, the attack's kind, which row hit). A
    `when` the map's distance settles isn't asked (`distance_of`, step 27),
    nor its "you can see it" (`sees_of`, step 28).

    A knockout also fires the REDUCES_TO_ZERO rows of each of `others` (the
    fight's creatures) with `others_within_ft`, for an enemy of theirs
    another creature dropped (Dark One's Blessing's "someone else reduces
    an enemy within 10 feet of you"): within that distance on the map as
    any of its rows would, farther not at all, and asked "if it was within
    10 feet of you" when the distance isn't known."""
    found: list[HitFiring] = []
    spent: list[str] = []
    seen: set[tuple] = set()
    once: set[tuple] = set()
    rows_by_owner: dict[int, list[TriggerRow]] = {}
    others = list(others)

    def candidates(outcome: Outcome):
        owner = _owner_of(outcome)
        if id(owner) not in rows_by_owner:
            rows_by_owner[id(owner)] = rows_of(owner)
        for row in rows_by_owner[id(owner)]:
            yield owner, row, _firing(
                outcome, row, is_dead, distance_of=distance_of, sees_of=sees_of
            )
        if not isinstance(outcome, KnockoutOutcome):
            return
        for other in others:
            if other is outcome.source or other is outcome.target:
                continue
            if id(other) not in rows_by_owner:
                rows_by_owner[id(other)] = rows_of(other)
            for row in rows_by_owner[id(other)]:
                if row.trigger.others_within_ft is None:
                    continue
                yield other, row, _knockout_nearby(
                    outcome, other, row, is_dead, distance_of
                )

    for outcome in outcomes:
        for owner, row, firing in candidates(outcome):
            if firing is None:
                continue
            key = (id(owner), id(firing.target), row.name)
            once_key = (owner["name"], row.once_name)
            if key in seen or (row.trigger.once_per_turn and once_key in once):
                continue
            if row.trigger.once_per_turn and once_key in used_this_turn:
                continue
            if row.uses is not None and row.uses[0] <= 0:
                line = f"{row.name}: no uses left"
                if line not in spent:
                    spent.append(line)
                continue
            seen.add(key)
            once.add(once_key)
            found.append(firing)
    return found, spent


def hit_by_firings(
    outcome: AttackOutcome,
    rows_of: Callable[[dict], list[TriggerRow]],
    *,
    is_dead: Callable[[dict], bool] = is_down,
    distance_of: DistanceOf | None = None,
    sees_of: SeesOf | None = None,
) -> tuple[list[HitFiring], list[str]]:
    """What the creature `outcome` hits can answer the hit with before its
    damage is dealt (HIT_BY: Shield, Deflect Attacks): its rows of that
    event, each firing against the attacker, with the gates checked as in
    outcome_firings (the attack's kind, a Critical Hit, the attacker's size,
    a Reaction it can still take, uses left). They all cost something, so
    they ask. Rows with no uses left are in the second list."""
    owner = outcome.target
    found: list[HitFiring] = []
    spent: list[str] = []
    if not outcome.hits:
        return found, spent
    for row in rows_of(owner):
        firing = _firing(
            outcome,
            row,
            is_dead,
            before_damage=True,
            distance_of=distance_of,
            sees_of=sees_of,
        )
        if firing is None:
            continue
        if row.uses is not None and row.uses[0] <= 0:
            spent.append(f"{row.name}: no uses left")
            continue
        found.append(firing)
    return found, spent


def attack_roll_firings(
    attacker: dict,
    target: dict,
    others: Iterable[dict],
    rows_of: Callable[[dict], list[TriggerRow]],
    *,
    is_dead: Callable[[dict], bool] = is_down,
    distance_of: DistanceOf | None = None,
    sees_of: SeesOf | None = None,
) -> list[HitFiring]:
    """What the creatures in `others` can answer attacker's attack roll
    against target with, before it's rolled (ATTACKS: Warding Flare, "when
    a creature ... makes an attack roll, you can take a Reaction to impose
    Disadvantage on the roll"): their rows of that event, each firing
    against the attacker, with the gates of outcome_firings (an enemy of
    the owner, a Reaction it can still take, uses left). It comes with
    every attack roll the simulator makes, so a row with no uses left is
    left out without a word (not Q42's status line), and only creatures
    that can still take a Reaction are looked at."""
    found: list[HitFiring] = []
    for owner in others:
        if owner is attacker or reaction_lack(owner) is not None or is_dead(owner):
            continue
        outcome = AttackRollOutcome(attacker, target, owner)
        for row in rows_of(owner):
            if row.trigger.event is not TriggerEvent.ATTACKS:
                continue
            if row.uses is not None and row.uses[0] <= 0:
                continue
            firing = _firing(
                outcome, row, is_dead, distance_of=distance_of, sees_of=sees_of
            )
            if firing is not None:
                found.append(firing)
    return found


def badge_hit_firings(
    outcome: AttackOutcome,
    row_of: Callable[[dict, ActiveEffect, WhenHit], TriggerRow | None],
    *,
    is_dead: Callable[[dict], bool] = is_down,
    distance_of: DistanceOf | None = None,
    sees_of: SeesOf | None = None,
) -> list[HitFiring]:
    """What the badges of the creature `outcome` hits answer the hit with,
    once its damage is dealt (WhenHit, plan Q57: Armor of Agathys' Cold
    damage, Fire Shield's): one firing per WhenHit, its bearer the owner and
    the attacker the target. `row_of(bearer, record, modifier)` is the row
    the modifier names, as its caster has it (None: there's no such row).
    Left out on a miss, against a dead attacker, or for an attack surely
    not of the modifier's kind. AUTO when the kind is surely the modifier's
    and there's no `when` (or the map's distance settles it: Fire Shield's
    "within 5 feet", step 27); otherwise ASK, saying why."""
    bearer, attacker = outcome.target, outcome.attacker
    if not outcome.hit or attacker is bearer or is_dead(attacker):
        return []
    found: list[HitFiring] = []
    for record, modifier in when_hit_badges(bearer, outcome.badges_at_hit):
        fits = kind_fits(modifier.attacks, outcome.kind)
        if fits is False:
            continue
        row = row_of(bearer, record, modifier)
        if row is None:
            continue
        when = _asked(
            modifier.when,
            bearer,
            attacker,
            distance_of,
            sees_of,
            within_ft=modifier.within_ft,
        )
        if when is None:
            continue  # farther than its "within N feet"
        why = [f"if {when}"] if when else []
        if fits is None:
            why.append(f"if it was {_a(modifier.attacks.value)}")
        found.append(
            HitFiring(
                owner=bearer,
                target=attacker,
                row=row,
                mode=TriggerMode.ASK if why else TriggerMode.AUTO,
                why="; ".join(why),
                outcome=outcome,
            )
        )
    return found


def _asked(
    when: str,
    owner: dict,
    target: dict,
    distance_of: DistanceOf | None,
    sees_of: SeesOf | None = None,
    *,
    within_ft: int | None = None,
    sees: bool = False,
):
    """What a trigger (or a WhenHit) asks about `target`, as the map leaves
    it: None when the map rules it out (farther than `within_ft` feet from
    owner, arena plan step 27; unseen by owner with `sees`, step 28); else
    what's still to ask ("" for nothing), what the map couldn't settle of
    the two and `when`, with the distance it settled said: "you can see it
    (25 ft. away)"."""
    feet = None
    if within_ft is not None and distance_of is not None:
        feet = distance_of(owner, target)
        if feet is not None and feet > within_ft:
            return None
    seen = None
    if sees and sees_of is not None:
        seen = sees_of(owner, target)
        if seen is False:
            return None
    left = asked_text(when, within_ft if feet is None else None, sees and seen is None)
    if feet is not None and left:
        return f"{left} ({feet} ft. away)"
    return left


def _firing(
    outcome: Outcome,
    row: TriggerRow,
    is_dead: Callable[[dict], bool],
    *,
    before_damage: bool = False,
    distance_of: DistanceOf | None = None,
    sees_of: SeesOf | None = None,
) -> HitFiring | None:
    """row's firing for outcome, if its gates let it fire (uses aside).
    `before_damage`: the hit's HIT_BY rows, of the creature hit. A `when`
    the map settles (`distance_of`, `sees_of`: _asked) is no longer
    asked, and one it rules out doesn't fire."""
    trigger = row.trigger
    event = trigger.event
    if isinstance(outcome, DamageOutcome):
        if event is not TriggerEvent.TAKES_DAMAGE or outcome.taken <= 0:
            return None
        owner, target = outcome.target, outcome.source
    elif isinstance(outcome, KnockoutOutcome):
        if event is not TriggerEvent.REDUCES_TO_ZERO:
            return None
        owner, target = outcome.source, outcome.target
    elif isinstance(outcome, BloodiedOutcome):
        if event is not TriggerEvent.BLOODIED:
            return None
        owner = target = outcome.target  # it's the owner's own
    elif isinstance(outcome, UsesOutcome):
        if event is not TriggerEvent.USES or trigger.after != outcome.row:
            return None
        owner, target = outcome.owner, outcome.target
    elif isinstance(outcome, FailedSaveOutcome):
        if event is not TriggerEvent.FAILS_SAVE:
            return None
        owner = target = outcome.char
    elif isinstance(outcome, AttackRollOutcome):
        if event is not TriggerEvent.ATTACKS:
            return None
        owner, target = outcome.owner, outcome.attacker
    elif isinstance(outcome, InitiativeOutcome):
        if event is not TriggerEvent.ROLLS_INITIATIVE:
            return None
        owner = target = outcome.char
        if (row.heals or row.regains) and not _restores_anything(owner, row):
            return None  # nothing to regain: keep the use
    elif before_damage:
        if event is not TriggerEvent.HIT_BY or not outcome.hits:
            return None
        owner, target = outcome.target, outcome.attacker
    elif event is TriggerEvent.HIT:
        if not outcome.hits:
            return None
        owner, target = outcome.attacker, outcome.target
    elif event is TriggerEvent.MISS:
        if outcome.hits:
            return None
        owner, target = outcome.attacker, outcome.target
    elif event is TriggerEvent.HIT_OR_MISS:
        owner, target = outcome.attacker, outcome.target
    else:
        return None  # not this outcome's event
    if owner is target and not isinstance(outcome, _OWN):
        return None  # its own damage (Hellish Rebuke answers another's)
    if row.takes_reaction and reaction_lack(owner) is not None:
        return None
    if row.takes_reaction and is_dead(owner):
        return None
    why: list[str] = []
    attack = outcome if isinstance(outcome, AttackOutcome) else None
    if attack is not None and attack.row and attack.row == row.once_name:
        return None  # its own attack (Horde Breaker's, with the same weapon)
    if trigger.after and attack is not None:
        if attack.row and trigger.after not in (attack.row, attack.weapon):
            return None
        if not attack.row and row.picked_only:
            return None  # a casting's later step, a weapon's mastery: picked only
        if not attack.row:
            why.append(f"if it was {trigger.after}")
    if attack is not None:
        fits = kind_fits(trigger.attacks, attack.kind)
        if fits is False:
            return None
        if fits is None:
            why.append(f"if it was {_a(trigger.attacks.value)}")
        if trigger.critical_only and not attack.critical:
            return None
        if trigger.needs_damage:
            if attack.damage_dealt is not None and attack.damage_dealt <= 0:
                return None
            if attack.damage_dealt is None:
                why.append(f"if it dealt {target['name']} damage")
    if trigger.largest_target is not None:
        fits_size = size_fits(size_in_use(target), trigger.largest_target)
        if fits_size is False:
            return None
        if fits_size is None:
            why.append(f"{target['name']}'s size isn't known")
    if trigger.enemy_only and on_party_side(owner) == on_party_side(target):
        return None
    # The one a knockout reduced to 0 may well be dead: that's what it's for;
    # and a row that goes on another creature (Cleave) only starts from it.
    if (
        is_dead(target)
        and not isinstance(outcome, KnockoutOutcome)
        and trigger.aim is not TriggerAim.ANOTHER
    ):
        return None
    # What it gives lands on its owner (Shield) or its target (Prone).
    gets = owner if row.on_self else target
    conditions = gets.get("conditions") or []
    if row.conditions and all(c in conditions for c in row.conditions):
        return None
    when = _asked(
        trigger.when,
        owner,
        target,
        distance_of,
        sees_of,
        within_ft=trigger.within_ft,
        sees=trigger.sees,
    )
    if when is None:
        return None  # farther than its "within N feet", or unseen
    automatic = not (
        trigger.optional
        or when
        or row.costs
        or row.takes_reaction
        or trigger.aim is not TriggerAim.TARGET
    )
    if when:
        why.insert(0, f"if {when}")
    mode = TriggerMode.AUTO if automatic and not why else TriggerMode.ASK
    return HitFiring(
        owner=owner,
        target=target,
        row=row,
        mode=mode,
        why="; ".join(why),
        outcome=outcome,
    )


def _knockout_nearby(
    outcome: KnockoutOutcome,
    owner: dict,
    row: TriggerRow,
    is_dead: Callable[[dict], bool],
    distance_of: DistanceOf | None,
) -> HitFiring | None:
    """owner's row with `others_within_ft` for a knockout another creature
    made (outcome.source): its gates as for the owner's own (an enemy of
    the owner's), then the distance from owner to the one dropped: farther
    than the row's feet, nothing; not known, asked."""
    feet_limit = row.trigger.others_within_ft
    if is_dead(owner):
        return None
    firing = _firing(replace(outcome, source=owner), row, is_dead)
    if firing is None or feet_limit is None:
        return None
    feet = distance_of(owner, outcome.target) if distance_of is not None else None
    if feet is not None:
        return firing if feet <= feet_limit else None
    why = f"if it was within {feet_limit} feet of you"
    return replace(
        firing,
        mode=TriggerMode.ASK,
        why="; ".join(part for part in (why, firing.why) if part),
    )


def _restores_anything(owner: dict, row: TriggerRow) -> bool:
    """Whether a row that heals or gives feature uses back would give owner
    anything now: Hit Points below its maximum, or a use to regain."""
    hurt = owner.get("hp", 0) < hit_point_maximum(owner)
    return (row.heals and hurt) or row.regainable > 0
