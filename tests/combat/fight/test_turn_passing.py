"""Passing a turn without the combat window (combat/fight/turn_passing.py),
logged through a RecordingLogger.

Expected values come from the 2024 rules: the combatants take their turns
in Initiative order, and a round ends once everyone has had one, so the
turn after the last is the first one of the next round. "Once you take a
Reaction, you can't take another one until the start of your next turn"
(Reaction), so a creature's actions come back as its own turn starts and
no one else's do. A creature at 0 Hit Points that makes no Death Saving
Throws is dead; with the GM's "skip dead" setting on, Next passes over a
turn where everyone is dead, at most once round the order. Moonbeam's
save comes "when it enters the spell's area or ends its turn there", and
Web's "the first time a creature enters the webs on a turn or starts its
turn there". Spirit Guardians acts on an enemy that "ends its turn" in
its Emanation, and Ensnaring Strike's target "takes 1d6 Piercing damage
at the start of each of its turns": a turn ends before the next one
starts, so the ending turn's button comes first."""

from combat.arena.areas import AreaOfEffect, AreaShape
from combat.arena.arena import POSITION_KEY, ArenaSettings
from combat.arena.geometry import Cell
from combat.arena.lasting import (
    ACTIVE_SPELLS_KEY,
    AREA_KEY,
    AreaPrompt,
    area_key,
    area_record,
)
from combat.fight.asker import ScriptedAsker
from combat.fight.fight import Fight
from combat.fight.logger import RecordingLogger
from combat.fight.picker.spell_rows import spell_named
from combat.fight.step import Step, StepResult
from combat.lasting_effects.firings import Firing
from combat.fight.turn_passing import log_turn_start, next_turn, pass_turn
from combat.lasting_effects.active_effects import give_modifiers, note_origin
from combat.turns import Phase
from combat_effects.area import AreaTiming
from combat_effects.modifiers import AtTurnEnd, AtTurnStart
from content.spells.spell_factory import SpellFactory
from rules.creatures import CreatureSize

SKIPPED = "'s turn is skipped: everyone in it is dead"


def _creature(name: str, col: int = 0, row: int = 0, *, hp: int = 7) -> dict:
    return {
        "name": name,
        "size": CreatureSize.MEDIUM,
        "hp": hp,
        "max_hp": 7,
        "conditions": [],
        POSITION_KEY: [col, row],
    }


def _step(*order: dict, turn: int = 0, round_number: int = 1, **kwargs) -> Step:
    fight = Fight(
        characters=list(order),
        initiative_order=list(order),
        current_turn_idx=turn,
        round_number=round_number,
        phase=Phase.COMBAT,
    )
    logger = kwargs.pop("logger", RecordingLogger())
    return Step(fight, logger, ScriptedAsker(), **kwargs)


def _lines(step: Step) -> list[str]:
    logger = step.logger
    assert isinstance(logger, RecordingLogger)
    return logger.texts


def _keeps(caster: dict, spell: str, area: AreaOfEffect, aim: Cell) -> str:
    """caster keeps `spell` as an area aimed at `aim`, with the rules the
    spell's class gives it; its key."""
    found = spell_named(spell)
    assert found is not None, spell
    record = area_record(area, caster, aim, ArenaSettings(), rules=found.combat_area)
    entry = {"name": spell, "concentration": True, AREA_KEY: record}
    caster.setdefault(ACTIVE_SPELLS_KEY, []).append(entry)
    return area_key(entry)


def _with_spells_badge(char: dict, spell: str, caster: str) -> dict:
    """char wears the badge of `spell`'s own name, with the turn trigger the
    spell gives it."""
    (trigger,) = [
        modifier
        for effect in SpellFactory.create(spell).combat_effects() or []
        for condition in effect.conditions
        if condition.name == spell
        for modifier in condition.modifiers
        if isinstance(modifier, (AtTurnStart, AtTurnEnd))
    ]
    char["conditions"].append(spell)
    give_modifiers(char, spell, (trigger,))
    note_origin(char, spell, source=spell, caster=caster)
    return char


