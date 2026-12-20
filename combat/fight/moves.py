"""Moving a creature on the battle map, Qt-free: its own walk, a teleport,
a push or pull, and a Grappled creature dragged along by its grappler's
walk. Each move is a GM-only log line; what it warns of or reminds of
(going past its Speed, an Opportunity Attack, an area or hazard entered) is
logged too and handed back
as lines for the status. The turn-column buttons it offers go in the Step's
result (StepResult.prompts), for the window to make."""

from enum import Enum

from combat.arena.arena import (
    POSITION_KEY,
    ArenaSettings,
    footprint,
    position,
    straight_ft,
)
from combat.arena.geometry import Cell
from combat.arena.grapples import (
    drag_costs_extra,
    dragged_to,
    grappled_by,
    stretched,
)
from combat.arena.lasting import entered, who_is_in
from combat.arena.movement import (
    MOVED_KEY,
    dashes,
    movement_ft,
    movement_rules,
    stand_up_ft,
    walking_speed_ft,
)
from combat.arena.placement import can_end_at, nearest_free
from combat.arena.pushes import push_destination, push_order, too_big
from combat.arena.reach import opportunity_attackers, reactive_strikers
from combat.arena.speeds import SpeedMode, mode_of, speed_of_mode
from combat.arena.walking import move_cost, walk_path
from combat.lasting_effects.firings import OpportunityAttack
from combat.lasting_effects.modifiers import has_condition
from rules.conditions import Condition
from utils.wording import and_list
from combat_effects.area import AreaTiming
from combat_effects.combat_effect import CombatPush
from combat_effects.standard_action import StandardAction

from .cascade import remove_condition
from .picker.effect_options import opportunity_attack_row
from .step import AreaEntered, Step


class MoveKind(Enum):
    """How a token dropped on a cell gets there (step 17). A walk is the
    creature's own movement. A teleport (Rules Glossary, Teleportation) and
    a push (a Shove, Thunderwave) aren't: they spend no movement and
    provoke no Opportunity Attack. A drag (step 22) is a Grappled creature
    taken along by its grappler's walk: no key asks for it."""

    WALK = "walk"
    TELEPORT = "teleport"
    PUSH = "push"
    DRAG = "drag"


def move_combatant(step: Step, char: dict, cell: Cell, kind: MoveKind = MoveKind.WALK):
    """Put char's anchor on `cell`. One not on the map yet is placed there,
    or on the nearest free cell (the plan's Q4), and moves nothing. One on
    it walks there, by the cheapest way, and its feet moved this turn grow
    by that, or by the straight distance when no walk gets there (walled
    in); it can't end on anyone (Q4), but where what it has lets it
    (can_end_at: a Swarm's space, inside a wall with Incorporeal Movement).
    The move is a GM-only log line (Q3), and going past its Speed is warned
    about, not refused (Q2).

    A teleport or a push (`kind`, step 17) isn't char's own movement: it
    spends none (Rules Glossary, Teleportation: it "doesn't expend
    movement"), reminds of no Opportunity Attack ("never provokes"), and its
    line says which, with the straight distance. It ends only where a walk
    could (a teleport onto someone appears "in the nearest unoccupied space
    of your choice": the GM clicks that one), and areas and hazards entered
    are reminded of as for a walk. What it has to say is the status line,
    and the views are brought up to date."""
    lines = relocate(step, char, cell, kind)
    lines += end_stretched_grapples(step)
    if lines:
        step.result.say(" ".join(lines))
    step.result.views = True


