"""What the kept areas on the map remind the GM of as a turn passes,
without the combat window (combat/fight/area_reminders.py), logged
through a RecordingLogger.

Expected values come from the spells' text. Moonbeam: a creature makes
its save "when it enters the spell's area or ends its turn there", and
"only once per turn". Web: "The first time a creature enters the webs on
a turn or starts its turn there". Wall of Fire's chosen side "deals 5d8
Fire damage to each creature that ends its turn within 10 feet of that
side". Where a creature is, the map knows, so whoever starts or ends its
turn in an area gets a GM-only log line, and a button when the area acts
then. A hazard painted under a creature as its turn starts is a line for
the turn column. A dead creature gets nothing."""

from combat.arena.areas import AreaOfEffect, AreaShape, side_of
from combat.arena.arena import POSITION_KEY, ArenaSettings
from combat.arena.geometry import Cell
from combat.arena.lasting import (
    ACTIVE_SPELLS_KEY,
    AREA_KEY,
    AreaPrompt,
    area_key,
    area_record,
)
from combat.arena.terrain import MapObject, Spot
from combat.fight.area_reminders import area_prompt, remind_lasting_areas
from combat.fight.asker import ScriptedAsker
from combat.fight.fight import Fight
from combat.fight.logger import RecordingLogger
from combat.fight.picker.spell_rows import spell_named
from combat.fight.step import Step
from combat.turns import Phase
from combat_effects.area import AreaTiming
from rules.creatures import CreatureSize

MOONBEAM = AreaOfEffect(AreaShape.CYLINDER, 5)
WEB = AreaOfEffect(AreaShape.CUBE, 20)
WALL_OF_FIRE = AreaOfEffect(AreaShape.WALL, 60, 1)


def _creature(name: str, col: int, row: int) -> dict:
    return {
        "name": name,
        "size": CreatureSize.MEDIUM,
        "hp": 7,
        "max_hp": 7,
        "conditions": [],
        POSITION_KEY: [col, row],
    }


def _keeps(caster: dict, spell: str, area: AreaOfEffect, aim: Cell, **more) -> str:
    """caster keeps `spell` as an area aimed at `aim`, with the rules the
    spell's class gives it; its key."""
    found = spell_named(spell)
    assert found is not None, spell
    record = area_record(
        area, caster, aim, ArenaSettings(), rules=found.combat_area, **more
    )
    entry = {"name": spell, "concentration": True, AREA_KEY: record}
    caster.setdefault(ACTIVE_SPELLS_KEY, []).append(entry)
    return area_key(entry)


def _step(*chars: dict, phase: Phase = Phase.COMBAT) -> Step:
    fight = Fight(characters=list(chars), initiative_order=list(chars), phase=phase)
    return Step(fight, RecordingLogger(), ScriptedAsker())


def _lines(step: Step) -> list[str]:
    logger = step.logger
    assert isinstance(logger, RecordingLogger)
    assert all(not line.public for line in logger.lines), "GM-only lines"
    return logger.texts


def _moonbeam_on_goblin() -> tuple[dict, dict, str, Step]:
    """Clover keeps Moonbeam on the Goblin's cell."""
    clover, goblin = _creature("Clover", 2, 2), _creature("Goblin", 8, 8)
    key = _keeps(clover, "Moonbeam", MOONBEAM, Cell(8, 8))
    return clover, goblin, key, _step(clover, goblin)


def test_moonbeam_is_a_button_as_a_creature_ends_its_turn_in_it():
    clover, goblin, key, step = _moonbeam_on_goblin()
    remind_lasting_areas(step, [clover], [goblin], offered=[])
    assert step.result.turn_prompts == [
        AreaPrompt(clover, goblin, "Moonbeam", key, AreaTiming.ENDS)
    ]
    assert _lines(step) == ["Goblin ends its turn in Clover's Moonbeam."]
    assert step.result.turn_notes == []


def test_moonbeam_is_only_a_line_as_a_creature_starts_its_turn_in_it():
    _, goblin, _, step = _moonbeam_on_goblin()
    remind_lasting_areas(step, [goblin], [], offered=[])
    assert step.result.turn_prompts == []
    assert _lines(step) == ["Goblin starts its turn in Clover's Moonbeam."]