# ---------------------------------------------------------------------------
# One pass


def test_the_turn_after_the_last_starts_the_next_round_with_its_line():
    hanna, goblin = _creature("Hanna"), _creature("Goblin")
    step = _step(hanna, goblin, turn=1)
    pass_turn(step, monsters_roll=False)
    assert (step.fight.round_number, step.fight.current_turn_group()) == (2, [hanna])
    logger = step.logger
    assert isinstance(logger, RecordingLogger)
    assert [(line.text, line.note_turn) for line in logger.lines] == [
        ("--- Round 2 ---", False)
    ], "a round's line isn't anyone's turn's"


def test_a_turn_within_the_round_has_no_round_line():
    hanna, goblin = _creature("Hanna"), _creature("Goblin")
    step = _step(hanna, goblin)
    pass_turn(step, monsters_roll=False)
    assert (step.fight.round_number, step.fight.current_turn_group()) == (1, [goblin])
    assert _lines(step) == []


def test_only_the_creature_whose_turn_starts_gets_its_actions_back():
    hanna, goblin = _creature("Hanna"), _creature("Goblin")
    hanna["action_uses"] = {"Reaction": 1}
    goblin["action_uses"] = {"Action": 1, "Reaction": 1}
    step = _step(hanna, goblin)
    pass_turn(step, monsters_roll=False)
    assert goblin["action_uses"] == {}
    assert hanna["action_uses"] == {"Reaction": 1}, "until Hanna's own turn"
    assert step.result.changed == [goblin], "its card is redrawn"


def test_each_creature_of_a_group_is_shown_before_the_next_ones_turn_starts():
    """A group's turn starts for each member in turn: the first one's card
    is drawn (its actions back) while the second still has its own spent."""
    hanna = _creature("Hanna")
    first, second = _creature("Goblin 1"), _creature("Goblin 2")
    for goblin in (first, second):
        goblin["initiative_group"] = "Goblins"
        goblin["action_uses"] = {"Action": 1}
    shown: list[tuple[list[str], dict]] = []

    def shows(result: StepResult) -> str:
        if result.changed:
            names = [c["name"] for c in result.changed]
            shown.append((names, dict(second["action_uses"])))
        return ""

    step = _step(hanna, first, second, shows=shows)
    pass_turn(step, monsters_roll=False)
    assert shown == [(["Goblin 1"], {"Action": 1}), (["Goblin 2"], {})]


def test_the_ending_turns_triggers_come_before_the_starting_ones():
    """Obmar, a player Cleric, has Spirit Guardians on the Tiger and
    Ensnaring Strike on the Goblin, whose turn comes after the Tiger's."""
    obmar = _creature("Obmar")
    obmar["_is_player"] = True
    tiger = _with_spells_badge(_creature("Tiger"), "Spirit Guardians", "Obmar")
    goblin = _with_spells_badge(_creature("Goblin"), "Ensnaring Strike", "Obmar")
    step = _step(tiger, goblin, obmar)
    pass_turn(step, monsters_roll=False)
    prompts = step.result.turn_prompts
    firings = [(p.badge, p.target) for p in prompts if isinstance(p, Firing)]
    assert firings == [("Spirit Guardians", tiger), ("Ensnaring Strike", goblin)]
    assert len(prompts) == len(firings), "no kept area's button"


# ---------------------------------------------------------------------------
# Next


def test_next_logs_whose_turn_it_is_for_the_gm():
    hanna, goblin = _creature("Hanna"), _creature("Goblin")
    step = _step(hanna, goblin)
    next_turn(step, monsters_roll=False, skip_dead=True)
    logger = step.logger
    assert isinstance(logger, RecordingLogger)
    assert [(line.text, line.public) for line in logger.lines] == [
        ("It's Goblin's turn", False)
    ]