def relocate(
    step: Step,
    char: dict,
    cell: Cell,
    kind: MoveKind = MoveKind.WALK,
    pulled: bool = False,
) -> list[str]:
    """move_combatant's move, without the status line or the redraw: what
    it has to say (a refusal, the warnings and reminders), for the caller to
    show. A push from the Custom Effect moves several in one Apply this way
    (push_targets)."""
    fight = step.fight
    settings, name = fight.map_settings(), char["name"]
    if position(char) is None:
        anchor = nearest_free(char, [cell], fight.characters, settings)
        if anchor is None:
            return [f"No room on the map for {name}."]
        char[POSITION_KEY] = anchor.to_list()
        fight.arena_settings.in_use = True
        return []
    if position(char) == cell:
        return []
    if not can_end_at(char, cell, fight.characters, settings):
        what = {
            MoveKind.WALK: "end a move",
            MoveKind.TELEPORT: "teleport",
            MoveKind.PUSH: "be pushed",
            MoveKind.DRAG: "be dragged",
        }[kind]
        nearest = (
            " A teleport there appears in the nearest unoccupied space of"
            " your choice instead (Teleportation): click that one."
            if kind is MoveKind.TELEPORT
            else ""
        )
        return [
            f"{name} can't {what} there: it's off the map, a wall,"
            " an object that blocks movement or someone else's space." + nearest
        ]
    start = position(char)
    before = who_is_in(fight.characters, settings)
    hazards_before = hazards_under(char, settings)
    # Someone moved on the map: it's in use, and its distances count
    # from now on (Decision 29).
    settings.in_use = fight.arena_settings.in_use = True
    warnings = []
    if kind is not MoveKind.WALK:
        feet = straight_ft(char, cell, settings) or 0
        char[POSITION_KEY] = cell.to_list()
        line = forced_move_line(char, start, cell, feet, kind, settings, pulled)
        step.log(line, public=False)
        warnings.append(line)
    else:
        walked = move_cost(char, fight.characters, settings, cell)
        # The way it's taken to have walked, for whose reach it passed.
        path = walk_path(char, fight.characters, settings, cell)
        feet = walked if walked is not None else straight_ft(char, cell, settings)
        feet = feet or 0
        # Whom it drags along (Rules Glossary, Grappled: Movable).
        held = [h for h in grappled_by(char, fight.characters) if position(h)]
        char[POSITION_KEY] = cell.to_list()
        char[MOVED_KEY] = int(char.get(MOVED_KEY, 0)) + feet
        mode = mode_of(char)
        speed = speed_of_mode(char)
        if speed is None:
            speed = walking_speed_ft(char)
        step.log(
            move_line(
                char, start, cell, feet, walked is not None, speed, settings, mode
            ),
            public=False,
        )
        movement = movement_ft(char)
        if movement is not None and char[MOVED_KEY] > movement:
            with_dash = f" ({movement} ft. with its {_dashes_text(char)})"
            warnings.append(
                f"{name} moved {char[MOVED_KEY]} ft., {mode.rule_name}"
                f" {speed} ft." + (with_dash if dashes(char) else "")
            )
        # Dragged first: the creature it holds is still beside it when
        # its walk is measured for Opportunity Attacks.
        if held and start is not None:
            warnings += drag(step, char, start, held)
        if walked is not None and start is not None:
            warnings += opportunity_attack_reminders(step, char, start, path)
    if kind is MoveKind.WALK and has_condition(char, Condition.PRONE):
        stand = stand_up_ft(char)
        costs = "half its Speed" if stand is None else f"{stand} ft."
        warnings.append(f"{name} is Prone and crawls; standing up costs {costs}.")
    if any(settings.terrain.blocks(c) for c in footprint(char, settings.distance_rule)):
        sources = ", ".join(movement_rules(char).sources)
        warnings.append(
            f"{name} is inside a wall or an object ({sources}): Incorporeal"
            " Movement deals 1d10 Force damage if its turn ends there."
        )
    # Whoever is in an area now that wasn't: the mover walking in, or
    # someone its Emanation moved onto. Each gets the area's button, when
    # its rules say it acts then (step 24).
    after = who_is_in(fight.characters, settings)
    for now_in in entered(before, after):
        who, area = now_in.who, now_in.area
        line = f"{who} enters {area.caster}'s {area.name}."
        step.log(line, character=who, public=False)
        warnings.append(line)
        when = AreaTiming.ENTERS if who == name else AreaTiming.MOVED_ONTO
        step.result.prompts.append(AreaEntered(who, area, when))
    for hazard in hazards_under(char, settings):
        if hazard not in hazards_before:
            line = f"{name} enters a hazard: {hazard}."
            step.log(line, character=name, public=False)
            warnings.append(line)
    return warnings


def drag(step: Step, grappler: dict, start: Cell, held: list[dict]) -> list[str]:
    """Take each of `held`, Grappled by `grappler`, along on its walk from
    `start` (grapples.dragged_to: as far and the same way, else the nearest
    cell within the grapple's range), as a drag: no movement of its own
    spent, no Opportunity Attack for it. Says what it cost the grappler: 1
    extra foot a foot unless the creature is Tiny or two sizes smaller,
    counted in the walk already (arena.reachable). One with nowhere to go
    stays, and the grapple's range may end it."""
    characters, settings = step.fight.characters, step.fight.map_settings()
    lines = []
    for creature in held:
        to = dragged_to(creature, grappler, start, characters, settings)
        if to is not None and to != position(creature):
            lines += relocate(step, creature, to, MoveKind.DRAG)
    costly = [h["name"] for h in held if drag_costs_extra(grappler, h)]
    if costly:
        lines.append(
            f"{grappler['name']} drags {and_list(costly)}: each foot of the walk"
            " costs 1 extra foot."
        )
    return lines


