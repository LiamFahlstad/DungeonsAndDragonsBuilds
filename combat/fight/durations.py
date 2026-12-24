"""What runs out as a turn passes, Qt-free: a feature's timer at each new
round, an effect's duration (combat/lasting_effects/active_effects.py), and
a spell's timer on the turn it was cast on (spells.py's ticks_now). Each
ends what ran out, logged, with what that ending sets off (cascade.py).
Passing a turn (the combat window's TurnsMixin._pass_turn) calls them."""

from combat.lasting_effects.active_effects import active_effects, tick
from rules.numbers import SECONDS_PER_ROUND

from . import spells
from .cascade import clear_concentration_if_unused, end_spell_effects, remove_condition
from .step import Step


def tick_feature_timers(step: Step):
    """A round off every combatant's active feature timers (Rage's 10
    minutes), as a new round begins: each that reaches 0 expires, logged."""
    for char in step.fight.characters:
        active_features = char.get("active_features")
        if not active_features:
            continue
        remaining = []
        for entry in active_features:
            entry["time_left"] = max(entry["time_left"] - SECONDS_PER_ROUND, 0)
            if entry["time_left"] > 0:
                remaining.append(entry)
            else:
                step.log(
                    f"{char['name']}'s {entry['name']} expires",
                    note_turn=False,
                    character=char["name"],
                )
        char["active_features"] = remaining
    step.result.all_cards = True


def tick_effect_durations(
    step: Step, ended: list[dict], started: list[dict], new_round: bool
):
    """Count the effects' durations down as the turn passes from `ended`
    to `started` (`new_round` when that begins a round), ending each one
    whose time or turns run out: logged, then its badge taken off with what
    that sets off (cascade.py's remove_condition)."""
    ended_names = {c["name"] for c in ended}
    started_names = {c["name"] for c in started}
    in_order = {c["name"] for c in step.fight.initiative_order}
    for char in step.fight.characters:
        effects = active_effects(char)
        if not any(e["duration"] is not None for e in effects):
            continue
        for effect in list(effects):
            duration = effect["duration"]
            if duration is None:
                continue
            if tick(duration, ended_names, started_names, new_round, in_order):
                step.log(
                    f"{char['name']}'s {effect['name']} expires",
                    note_turn=False,
                    character=char["name"],
                )
                remove_condition(step, char, effect["name"])
                # Shown as it ends: what its ending says stands until the
                # next line logged.
                step.show_so_far()
        step.result.change(char)


def tick_spell_timers(step: Step, started: list[dict], new_round: bool):
    """A round off the active spell timers due as the turn passes to
    `started` (`new_round` when that begins a round): spells.py's
    ticks_now says which. Each that runs out expires, logged, what it put
    on its targets comes off them (cascade.py's end_spell_effects), and its
    caster stops Concentrating if no spell of theirs still needs it."""
    started_names = {c["name"] for c in started}
    in_order = {c["name"] for c in step.fight.initiative_order}
    ticked = False
    for char in step.fight.characters:
        active_spells = char.get("active_spells")
        if not active_spells:
            continue
        remaining = []
        expired_concentration = False
        for entry in active_spells:
            if not spells.ticks_now(entry, started_names, in_order, new_round):
                remaining.append(entry)
                continue
            ticked = True
            if not spells.tick(entry):
                remaining.append(entry)
                continue
            step.log(
                f"{char['name']}'s {entry['name']} expires",
                note_turn=False,
                character=char["name"],
                value={"condition": entry["name"]},
            )
            if entry.get("concentration"):
                expired_concentration = True
            end_spell_effects(step, entry)
            # Shown as it ends: what its ending says stands until the next
            # line logged.
            step.show_so_far()
        char["active_spells"] = remaining
        if expired_concentration:
            clear_concentration_if_unused(step, char)
    if ticked:
        step.result.all_cards = True