def test_web_is_a_button_as_a_creature_starts_its_turn_in_it():
    clover, goblin = _creature("Clover", 2, 2), _creature("Goblin", 8, 8)
    key = _keeps(clover, "Web", WEB, Cell(8, 8))
    step = _step(clover, goblin)
    remind_lasting_areas(step, [goblin], [], offered=[])
    assert step.result.turn_prompts == [
        AreaPrompt(clover, goblin, "Web", key, AreaTiming.STARTS)
    ]


def test_an_area_acts_on_a_creature_once_per_turn():
    clover, goblin, key, step = _moonbeam_on_goblin()
    entered = AreaPrompt(clover, goblin, "Moonbeam", key, AreaTiming.ENTERS)
    remind_lasting_areas(step, [clover], [goblin], offered=[entered])
    assert step.result.turn_prompts == [], "it saved on entering"
    assert _lines(step) == ["Goblin ends its turn in Clover's Moonbeam."]


def test_a_dead_creature_gets_nothing():
    clover, goblin, _, step = _moonbeam_on_goblin()
    goblin["hp"] = 0  # a monster at 0 Hit Points is dead
    remind_lasting_areas(step, [goblin], [goblin], offered=[])
    assert step.result.turn_prompts == []
    assert _lines(step) == []


def test_nothing_before_the_fight_starts():
    clover, goblin = _creature("Clover", 2, 2), _creature("Goblin", 8, 8)
    _keeps(clover, "Moonbeam", MOONBEAM, Cell(8, 8))
    step = _step(clover, goblin, phase=Phase.INITIATIVE)
    remind_lasting_areas(step, [goblin], [goblin], offered=[])
    assert step.result.turn_prompts == [] and _lines(step) == []


def test_a_hazard_is_a_note_as_a_turn_starts_on_it():
    goblin = _creature("Goblin", 6, 2)
    step = _step(goblin)
    campfire = Spot(thing=MapObject("Campfire", hazard=True))
    step.fight.arena_settings.terrain.put(Cell(6, 2), campfire)
    remind_lasting_areas(step, [], [goblin], offered=[])
    assert step.result.turn_notes == [], "not as a turn ends"
    remind_lasting_areas(step, [goblin], [], offered=[])
    assert step.result.turn_notes == ["Goblin starts its turn in Campfire at G3."]
    assert _lines(step) == ["Goblin starts its turn in Campfire at G3."]


def test_wall_of_fire_is_a_button_as_a_creature_ends_its_turn_by_its_side():
    clover, goblin = _creature("Clover", 0, 0), _creature("Goblin", 4, 6)
    aim, end = Cell(2, 5), Cell(8, 5)
    south = side_of(WALL_OF_FIRE, aim, end, Cell(4, 7), ArenaSettings())
    key = _keeps(
        clover,
        "Wall of Fire",
        WALL_OF_FIRE,
        aim,
        end=end,
        side=south,
        pick="Wall of Fire",
    )
    step = _step(clover, goblin)
    remind_lasting_areas(step, [clover], [goblin], offered=[])
    assert step.result.turn_prompts == [
        AreaPrompt(clover, goblin, "Wall of Fire", key, AreaTiming.ENDS, beside=True)
    ]
    assert _lines(step) == [
        "Goblin ends its turn by Clover's Wall of Fire's damaging side."
    ]


def test_an_area_acting_on_who_enters_it_acts_on_who_it_moves_onto():
    clover, goblin, key, step = _moonbeam_on_goblin()
    for when in (AreaTiming.ENTERS, AreaTiming.MOVED_ONTO):
        prompt = area_prompt(step.fight, key, goblin, when, [])
        assert prompt == AreaPrompt(clover, goblin, "Moonbeam", key, when)
    assert area_prompt(step.fight, key, goblin, AreaTiming.STARTS, []) is None


def test_no_button_for_the_dead_or_before_the_fight_starts():
    _, goblin, key, step = _moonbeam_on_goblin()
    goblin["hp"] = 0  # a monster at 0 Hit Points is dead
    assert area_prompt(step.fight, key, goblin, AreaTiming.ENTERS, []) is None
    goblin["hp"] = 7
    step.fight.phase = Phase.INITIATIVE
    assert area_prompt(step.fight, key, goblin, AreaTiming.ENTERS, []) is None