def end_stretched_grapples(step: Step) -> list[str]:
    """End each grapple a move has pulled past its range (Rules Glossary,
    Grappling: it ends "if the distance between the Grappled target and the
    grappler exceeds the grapple's range"): Grappled comes off, logged, and
    a line for the status."""
    lines = []
    for gap in stretched(step.fight.characters, step.fight.map_settings()):
        name = gap.held["name"]
        remove_condition(step, gap.held, Condition.GRAPPLED.value, source=gap.grappler)
        line = (
            f"{gap.grappler['name']}'s grapple on {name} ends: {gap.feet} ft."
            f" apart, past its {gap.range_ft} ft. range."
        )
        step.log(line, character=name, public=False)
        lines.append(line)
    return lines


def push_targets(
    step: Step, pusher: dict, push: CombatPush, targets: list[dict], label: str
) -> list[str]:
    """Move each of `targets` (those `label` landed on) as `push` says,
    straight away from `pusher` or toward it (combat/arena/pushes.py), as
    Push moves: no movement spent, no Opportunity Attack, areas and hazards
    entered reminded of. Only once the map is in use (Decision 29) and with
    both on it; one too big for it ("Large or smaller") stays. Returns the
    lines to show: each move's, and what stopped one short ("Goblin stops
    after 5 of 10 ft.: the map's edge.")."""
    characters, settings = step.fight.characters, step.fight.map_settings()
    if not settings.in_use or position(pusher) is None:
        return []
    lines = []
    for target in push_order(targets, pusher, push, settings):
        if not any(target is c for c in characters):
            continue  # a summon that vanished
        name = target["name"]
        if too_big(target, push):
            size = push.largest.value if push.largest else ""
            line = f"{name} isn't moved by {label}: only {size} or smaller is."
            step.log(line, character=name, public=False)
            lines.append(line)
            continue
        result = push_destination(target, pusher, push, characters, settings)
        if result is None:
            continue
        if result.feet:
            lines += relocate(step, target, result.to, MoveKind.PUSH, push.toward)
        if result.stopped_by:
            line = (
                f"{name} stops after {result.feet} of {push.feet} ft.:"
                f" {result.stopped_by}."
            )
            step.log(line, character=name, public=False)
            lines.append(line)
    return lines + end_stretched_grapples(step)


def opportunity_attack_reminders(
    step: Step, char: dict, start: Cell, path: list[Cell] | None = None
) -> list[str]:
    """Who can make an Opportunity Attack on char, whose walk from `start`
    on its own turn took it out of their reach anywhere along `path`, the
    way it walked (opportunity_attackers, step 23), as GM-only log lines and
    for the status line, and a turn-column button for each (in the Step's
    prompts) that opens Use / Cast with it as the source, char as the
    target, its melee attack picked and its Reaction as the cost: none for a
    Disengaged char (Rules Glossary, Disengage); for one with Flyby, the GM
    judges whether it flew. Polearm Master's Reactive Strike too, for a walk
    that entered such a reach, Disengaged or not. A creature char drags
    isn't one: it went along. A move on someone else's turn (a shove, a
    correction) reminds of nothing: it may not be char's own movement."""
    fight = step.fight
    if not any(char is c for c in fight.current_turn_group()):
        return []
    dragged = grappled_by(char, fight.characters)
    attackers = [
        a
        for a in opportunity_attackers(
            char, start, fight.characters, fight.map_settings(), path
        )
        if not any(a is d for d in dragged)
    ]
    strikers = [
        a
        for a in (
            reactive_strikers(char, path, fight.characters, fight.map_settings())
            if path
            else []
        )
        if not any(a is d for d in dragged)
    ]
    name = char["name"]
    lines = []
    if attackers:
        names = and_list([a["name"] for a in attackers])
        if StandardAction.DISENGAGE in char["conditions"]:
            line = f"{name} leaves {names}'s reach, Disengaged: no Opportunity Attack."
        elif _has_trait(char, "Flyby"):
            line = (
                f"{name} leaves {names}'s reach: no Opportunity Attack if it"
                " flies (Flyby)."
            )
        else:
            each = " each" if len(attackers) > 1 else ""
            line = (
                f"{name} leaves {names}'s reach: an Opportunity Attack{each},"
                " a Reaction, if they can see it. Disengage would have"
                " stopped it."
            )
        lines.append(line)
        if StandardAction.DISENGAGE not in char["conditions"]:
            step.result.prompts += [
                OpportunityAttack(a, char, opportunity_attack_row(a)) for a in attackers
            ]
    if strikers:
        names = and_list([a["name"] for a in strikers])
        lines.append(
            f"{name} enters {names}'s reach: Reactive Strike (Polearm"
            " Master), a Reaction."
        )
        step.result.prompts += [
            OpportunityAttack(
                a, char, opportunity_attack_row(a), name="Reactive Strike"
            )
            for a in strikers
        ]
    for line in lines:
        step.log(line, character=name, public=False)
    return lines


