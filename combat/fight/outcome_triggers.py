"""What the outcomes of the GM's operations trigger, Qt-free: an attack's hit
or miss (a weapon's riders, Hill's Tumble), damage a creature dealt another
(Hellish Rebuke), a creature reduced to 0 Hit Points (Dark One's Blessing),
a row of its source's used (Ice Knife's explosion) and Initiative rolled
(Uncanny Metabolism). Their triggered rows are found, those that happen by
themselves (AUTO) applied, and the rest asked about in one question
(trigger_answers.py's answer_firings) or, with the setting ask_triggers off,
left as turn-column buttons (StepResult.prompts).

An operation that makes several attacks (an Apply's Times copies and its
targets, the rays of one Scorching Ray, the Damage field's hits) collects
their outcomes (collect_outcomes) and asks about what they trigger once, at
its end. The AUTO rows apply as each outcome comes instead, so the Vex the
first of two attacks gives counts in the second's roll. Nested, only the
outermost collection asks."""

from collections.abc import Iterator
from contextlib import contextmanager

from combat.lasting_effects.active_effects import ActiveEffect
from combat.lasting_effects.firings import HitFiring, TriggerMode, TriggerRow
from combat.lasting_effects.outcomes import AttackOutcome, Outcome
from combat.lasting_effects.triggers import badge_hit_firings, outcome_firings
from combat_effects.modifiers import WhenHit

from .apply_hooks import ApplyHooks
from .fight import Fight
from .health import is_dead
from .picker.trigger_rows import badge_trigger_row, triggered_rows
from .step import FiringKey, Step, status_with
from .trigger_answers import answer_firings, use_trigger


def firing_key(firing: HitFiring) -> FiringKey:
    """A firing as one collection counts it: its owner, its target and its
    row."""
    return (id(firing.owner), id(firing.target), firing.row.name)


@contextmanager
def collect_outcomes(step: Step, hooks: ApplyHooks, *, ask: bool) -> Iterator[None]:
    """Collect the outcomes of everything inside (after_attack), and when
    it's over, resolve what they trigger once (resolve_outcome_triggers).
    Inside another collection, the outer one collects them and asks.
    `ask`: the setting ask_triggers."""
    collector = step.collector
    if collector.outcomes is not None:
        yield
        return
    collector.outcomes = ()
    collector.auto_fired = frozenset()
    try:
        yield
        outcomes: list[Outcome] = [*(collector.outcomes or ())]
        done = collector.auto_fired
    finally:
        collector.outcomes = None
        collector.auto_fired = frozenset()
    resolve_outcome_triggers(step, outcomes, hooks, ask=ask, done=done)


def after_attack(step: Step, outcome: Outcome, hooks: ApplyHooks, *, ask: bool):
    """What `outcome` triggers: its AUTO rows applied now, and the rest asked
    about now, or with the rest of its collection's (collect_outcomes).
    Every hit path comes this way: an Apply's attacks and the rows of its
    source's it follows (UsesOutcome), the Damage field's and the Attack
    roll field's hits and misses, a monster's action button, and the
    damage one creature dealt another or reduced it to 0 Hit Points with.
    What the step has left to show so far is shown first, so the hit's own
    lines come before what it triggers. `ask`: the setting ask_triggers."""
    step.show_so_far()
    collector = step.collector
    if collector.outcomes is not None:
        collector.outcomes = (*collector.outcomes, outcome)
        _apply_auto_firings_now(step, outcome, hooks)
        return
    resolve_outcome_triggers(step, [outcome], hooks, ask=ask)


