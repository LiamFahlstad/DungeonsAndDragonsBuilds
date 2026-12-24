"""Moves on the battle map without the combat window (combat/fight/moves.py;
Notes/active/combat-ui-refactor-plan.md R46): a push, a Grappled creature dragged
along, a grapple pulled past its range and a kept area walked into, logged
through a RecordingLogger, with the turn-column buttons left in the Step's
result for the window.

Expected values are the 2024 rules: the Rules Glossary's Grappled
("Movable"), Grappling (its range) and the Push mastery ("if it is Large or
smaller"), on a map of 5-foot cells whose columns are lettered from A and
rows numbered from 1 (24 x 16 cells unless painted otherwise)."""

from combat.arena.areas import AreaOfEffect
from combat.arena.arena import POSITION_KEY
from combat.arena.geometry import Cell
from combat.arena.grapples import GRAPPLER_KEY
from combat.arena.lasting import ACTIVE_SPELLS_KEY, AREA_KEY, AreaName, area_record
from combat.arena.movement import MOVED_KEY
from combat.turns import Phase
from combat.fight.asker import ScriptedAsker
from combat.fight.fight import Fight
from combat.fight.logger import RecordingLogger
from combat.fight.moves import MoveKind, move_combatant, push_targets
from combat.fight.step import AreaEntered, StatusLine, Step
from rules.creatures import CreatureSize
from combat_effects.area import AreaTiming, CombatAreaShape
from combat_effects.combat_effect import CombatPush


def _creature(name: str, cell: Cell, *conditions: str, **keys) -> dict:
    """A Medium creature with a Speed of 30 ft. standing at `cell`."""
    return {
        "name": name,
        "hp": 10,
        "max_hp": 10,
        "temp_hp": 0,
        "conditions": list(conditions),
        "speed": 30,
        POSITION_KEY: cell.to_list(),
        **keys,
    }


def _grappled_by(grappler: dict, cell: Cell) -> dict:
    """A Medium Goblin at `cell`, Grappled by `grappler`."""
    return _creature("Goblin", cell, "Grappled", **{GRAPPLER_KEY: grappler["name"]})


def _step(*chars: dict) -> Step:
    """A fight of chars on the first one's turn, the map in use."""
    fight = Fight(
        characters=list(chars), initiative_order=list(chars), phase=Phase.COMBAT
    )
    fight.arena_settings.in_use = True
    return Step(fight, RecordingLogger(), ScriptedAsker())


def _logged(step: Step) -> list[str]:
    assert isinstance(step.logger, RecordingLogger)
    return step.logger.texts


def _at(char: dict) -> Cell:
    return Cell.of(char[POSITION_KEY])


def test_a_push_stops_at_the_maps_edge():
    """A 15-foot push from W6 toward the east edge: the Goblin at W6 has
    one cell, X6 (the 24th column), before the edge, so it goes 5 ft. and
    says what stopped it."""
    edmund = _creature("Edmund", Cell(21, 5))
    goblin = _creature("Goblin", Cell(22, 5))
    step = _step(edmund, goblin)

    lines = push_targets(step, edmund, CombatPush(15), [goblin], "Shove")

    assert _at(goblin) == Cell(23, 5)
    assert lines == [
        "Goblin is pushed from W6 to X6 (5 ft.; no movement spent).",
        "Goblin stops after 5 of 15 ft.: the map's edge.",
    ]
    assert _logged(step) == lines
    assert MOVED_KEY not in goblin, "a push spends none of its movement"


def test_a_creature_too_big_for_the_push_stays():
    """The Push mastery moves a creature "if it is Large or smaller": a
    Huge Tiger stays where it is."""
    edmund = _creature("Edmund", Cell(5, 5))
    tiger = _creature("Tiger", Cell(6, 5), size=CreatureSize.HUGE)
    step = _step(edmund, tiger)
    push = CombatPush(10, up_to=True, largest=CreatureSize.LARGE)

    lines = push_targets(step, edmund, push, [tiger], "Push")

    assert _at(tiger) == Cell(6, 5)
    assert lines == ["Tiger isn't moved by Push: only Large or smaller is."]
    assert _logged(step) == lines