# ---- What a move says ----


def hazards_under(char: dict, settings: ArenaSettings) -> list[str]:
    """The hazards painted under char ("Campfire at C7"), in cell order."""
    shape = settings.distance_rule.shape
    found = []
    for cell in sorted(footprint(char, settings.distance_rule)):
        hazard = settings.terrain.hazard(cell)
        if hazard is not None:
            found.append(f"{hazard.name} at {shape.cell_name(cell)}")
    return found


def _has_trait(char: dict, name: str) -> bool:
    """Whether char's stat block has a trait called `name` (Flyby)."""
    return any(t.name == name for t in char.get("traits") or ())


def _dashes_text(char: dict) -> str:
    """ "Dash", "2 Dashes": the Dash actions char took this turn."""
    count = dashes(char)
    return "Dash" if count == 1 else f"{count} Dashes"


def move_line(
    char: dict,
    start: Cell | None,
    to: Cell,
    feet: int,
    walked: bool,
    speed: int | None,
    settings: ArenaSettings,
    mode: SpeedMode = SpeedMode.WALK,
) -> str:
    """The encounter log's line for char's move from `start` to `to`, which
    cost `feet` (char's "moved_ft" already counts it): "Clover moves from A7
    to C8 (15 ft.; 15 of 30 ft. left this turn)." With no walk there (walled
    in), it "goes" and the feet are the straight line's. By another speed
    (`mode`, step 26), its verb and that speed's name: "Wyvern flies from
    ... (all of its 80 ft. Fly Speed used)"."""
    shape = settings.distance_rule.shape
    where = f"from {shape.cell_name(start) if start else '?'} to {shape.cell_name(to)}"
    name = char["name"]
    head = (
        f"{name} {mode.verb} {where}"
        if walked
        else f"{name} goes {where}, with no way to walk there"
    )
    cost = f"{feet} ft." if walked else f"{feet} ft. in a straight line"
    if speed is None:
        return f"{head} ({cost})."
    moved = int(char.get(MOVED_KEY, 0))
    # With a Dash, its Speed more (movement_ft).
    total = speed + dashes(char) * (walking_speed_ft(char) or speed)
    speed_name = mode.rule_name
    of = f"its {total} ft. with its {_dashes_text(char)}" if dashes(char) else ""
    if moved < total:
        left = f"{total - moved} of {total} ft. left this turn"
        if of:
            left += f" ({_dashes_text(char)})"
    elif moved == total:
        left = (
            f"all of {of} used" if of else f"all of its {speed} ft. {speed_name} used"
        )
    else:
        left = f"{moved - total} ft. past {of or f'its {speed} ft. {speed_name}'}"
    return f"{head} ({cost}; {left})."


def forced_move_line(
    char: dict,
    start: Cell | None,
    to: Cell,
    feet: int,
    kind: MoveKind,
    settings: ArenaSettings,
    pulled: bool = False,
) -> str:
    """The encounter log's line for a move that isn't char's own (step 17),
    `feet` the straight distance: "Kivi teleports from A7 to D7 (15 ft.;
    no movement spent)." or "Goblin is pushed from C4 to C5 (5 ft.; no
    movement spent)." for a push ("is pulled" for a pull, step 21)."""
    shape = settings.distance_rule.shape
    where = f"from {shape.cell_name(start) if start else '?'} to {shape.cell_name(to)}"
    if kind is MoveKind.TELEPORT:
        verb = "teleports"
    elif kind is MoveKind.DRAG:
        verb = "is dragged"
    else:
        verb = "is pulled" if pulled else "is pushed"
    return f"{char['name']} {verb} {where} ({feet} ft.; no movement spent)."
