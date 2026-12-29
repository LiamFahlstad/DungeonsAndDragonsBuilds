"""Rolling Initiative and starting the fight, Qt-free: who rolls
(rolling_turns), the turn order the rolls give (turn_order), and the start
itself (start_fight), which the combat window's Start Combat button and a
simulated fight both run. Typing the rolls in, and the screen they're
typed on, stay the window's."""

from itertools import groupby

from combat.lasting_effects.ability_scores import ability_modifier_of
from combat.lasting_effects.outcomes import InitiativeOutcome, Outcome
from combat.turns import Phase

from .asker import Asker
from .fight import (
    INITIATIVE_KEY,
    Fight,
    InitiativeTie,
    RolledTurn,
    initiative_units,
)
from .step import Step
from .summoning import follows_owner, place_after_owners
from .summons import summon_owner
from .turn_passing import allow_a_slot_again, log_turn_start


def rolling_turns(fight: Fight) -> list[list[dict]]:
    """The turns that roll Initiative, in the order the Initiative screen
    lists them: everyone's (an initiative group's once, with its first
    member's modifier) but a player's summon that goes right after its
    owner. One that rolls its own (SummonTurn.OWN_INITIATIVE) rolls with
    the monsters."""
    return [
        unit
        for unit in initiative_units(fight.characters)
        if summon_owner(fight, unit[0]) is None or not follows_owner(unit[0])
    ]


def turn_order(
    asker: Asker, rolled: list[RolledTurn], *, ask_ties: bool
) -> list[RolledTurn] | None:
    """`rolled` from the highest total to the lowest. Turns with the same
    total are a tie: with `ask_ties` (the setting ask_initiative_ties) the
    GM orders each one (Asker.order_ties), otherwise the higher Dexterity
    modifier goes first, and the Initiative screen's order after that.
    None when the GM went back to the Initiative screen instead."""
    order = sorted(rolled, key=lambda turn: turn.total, reverse=True)
    runs = _same_totals(order)
    ties = [
        InitiativeTie(same[0].total, [turn.unit for turn in same])
        for same in runs
        if len(same) > 1
    ]
    if not ties:
        return order
    if not ask_ties:
        return sorted(order, key=_total_then_dexterity, reverse=True)
    answered = asker.order_ties(ties)
    if answered is None:
        return None
    chosen = {tie.total: tie.units for tie in answered}
    ordered: list[RolledTurn] = []
    for same in runs:
        total = same[0].total
        if total in chosen:
            ordered += [RolledTurn(unit, total) for unit in chosen[total]]
        else:
            ordered += same
    return ordered


def _same_totals(order: list[RolledTurn]) -> list[list[RolledTurn]]:
    """`order`'s runs of turns with the same total."""
    return [list(same) for _, same in groupby(order, lambda turn: turn.total)]


def _total_then_dexterity(turn: RolledTurn) -> tuple[int, int]:
    return turn.total, ability_modifier_of(turn.unit[0], "DEX")


def start_fight(step: Step, rolled: list[RolledTurn], *, ask_ties: bool) -> bool:
    """Start the fight with the Initiative each of `rolled` (rolling_turns)
    got: everyone keeps theirs (INITIATIVE_KEY, for a summon that rolls its
    own later), the turn order is turn_order's with players' summons right
    after their owners, everyone in the fight stands in it, and whose
    turn comes first is logged (log_turn_start). False, with no turn order,
    when the GM went back to the Initiative screen from the tie-break."""
    fight = step.fight
    for turn in rolled:
        for member in turn.unit:
            member[INITIATIVE_KEY] = turn.total
    order = turn_order(step.asker, rolled, ask_ties=ask_ties)
    if order is None:
        return False
    summons = [
        char
        for char in fight.characters
        if summon_owner(fight, char) and follows_owner(char)
    ]
    in_order = place_after_owners([c for turn in order for c in turn.unit], summons)
    fight.characters[:] = in_order
    fight.initiative_order = list(in_order)
    fight.current_turn_idx = 0
    fight.phase = Phase.COMBAT
    allow_a_slot_again(fight)
    log_turn_start(step)
    return True


def initiative_outcomes(fight: Fight) -> list[Outcome]:
    """Everyone in the turn order rolled Initiative, for what that triggers
    (Uncanny Metabolism, Superior Inspiration): outcome_triggers.py's
    resolve_outcome_triggers, once the fight has started."""
    return [InitiativeOutcome(char) for char in fight.initiative_order]