def _apply_auto_firings_now(step: Step, outcome: Outcome, hooks: ApplyHooks):
    """Apply the AUTO rows `outcome` triggers while its collection is still
    open, and note them so its end doesn't apply them again. A second hit's
    row is applied again when its gates let it (the Vex the second roll
    used up is given anew; a Prone target isn't knocked Prone twice; a
    once-per-turn row is used once). They're applied as at the end: what
    they trigger in turn is resolved by itself, not collected with the
    rest."""
    found, _ = hit_firings(step.fight, [outcome])
    autos = [firing for firing in found if firing.mode is TriggerMode.AUTO]
    if not autos:
        return
    collector = step.collector
    collecting = collector.outcomes
    done = collector.auto_fired | {firing_key(firing) for firing in autos}
    said = step.show_so_far()
    notes: list[str] = []
    collector.outcomes = None
    try:
        for firing in autos:
            use_trigger(step, firing, notes, hooks)
    finally:
        collector.outcomes, collector.auto_fired = collecting, done
    # Logging cleared the hit's own status line; it comes back first.
    step.say_now(status_with(said, notes))


def hit_firings(
    fight: Fight, outcomes: list[Outcome]
) -> tuple[list[HitFiring], list[str]]:
    """What `outcomes` trigger (outcome_firings: the rows of whoever each is
    about), and for each hit, what the badges of the creature hit answer it
    with once its damage is dealt (badge_hit_firings: Armor of Agathys'
    Cold damage), each once per (owner, target, row), as the rows are. With
    the rows with no uses left, for the status line."""

    def sees_of(viewer: dict, other: dict) -> bool | None:
        return fight.sees(viewer, other).can

    def row_of(bearer: dict, record: ActiveEffect, modifier: WhenHit):
        return _badge_row(fight, bearer, record, modifier)

    found, spent = outcome_firings(
        outcomes,
        triggered_rows,
        is_dead=is_dead,
        used_this_turn=fight.triggers_used_this_turn(),
        # A `when`'s distance from the map, and Dark One's Blessing's
        # knockouts by others near its owner.
        distance_of=fight.distance_ft,
        sees_of=sees_of,
        others=fight.characters,
    )
    seen = {firing_key(firing) for firing in found}
    for outcome in outcomes:
        if not isinstance(outcome, AttackOutcome):
            continue
        for firing in badge_hit_firings(
            outcome,
            row_of,
            is_dead=is_dead,
            distance_of=fight.distance_ft,
            sees_of=sees_of,
        ):
            if firing_key(firing) not in seen:
                seen.add(firing_key(firing))
                found.append(firing)
    return found, spent


def _badge_row(
    fight: Fight, bearer: dict, record: ActiveEffect, modifier: WhenHit
) -> TriggerRow | None:
    """The row a badge's WhenHit uses, as its caster has it (the bearer, if
    the caster isn't in the fight any more)."""
    name = record.get("caster")
    caster = fight.character_named(name) if name else None
    return badge_trigger_row(caster or bearer, record.get("source"), modifier)


def resolve_outcome_triggers(
    step: Step,
    outcomes: list[Outcome],
    hooks: ApplyHooks,
    *,
    ask: bool,
    done: frozenset[FiringKey] = frozenset(),
):
    """Apply what `outcomes` trigger that happens by itself (AUTO), then ask
    about the rest in one question (answer_firings), or with `ask` (the
    setting ask_triggers) off, leave them as turn-column buttons for the
    rest of the turn (StepResult.prompts). A row is used as picking it in
    the Use / Cast dialog would use it (trigger_answers.py's use_trigger).
    Rows with no uses left are left out and said in the status line.
    `done`: the AUTO firings applied already, as their outcome came."""
    if not outcomes:
        return
    found, spent = hit_firings(step.fight, outcomes)
    found = [firing for firing in found if firing_key(firing) not in done]
    said = step.show_so_far()
    notes = list(spent)
    for firing in found:
        if firing.mode is TriggerMode.AUTO:
            use_trigger(step, firing, notes, hooks)
    asks = [firing for firing in found if firing.mode is TriggerMode.ASK]
    if asks and not ask:
        step.result.prompts.extend(asks)
    elif asks:
        answer_firings(step, asks, notes, hooks)
    if notes or found:
        # Logging cleared the hit's own status line; it comes back first.
        step.say_now(status_with(said, notes))
