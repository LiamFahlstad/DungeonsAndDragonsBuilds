"""What the badges in the fight do by themselves as a turn starts or ends,
without the combat window (combat/fight/turn_triggers.py's turn_triggers),
logged through a RecordingLogger.

Expected values come from the two spells' text. Heroism: "the creature ...
gains Temporary Hit Points equal to your spellcasting ability modifier at
the start of each of its turns": Edmund, a Paladin with Charisma 14, gives
2. Spirit Guardians: a creature that "ends its turn there" (in the
Emanation) makes a Wisdom saving throw. Only the GM knows where a creature
is, so that one is a button for the GM, unless the spell's area is kept
on the battle map, whose own button comes when the creature is in it. A
dead creature gets nothing. Dice a player rolls are rolled at the table, so
they are a button too; a monster's are rolled here only with the setting
monsters_roll_turn_dice on."""

import random
from dataclasses import replace

import pytest

from builds.characters.y2024_paladin_devotion_edmund import (
    Y2024PaladinDevotionEdmundCharacterBuilder as Edmund,
)
from combat.arena.arena import POSITION_KEY
from combat.arena.lasting import ACTIVE_SPELLS_KEY, AREA_KEY
from combat.fight import turn_triggers as turn_triggers_module
from combat.fight.asker import ScriptedAsker
from combat.fight.fight import Fight
from combat.fight.logger import RecordingLogger
from combat.fight.monster_actions import DamageRoll
from combat.fight.new_combatant import combatant_from_character
from combat.fight.step import Step, StepResult
from combat.fight.turn_triggers import turn_triggers
from combat.lasting_effects.active_effects import give_modifiers, note_origin
from combat.turns import Phase
from combat_effects.modifiers import AtTurnEnd, AtTurnStart
from content.spells.spell_factory import SpellFactory


def _spells_trigger(spell: str):
    """The turn trigger the badge of `spell`'s own name holds, as the spell
    gives it."""
    (trigger,) = [
        modifier
        for effect in SpellFactory.create(spell).combat_effects() or []
        for condition in effect.conditions
        if condition.name == spell
        for modifier in condition.modifiers
        if isinstance(modifier, (AtTurnStart, AtTurnEnd))
    ]
    return trigger


HEROISM = _spells_trigger("Heroism")
GUARDIANS = _spells_trigger("Spirit Guardians")


def _with_badge(char: dict, badge: str, trigger, caster: str) -> dict:
    char.setdefault("conditions", []).append(badge)
    give_modifiers(char, badge, (trigger,))
    note_origin(char, badge, source=badge, caster=caster)
    return char


def _monster(name: str, **keys) -> dict:
    return {"name": name, "hp": 20, "max_hp": 20, "conditions": [], **keys}


def _edmund_with_heroism() -> dict:
    edmund = combatant_from_character(Edmund().build())
    return _with_badge(edmund, "Heroism", HEROISM, "Edmund")


def _step(*chars: dict, logger: RecordingLogger | None = None, shows=None) -> Step:
    """A fight of chars in that order, on the first one's turn of round 1."""
    fight = Fight(
        characters=list(chars), initiative_order=list(chars), phase=Phase.COMBAT
    )
    return Step(fight, logger or RecordingLogger(), ScriptedAsker(), shows=shows)


def test_heroism_gives_its_temp_hp_as_its_bearers_turn_starts():
    edmund = _edmund_with_heroism()
    logger = RecordingLogger()
    step = _step(edmund, _monster("Tiger"), logger=logger)
    turn_triggers(step, [edmund], AtTurnStart, monsters_roll=False)
    assert edmund["temp_hp"] == 2
    assert step.result.turn_notes == ["Heroism: 2 temp HP for Edmund"]
    assert step.result.turn_prompts == []
    assert [line.text for line in logger.lines] == [
        "Edmund gains 2 temp HP from Edmund"
    ]
    assert any(c is edmund for c in step.result.changed)


def test_heroism_gives_nothing_as_a_turn_ends_or_on_anothers_turn():
    edmund = _edmund_with_heroism()
    tiger = _monster("Tiger")
    step = _step(edmund, tiger)
    turn_triggers(step, [edmund], AtTurnEnd, monsters_roll=True)
    turn_triggers(step, [tiger], AtTurnStart, monsters_roll=True)
    assert edmund.get("temp_hp", 0) == 0
    assert step.result.turn_notes == []
    assert step.result.turn_prompts == []


def _guardians_fight() -> tuple[dict, dict, Step]:
    """Obmar, a player Cleric, has Spirit Guardians on the Tiger."""
    obmar = _monster("Obmar", _is_player=True)
    tiger = _with_badge(_monster("Tiger"), "Spirit Guardians", GUARDIANS, "Obmar")
    return obmar, tiger, _step(tiger, obmar)


def test_spirit_guardians_is_a_button_as_an_enemy_ends_its_turn():
    _, tiger, step = _guardians_fight()
    logger = step.logger
    assert isinstance(logger, RecordingLogger)
    turn_triggers(step, [tiger], AtTurnEnd, monsters_roll=True)
    (firing,) = step.result.turn_prompts
    assert (firing.badge, firing.target) == ("Spirit Guardians", tiger)
    assert step.result.turn_notes == []
    assert logger.lines == []