def test_a_walk_drags_the_grappled_creature_at_double_cost():
    """Grappled, Movable: the grappler "can drag or carry you when it moves,
    but every foot of movement costs it 1 extra foot unless you are Tiny or
    two or more sizes smaller". Edmund walks 15 ft. south from F6 to F9 with
    a Medium Goblin beside him: it goes the same way to G9, spending none of
    its own movement, and his walk costs 15 + 15 = 30 ft."""
    edmund = _creature("Edmund", Cell(5, 5))
    goblin = _grappled_by(edmund, Cell(6, 5))
    step = _step(edmund, goblin)

    move_combatant(step, edmund, Cell(5, 8))

    assert _at(edmund) == Cell(5, 8) and _at(goblin) == Cell(6, 8)
    assert edmund[MOVED_KEY] == 30
    assert MOVED_KEY not in goblin
    assert "Grappled" in goblin["conditions"], "still within his 5 ft. reach"
    assert _logged(step) == [
        "Edmund moves from F6 to F9 (30 ft.; all of its 30 ft. Speed used).",
        "Goblin is dragged from G6 to G9 (15 ft.; no movement spent).",
    ]
    assert step.result.status == [
        StatusLine(
            "Goblin is dragged from G6 to G9 (15 ft.; no movement spent). Edmund"
            " drags Goblin: each foot of the walk costs 1 extra foot."
        )
    ]
    assert step.result.views


def test_a_grapple_ends_once_its_two_are_past_its_range():
    """Grappling: the grapple ends "if the distance between the Grappled
    target and the grappler exceeds the grapple's range" (Edmund's reach, 5
    ft.). Edmund teleports 20 ft. west from F6 to B6, 25 ft. from the
    Goblin at G6, which isn't dragged: a teleport isn't a walk."""
    edmund = _creature("Edmund", Cell(5, 5))
    goblin = _grappled_by(edmund, Cell(6, 5))
    step = _step(edmund, goblin)

    move_combatant(step, edmund, Cell(1, 5), MoveKind.TELEPORT)

    assert _at(goblin) == Cell(6, 5)
    assert "Grappled" not in goblin["conditions"]
    ended = "Edmund's grapple on Goblin ends: 25 ft. apart, past its 5 ft. range."
    assert _logged(step) == [
        "Edmund teleports from F6 to B6 (20 ft.; no movement spent).",
        "Goblin loses Grappled from Edmund",
        ended,
    ]
    assert step.result.status == [
        StatusLine(
            f"Edmund teleports from F6 to B6 (20 ft.; no movement spent). {ended}"
        )
    ]
    assert any(c is goblin for c in step.result.changed), "its card loses it"


def test_walking_into_a_kept_area_offers_its_button():
    """A creature walking into an area that stays on the map is a GM-only
    line, and the window is told who entered which area, so it offers the
    area's button when its rules act then (Moonbeam on a creature that
    "enters the Cylinder's area")."""
    goblin = _creature("Goblin", Cell(10, 5))
    clover = _creature("Clover", Cell(1, 1))
    step = _step(goblin, clover)
    moonbeam = AreaOfEffect(CombatAreaShape.CYLINDER, 5)
    record = area_record(moonbeam, clover, Cell(10, 8), step.fight.arena_settings)
    clover[ACTIVE_SPELLS_KEY] = [
        {"name": "Moonbeam", "applied": [], "concentration": True, AREA_KEY: record}
    ]

    move_combatant(step, goblin, Cell(10, 8))

    entered = "Goblin enters Clover's Moonbeam."
    assert _logged(step) == [
        "Goblin moves from K6 to K9 (15 ft.; 15 of 30 ft. left this turn).",
        entered,
    ]
    assert isinstance(step.logger, RecordingLogger)
    assert not any(line.public for line in step.logger.lines), "the GM's only"
    assert step.result.prompts == [
        AreaEntered("Goblin", AreaName("Clover", "Moonbeam"), AreaTiming.ENTERS)
    ]
    assert step.result.status == [StatusLine(entered)]
