"""What the kept areas on the map remind the GM of as a turn passes,
Qt-free: whoever starts its turn in an area that stays (Web) or in a
hazard, and whoever just ended its turn in an area (Moonbeam) or by a
wall's damaging side (Wall of Fire). Each gets a GM-only log line, and an
area whose rules act then gets its button in the turn column (an
AreaPrompt). Passing a turn (turn_passing.py's pass_turn) calls
remind_lasting_areas last; area_prompt is also how the window
offers an area's button to who walks into it."""

from collections.abc import Iterable, Sequence

from combat.arena.lasting import (
    AREA_KEY,
    AreaPrompt,
    areas_beside,
    areas_holding,
    find_area,
    lasting_areas,
    record_timing,
)
from combat.lasting_effects.firings import Firing, HitFiring, OpportunityAttack
from combat.turns import Phase
from combat_effects.area import AreaTiming

from .fight import Fight
from .health import is_dead
from .moves import hazards_under
from .step import Step


def remind_lasting_areas(
    step: Step,
    turn: list[dict],
    ended: list[dict],
    *,
    offered: Sequence[Firing | AreaPrompt],
) -> list[AreaPrompt]:
    """Whoever of `turn` starts its turn in a kept area or a hazard, and
    whoever of `ended` just ended its turn in a kept area or by a wall's
    damaging side: a GM-only log line each ("Goblin starts its turn in
    Clover's Moonbeam."), and for an area whose rules act then (Web as a
    turn starts, Moonbeam as one ends) its button (StepResult.
    turn_prompts). A hazard is a line for the turn column
    (StepResult.turn_notes), as what starting the turn did. `offered` are
    the turn-column buttons this Next has offered already, so an area acts
    on a creature only once per turn. The dead get nothing. Returns the
    buttons it offered, in turn_prompts' order."""
    fight = step.fight
    if fight.phase != Phase.COMBAT:
        return []
    settings = fight.map_settings()
    areas = lasting_areas(fight.characters, settings)
    prompts: list[AreaPrompt] = []
    for when, chars, verb in (
        (AreaTiming.ENDS, ended, "ends"),
        (AreaTiming.STARTS, turn, "starts"),
    ):
        for char in chars:
            if is_dead(char):
                continue
            holding = areas_holding(char, areas, settings) if areas else []
            for area in holding:
                prompt = area_prompt(fight, area.key, char, when, (*offered, *prompts))
                if prompt is not None:
                    prompts.append(prompt)
            # By a wall's damaging side (Wall of Fire): as a turn ends.
            beside = (
                areas_beside(char, areas, settings)
                if areas and when is AreaTiming.ENDS
                else []
            )
            for area in beside:
                prompt = area_prompt(
                    fight, area.key, char, when, (*offered, *prompts), beside=True
                )
                if prompt is not None:
                    prompts.append(prompt)
                line = f"{char['name']} ends its turn by {area.title}'s damaging side."
                step.log(line, character=char["name"], public=False)
            names = [area.title for area in holding]
            hazards = hazards_under(char, settings) if when is AreaTiming.STARTS else []
            if not names and not hazards:
                continue
            line = f"{char['name']} {verb} its turn in {', '.join(names + hazards)}."
            step.log(line, character=char["name"], public=False)
            if hazards:
                step.result.turn_notes.append(
                    f"{char['name']} starts its turn in {', '.join(hazards)}."
                )
    step.result.turn_prompts.extend(prompts)
    return prompts


def area_prompt(
    fight: Fight,
    key: str,
    char: dict,
    when: AreaTiming,
    offered: Iterable[Firing | HitFiring | OpportunityAttack | AreaPrompt],
    *,
    beside: bool = False,
) -> AreaPrompt | None:
    """The button for kept area `key` acting on char `when`, or None: none
    unless the fight is on, the area is still up, char isn't dead and the
    area's rules act then (an area acting on who enters it acts on who
    it's moved onto too), and none when `offered` has a button for the
    same area and creature already (a creature makes its save "only once
    per turn"). `beside`: char ended its turn by a wall's damaging side,
    not in it."""
    found = find_area(fight.characters, key)
    if fight.phase != Phase.COMBAT or found is None:
        return None
    if is_dead(char):
        return None
    if when not in record_timing(found.entry[AREA_KEY]):
        return None
    if any(
        isinstance(p, AreaPrompt) and p.key == key and p.target is char for p in offered
    ):
        return None
    return AreaPrompt(found.caster, char, found.entry["name"], key, when, beside=beside)
