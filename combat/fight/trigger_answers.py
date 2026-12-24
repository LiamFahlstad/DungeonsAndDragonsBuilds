"""What the creatures in a fight answer an attack roll, a hit or a failed
save with, Qt-free: their triggered rows of ATTACKS (Warding Flare), HIT_BY
(Shield, Deflect Attacks) and FAILS_SAVE (Indomitable), found, asked about
(the Asker's answer_triggers, the trigger pop-up) and used (use_trigger:
the row applied as picking it in the Use / Cast dialog would, through
ApplyHooks.apply_row). damage.py's deal_hit uses them for what a creature
answers damage with.

What an attack's outcome triggers once it's over (Hellish Rebuke, a
weapon's riders) is collected and asked about by the window
(TurnPanelMixin._resolve_attack_triggers), which uses these too."""

from dataclasses import replace

from combat.lasting_effects.firings import HitFiring
from combat.lasting_effects.outcomes import AttackOutcome, FailedSaveOutcome
from combat.lasting_effects.triggers import (
    attack_roll_firings,
    hit_by_firings,
    outcome_firings,
)
from combat.turns import ActionCost
from combat_effects.triggers import TriggerAim

from .apply_hooks import ApplyHooks, HitAnswer
from .attacks import settle_answered_hit
from .cascade import spend_action
from .fight import Fight
from .health import DEAD, death_state
from .picker.trigger_rows import triggered_rows
from .saves import CustomEffect, EffectOption, roll_effect_save
from .step import Step, status_with


def _is_dead(char: dict) -> bool:
    return death_state(char) == DEAD


def _say_now(step: Step, text: str):
    """The status line says `text`, shown now: what's logged after it in
    the same operation clears it, as it would the window's line."""
    step.result.say(text)
    step.show_so_far()


def applies_nothing(option: EffectOption) -> bool:
    """Whether a picker row puts nothing on a creature the simulator can show:
    no roll, amount, condition, uses regained or condition ended (Push)."""
    return not (
        option.rolls
        or option.condition
        or option.ability
        or option.bonus is not None
        or option.regains
        or option.drops_to
        or option.ends_conditions
    )


def others_near(fight: Fight, firing: HitFiring) -> tuple[dict, ...]:
    """Who a row aimed at other creatures can go on besides its target:
    everyone else alive in the fight but its owner. Where they stand is the
    GM's to judge."""
    return tuple(
        char
        for char in fight.characters
        if char is not firing.owner and char is not firing.target and not _is_dead(char)
    )


def use_trigger(
    step: Step,
    firing: HitFiring,
    notes: list[str],
    hooks: ApplyHooks,
    targets: list[dict] | None = None,
    ticked: tuple[int, ...] = (),
) -> bool:
    """Apply a firing's row as picking it in the Use / Cast dialog would
    (hooks.apply_row), on `targets` (its own target if not given), noting in
    `notes` why it couldn't be. `ticked`: its conditional parts the GM ticked
    for firing's own target (TriggerChoice.conditional), dealt to that
    target only. Used, a row whose action doesn't say it takes a Reaction
    still spends one, and a once-per-turn row is counted for the turn. Returns
    whether it was used, on any of them."""
    option = firing.row.option
    if not isinstance(option, EffectOption):
        return False
    used = False
    for target in targets if targets is not None else [firing.target]:
        own = ticked if target is firing.target else ()
        if hooks.apply_row(firing.owner, target, option, firing.outcome, own):
            used = True
            if applies_nothing(option):
                # What it does is done at the table (Push's 10 feet): the
                # log says it was used.
                step.log(
                    f"{firing.caster} uses {firing.row.name} on {target['name']}",
                    character=firing.caster,
                )
        else:
            notes.append(f"{firing.row.name} not used on {target['name']}")
    if not used:
        return False
    if firing.row.reaction_unsaid:
        spend_action(step, firing.owner, ActionCost.REACTION)
    if firing.row.trigger.once_per_turn:
        step.fight.note_trigger_used(firing.caster, firing.row.once_name)
    return True