def test_next_passes_over_a_turn_where_everyone_is_dead():
    hanna, corpse, goblin = (
        _creature("Hanna"),
        _creature("Corpse", hp=0),
        _creature("Goblin"),
    )
    step = _step(hanna, corpse, goblin)
    next_turn(step, monsters_roll=False, skip_dead=True)
    assert step.fight.current_turn_group() == [goblin]
    assert _lines(step) == [f"Corpse{SKIPPED}", "It's Goblin's turn"]
    logger = step.logger
    assert isinstance(logger, RecordingLogger)
    assert not any(line.public for line in logger.lines), "GM-only lines"


def test_next_stops_at_a_dead_turn_without_skip_dead():
    hanna, corpse, goblin = (
        _creature("Hanna"),
        _creature("Corpse", hp=0),
        _creature("Goblin"),
    )
    step = _step(hanna, corpse, goblin)
    next_turn(step, monsters_roll=False, skip_dead=False)
    assert step.fight.current_turn_group() == [corpse]
    assert _lines(step) == ["It's Corpse's turn"]


def test_a_dying_player_still_has_a_turn():
    """Someone dying makes Death Saving Throws on their turn, so it isn't
    passed over."""
    hanna, edmund = _creature("Hanna"), _creature("Edmund", hp=0)
    edmund["_is_player"] = True
    step = _step(hanna, edmund)
    next_turn(step, monsters_roll=False, skip_dead=True)
    assert step.fight.current_turn_group() == [edmund]


def test_a_fight_where_everyone_is_dead_is_passed_once_round():
    """Each pass's lines, then its skipped line, the new round's line in its
    pass, and last whose turn it is."""
    first, second = _creature("Corpse 1", hp=0), _creature("Corpse 2", hp=0)
    step = _step(first, second)
    next_turn(step, monsters_roll=False, skip_dead=True)
    assert (step.fight.round_number, step.fight.current_turn_group()) == (2, [first])
    assert _lines(step) == [
        f"Corpse 2{SKIPPED}",
        "--- Round 2 ---",
        f"Corpse 1{SKIPPED}",
        "It's Corpse 1's turn",
    ]


def test_the_kept_areas_of_every_pass_are_offered_in_order():
    """The Goblin ends its turn in Moonbeam, the Corpse's turn is passed
    over, and the Orc starts its own in Web: both buttons, in order, with
    each line after the pass it came in."""
    goblin = _creature("Goblin", 8, 8)
    corpse = _creature("Corpse", 0, 14, hp=0)
    orc = _creature("Orc", 20, 8)
    clover, sage = _creature("Clover", 2, 2), _creature("Sage", 14, 2)
    moonbeam = _keeps(
        clover, "Moonbeam", AreaOfEffect(AreaShape.CYLINDER, 5), Cell(8, 8)
    )
    web = _keeps(sage, "Web", AreaOfEffect(AreaShape.CUBE, 20), Cell(20, 8))
    step = _step(goblin, corpse, orc, clover, sage)
    next_turn(step, monsters_roll=False, skip_dead=True)
    assert step.result.turn_prompts == [
        AreaPrompt(clover, goblin, "Moonbeam", moonbeam, AreaTiming.ENDS),
        AreaPrompt(sage, orc, "Web", web, AreaTiming.STARTS),
    ]
    assert _lines(step) == [
        "Goblin ends its turn in Clover's Moonbeam.",
        f"Corpse{SKIPPED}",
        "Orc starts its turn in Sage's Web.",
        "It's Orc's turn",
    ]


# ---------------------------------------------------------------------------
# The turn's line


def test_a_group_turn_is_named_by_its_group():
    first, second = _creature("Goblin 1"), _creature("Goblin 2")
    for goblin in (first, second):
        goblin["initiative_group"] = "Goblins"
    step = _step(first, second)
    log_turn_start(step)
    log_turn_start(step, back=True)
    assert _lines(step) == ["It's Goblins's turn", "Back to Goblins's turn"]


def test_no_turn_line_outside_the_fight():
    step = _step(_creature("Hanna"))
    step.fight.phase = Phase.INITIATIVE
    log_turn_start(step)
    assert _lines(step) == []