def test_a_dead_creature_gets_no_trigger():
    _, tiger, step = _guardians_fight()
    tiger["hp"] = 0  # a monster at 0 Hit Points is dead
    turn_triggers(step, [tiger], AtTurnEnd, monsters_roll=True)
    assert step.result.turn_prompts == []


def _keep_area(obmar: dict, tiger: dict, step: Step):
    """Obmar's Spirit Guardians kept as an area on the map in use, with the
    Tiger on the map."""
    obmar[ACTIVE_SPELLS_KEY] = [{"name": "Spirit Guardians", AREA_KEY: {"pick": None}}]
    tiger[POSITION_KEY] = [3, 3]
    step.fight.arena_settings.in_use = True


def test_a_kept_area_on_the_map_answers_its_badges_trigger():
    obmar, tiger, step = _guardians_fight()
    _keep_area(obmar, tiger, step)
    turn_triggers(step, [tiger], AtTurnEnd, monsters_roll=True)
    assert step.result.turn_prompts == []


@pytest.mark.parametrize("missing", ["map in use", "on the map", "kept area"])
def test_without_the_map_its_area_or_the_creature_on_it_the_gm_is_asked(missing):
    obmar, tiger, step = _guardians_fight()
    _keep_area(obmar, tiger, step)
    if missing == "map in use":
        step.fight.arena_settings.in_use = False
    elif missing == "on the map":
        del tiger[POSITION_KEY]
    else:
        obmar[ACTIVE_SPELLS_KEY] = [{"name": "Spirit Guardians"}]
    turn_triggers(step, [tiger], AtTurnEnd, monsters_roll=True)
    assert len(step.result.turn_prompts) == 1


def _heroism_in_dice(monkeypatch, dice: str):
    """Heroism's Temporary Hit Points as `dice` instead of a number."""
    real = turn_triggers_module.trigger_option

    def with_dice(caster, source, effect):
        option = real(caster, source, effect)
        assert option is not None
        return replace(option, rolls=(DamageRoll(dice, None),))

    monkeypatch.setattr(turn_triggers_module, "trigger_option", with_dice)


def test_a_monsters_dice_are_rolled_with_monsters_rolling(monkeypatch):
    mage = _monster("Mage")
    cultist = _with_badge(_monster("Cultist"), "Heroism", HEROISM, "Mage")
    _heroism_in_dice(monkeypatch, "1d4")
    monkeypatch.setattr(random, "randint", lambda low, high: 3)
    step = _step(cultist, mage)
    turn_triggers(step, [cultist], AtTurnStart, monsters_roll=True)
    assert cultist["temp_hp"] == 3
    assert step.result.turn_notes == ["Heroism: 3 temp HP for Cultist"]
    assert step.result.turn_prompts == []


def _no_roll(low: int, high: int) -> int:
    pytest.fail("nothing should be rolled")


@pytest.mark.parametrize("caster_is_player", [False, True])
def test_dice_rolled_at_the_table_are_a_button(monkeypatch, caster_is_player):
    """A monster's with the setting off, and a player's whatever it says."""
    caster = _monster("Caster", _is_player=caster_is_player)
    ally = _with_badge(_monster("Ally"), "Heroism", HEROISM, "Caster")
    _heroism_in_dice(monkeypatch, "1d4")
    monkeypatch.setattr(random, "randint", _no_roll)
    step = _step(ally, caster)
    turn_triggers(step, [ally], AtTurnStart, monsters_roll=caster_is_player)
    assert ally.get("temp_hp", 0) == 0
    assert step.result.turn_notes == []
    (firing,) = step.result.turn_prompts
    assert firing.target is ally


def test_each_grant_is_shown_before_the_next_is_logged():
    """Two Heroism bearers in one turn: each one's temp HP is shown (its
    card redrawn) before the next is given, and their lines keep the order."""
    first = _edmund_with_heroism()
    second = _with_badge(
        combatant_from_character(Edmund().build()), "Heroism", HEROISM, "Edmund"
    )
    second["name"] = "Edmund's twin"
    logger = RecordingLogger()
    shown: list[tuple[int, list[str], list[str]]] = []

    def shows(result: StepResult) -> str:
        changed = [c["name"] for c in result.changed]
        shown.append((len(logger.lines), changed, list(result.turn_notes)))
        return ""

    step = _step(first, second, logger=logger, shows=shows)
    turn_triggers(step, [first, second], AtTurnStart, monsters_roll=False)
    assert [count for count, _, _ in shown] == [1, 2]
    assert shown[0][1] == ["Edmund"]
    assert "Edmund's twin" in shown[1][1]
    notes = [note for _, _, notes in shown for note in notes]
    notes += step.result.turn_notes
    assert notes == [
        "Heroism: 2 temp HP for Edmund",
        "Heroism: 2 temp HP for Edmund's twin",
    ]