def answer_firings(
    step: Step, asks: list[HitFiring], notes: list[str], hooks: ApplyHooks
) -> list[tuple[HitFiring, int | None]]:
    """Ask the GM about `asks` in one question (Asker.answer_triggers) and do
    what they answer: use the ones picked, open the Use / Cast dialog for
    those to edit (hooks.edit_trigger), and log a line for the GM about each
    declined one, so the log says it was offered, but a Reaction: not
    taking one isn't something done. Returns the firings used, each with
    what was rolled at the
    table for its own roll, if anything (TriggerChoice.rolled)."""
    # A row aimed at other creatures offers who it can go on.
    asks = [
        (
            replace(firing, others=others_near(step.fight, firing))
            if firing.row.trigger.aim is not TriggerAim.TARGET
            else firing
        )
        for firing in asks
    ]
    step.show_so_far()  # what's happened so far is shown behind the question
    choice = step.asker.answer_triggers(asks)
    applied: list[tuple[HitFiring, int | None]] = []
    for firing in asks:
        if any(firing is f for f in choice.apply):
            targets = firing.aimed_targets(choice.aimed_at(firing))
            if not targets:
                notes.append(
                    f"{firing.row.name}: no creature picked to go on, not used"
                )
                continue
            ticked = choice.conditional_for(firing)
            if use_trigger(step, firing, notes, hooks, targets, ticked):
                applied.append((firing, choice.rolled_for(firing)))
        elif (
            not any(firing is f for f in choice.edit) and not firing.row.takes_reaction
        ):
            step.log(
                f"{firing.caster} didn't use {firing.row.name}"
                f" on {firing.target['name']}",
                character=firing.caster,
                public=False,
            )
    for firing in choice.edit:
        hooks.edit_trigger(firing)
    return applied


def before_attack_roll(
    step: Step,
    attacker: dict | None,
    target: dict | None,
    hooks: ApplyHooks,
    *,
    ask: bool,
):
    """What the others in the fight answer attacker's attack roll against
    target with before it's rolled (ATTACKS: Warding Flare), asked now, as
    the roll is about to be made here. What it applies (Warding Flare's
    Disadvantage on that one roll) the roll then counts. With `ask` off
    (the setting ask_triggers) nothing is asked: a turn-column button would
    come after the roll."""
    if attacker is None or target is None or not ask:
        return
    found = attack_roll_firings(
        attacker,
        target,
        step.fight.characters,
        triggered_rows,
        is_dead=_is_dead,
        distance_of=step.fight.distance_ft,
        sees_of=lambda viewer, other: step.fight.sees(viewer, other).can,
    )
    if not found:
        return
    said = step.show_so_far()
    notes: list[str] = []
    answer_firings(step, found, notes, hooks)
    # Logging cleared the line it said; it comes back now.
    _say_now(step, status_with(said, notes))


def before_hit(
    step: Step, outcome: AttackOutcome, hooks: ApplyHooks, *, ask: bool
) -> HitAnswer:
    """What the creature hit answers the hit with before its damage is dealt
    (HIT_BY: Shield, Deflect Attacks), asked now: the answer changes the
    hit. What it applies spends its Reaction, slot or use. Returns whether
    the attack still hits (Shield's +5 counted in the AC it's checked
    against now) and the damage to take off it (what Deflect Attacks
    rolled). With `ask` off (the setting ask_triggers), each is a
    turn-column button instead, and the hit is dealt as it is."""
    found, spent = hit_by_firings(
        outcome,
        triggered_rows,
        is_dead=_is_dead,
        distance_of=step.fight.distance_ft,
        sees_of=lambda viewer, other: step.fight.sees(viewer, other).can,
    )
    if not found:
        return HitAnswer(hits=True)
    if not ask:
        step.result.prompts.extend(found)
        return HitAnswer(hits=True)
    said = step.show_so_far()
    notes = list(spent)
    answered = answer_firings(step, found, notes, hooks)
    hits, reduction = settle_answered_hit(step, outcome, answered, notes)
    # Logging cleared the hit's own status line; it comes back now.
    _say_now(step, status_with(said, notes))
    return HitAnswer(hits, reduction)


def reroll_failed_save(
    step: Step,
    failed: FailedSaveOutcome,
    effect: CustomEffect,
    hooks: ApplyHooks,
    *,
    ask: bool,
) -> bool:
    """Ask the creature that failed a save rolled here about its FAILS_SAVE
    rows (Indomitable); one used spends its use, and the save is rolled
    again with its bonus, which it must keep. Returns whether the new roll
    succeeds. With `ask` off (the setting ask_triggers), it's a turn-column
    button instead, and the save stays failed."""
    found, spent = outcome_firings([failed], triggered_rows)
    found = [f for f in found if f.row.reroll_save is not None]
    if not found:
        return False
    if not ask:
        step.result.prompts.extend(found)
        return False
    said = step.show_so_far()
    notes = list(spent)
    applied = answer_firings(step, found[:1], notes, hooks)
    success = False
    for firing, at_table in applied:
        bonus = firing.row.reroll_save or 0
        plus = f" + {bonus}" if bonus else ""
        if at_table is not None:
            # The new total as rolled at the table, the bonus in it.
            total, how = at_table, f"{at_table}, rolled at the table"
        else:
            again = roll_effect_save(failed.char, effect)
            if again.total is None:
                continue
            total = again.total + bonus
            how = f"{again.total}{plus} = {total}"
        success = total >= failed.dc
        verb = "makes" if success else "fails"
        step.log(
            f"{failed.char['name']} rerolls the save with {firing.row.name}:"
            f" {how}, {verb} it",
            character=failed.char["name"],
        )
    _say_now(step, status_with(said, notes))
    return success
