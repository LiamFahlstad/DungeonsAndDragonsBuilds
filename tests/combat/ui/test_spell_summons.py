"""A spell's summons in the combat window (combat/ui/summons_mixin.py's
_summon_from_spell, combat/fight/summoning.py's SpellSummoner): casting a
spell whose Spell.summons returns specs summons its creature at the level
it's cast at, logged with a "spell:<name>" source and the slot, so Undo
takes it back and reopening the fight builds it again. No spell overrides
summons() yet, so these tests give Find Familiar a stand-in spec."""

import dataclasses
import json
from functools import cache

import pytest
from PyQt6.QtWidgets import QDialog, QMenu, QMessageBox

from combat.arena.reach import reach_ft
from combat.encounters.scenario import CombatScenario
from combat.fight.picked import picked_effect
from combat.fight.picker.spell_rows import spell_option
from combat.fight.encounter_log import prepare_log, scenario_log_path
from combat.fight.summoning import (
    CHOICE_KEY,
    SLOT_KEY,
    SOURCE_KEY,
    SPEC_KEY,
    SUMMON_OF_KEY,
)
from combat.logged_actions import Action
from combat.logs.player_log import is_round_key
from combat.ui import CombatAppQt
from content.monsters.cr_0.monsters import Owl
from content.monsters.cr_1.monsters import Tiger
from content.spells.spell_factory import ClassSpell, SpellFactory
from engine.character.character import Character
from engine.character.view import CharacterView
from engine.creatures.combatants import ExtendedCombatantData
from engine.spells.summons import SummonContext, SummonSpec
from rules.abilities import Ability
from rules.damage import DamageType
from rules.dice import Dice
from tests._builds import build
from tests._combat_ui import qapp

HANNA_BUILD = "Y2024_Ranger_Drakewarden_Hanna"
SPELL = "Find Familiar"
FAMILIAR = "Hanna's Test Familiar"
DEN = CombatScenario(name="den", title="Den", combatants=lambda: [Tiger()])


@pytest.fixture(autouse=True)
def no_modal_dialogs(monkeypatch):
    """A modal dialog would block the test forever; fail it instead."""

    def refuse(*args, **kwargs):
        raise AssertionError(f"unexpected modal dialog: {args[1:3]}")

    monkeypatch.setattr(QDialog, "exec", refuse)
    monkeypatch.setattr(QMessageBox, "warning", refuse)


def _give_find_familiar(monkeypatch, choices: list[str]) -> list[int | None]:
    """Find Familiar summons one Test Familiar (an Owl), with `choices`.
    Returns the slot levels Spell.summons and the spec's build were given,
    in order."""
    seen: list[int | None] = []

    def build_familiar(character: CharacterView, ctx: SummonContext):
        seen.append(ctx.slot_level)
        stat_block: ExtendedCombatantData = Owl()
        return stat_block

    spec = SummonSpec(
        name="Test Familiar",
        build=build_familiar,
        choices=lambda character: choices,
        choice_label="Form",
    )

    def summons(self, character: CharacterView, slot_level: int) -> list[SummonSpec]:
        seen.append(slot_level)
        return [spec]

    # monkeypatch.setattr puts the class's own summons() back when the test ends.
    monkeypatch.setattr(ClassSpell.named(SPELL), "summons", summons)
    return seen


@pytest.fixture
def find_familiar(monkeypatch) -> list[int | None]:
    return _give_find_familiar(monkeypatch, [])


@cache
def _sheet() -> Character:
    return build(HANNA_BUILD)


def _in_fight(tmp_path, sheet: Character | None = None) -> CombatAppQt:
    """`sheet`'s character (Hanna unless given; initiative 15) against a
    Tiger (10) in the Den, started."""
    qapp()
    if sheet is None:
        sheet = _sheet()
    logs = tmp_path / "combat_logs"
    prepare_log(scenario_log_path(logs, DEN.name), DEN, [sheet.character_name])
    ui = CombatAppQt(
        [],
        [sheet],
        combat_log_dir=logs,
        player_log_path=str(tmp_path / "player_logs" / "main_party.json"),
        scenarios=[DEN],
    )
    ui._build_window()
    ui._load_encounter(DEN, restart=False)
    for unit in ui._initiative_row_units():
        value = 15 if unit[0]["name"] == sheet.character_name else 10
        ui._initiative_inputs[id(unit[0])].setText(str(value))
    ui._start_combat()
    qapp().processEvents()
    return ui


def _char(ui, name: str) -> dict:
    return next(c for c in ui.characters if c["name"] == name)


def _names(ui) -> list[str]:
    return [c["name"] for c in ui.characters]


def _order(ui) -> list[str]:
    return [c["name"] for c in ui.initiative_order]


def _cast(ui, spell: str, slot_level: int, target: str = "Hanna"):
    """Hanna casts `spell` with a slot of `slot_level` on `target`."""
    ui._select_character(_char(ui, "Hanna"))
    ui._select_target_character(_char(ui, target))
    ui._apply_cast_spell(SpellFactory.create(spell), slot_level)


def _upcast_find_familiar(ui):
    """Hanna (who has level 1 slots only) gets one level 2 slot and casts
    Find Familiar with it."""
    _char(ui, "Hanna")["spell_slots"][2] = 1
    _cast(ui, SPELL, 2)


def _cast_in_the_dialog(ui, slot_level: int):
    """Hanna casts Find Familiar from the Use / Cast dialog with a slot of
    `slot_level`, nobody targeted."""
    hanna = _char(ui, "Hanna")
    ui._select_character(hanna)
    ui.target_characters = []
    option = spell_option(SpellFactory.create(SPELL), hanna)
    effect = picked_effect(option, ui._custom_save, owner=hanna)
    assert effect is not None
    ui._apply_custom_effect(dataclasses.replace(effect, slot_level=slot_level))


def _events(ui, action: Action) -> list[dict]:
    """The encounter log's `action` events, in order."""
    assert ui.log_file is not None
    data = json.loads(ui.log_file.read_text(encoding="utf-8"))
    keys = sorted((k for k in data if is_round_key(k)), key=lambda k: int(k[6:]))
    return [e for k in keys for e in data[k] if e.get("action") == action]


def test_casting_a_summon_spell_summons_its_creature_at_the_slot_level(
    tmp_path, find_familiar
):
    ui = _in_fight(tmp_path)
    _upcast_find_familiar(ui)
    familiar = _char(ui, FAMILIAR)
    assert familiar[SUMMON_OF_KEY] == "Hanna"
    assert (familiar[SOURCE_KEY], familiar[SPEC_KEY], familiar[SLOT_KEY]) == (
        "spell:Find Familiar",
        "Test Familiar",
        2,
    )
    # Spell.summons and the spec's build were told the level 2 slot.
    assert find_familiar and set(find_familiar) == {2}
    # The cast lands on nobody: no badge on the ally targeted.
    assert SPELL not in _char(ui, "Hanna")["conditions"]
    assert familiar["hp"] == familiar["max_hp"]
    # It takes its turn right after its owner's.
    assert _order(ui) == ["Hanna", FAMILIAR, "Tiger"]
    # The cast spent the level 2 slot; the summon spent nothing more.
    assert _char(ui, "Hanna")["spell_slots"] == {1: 3, 2: 0}
    (event,) = _events(ui, Action.SUMMON)
    assert event["character"] == "Hanna"
    assert (event["value"]["source"], event["value"]["slot"]) == (
        "spell:Find Familiar",
        2,
    )
    assert event["value"]["names"] == [FAMILIAR]


def test_undoing_the_cast_takes_its_summon_back(tmp_path, find_familiar):
    ui = _in_fight(tmp_path)
    _upcast_find_familiar(ui)
    ui._undo_last()
    assert FAMILIAR not in _names(ui) and FAMILIAR not in _order(ui)
    assert _char(ui, "Hanna")["spell_slots"][2] == 1
    assert _events(ui, Action.SUMMON) == []


def test_reopening_the_fight_builds_the_spell_summon_again(tmp_path, find_familiar):
    ui = _in_fight(tmp_path)
    _upcast_find_familiar(ui)
    before = len(find_familiar)
    ui._load_encounter(DEN, restart=False)
    familiar = _char(ui, FAMILIAR)
    assert (familiar[SOURCE_KEY], familiar[SLOT_KEY]) == ("spell:Find Familiar", 2)
    assert _order(ui) == ["Hanna", FAMILIAR, "Tiger"]
    # Built again, at the slot it was cast with.
    assert len(find_familiar) > before and set(find_familiar) == {2}


def test_a_spell_summons_card_dismisses_it_but_doesnt_summon_it_again(
    tmp_path, find_familiar
):
    ui = _in_fight(tmp_path)
    _upcast_find_familiar(ui)
    texts = [a.text() for a in ui._card_menu(_char(ui, FAMILIAR)).actions()]
    assert "Dismiss" in texts
    assert not any(t.startswith("Summon") for t in texts)


def test_a_spell_that_summons_nothing_summons_nothing(tmp_path):
    ui = _in_fight(tmp_path)
    _cast(ui, "Hunter's Mark", 1, target="Tiger")
    assert _names(ui) == ["Hanna", "Tiger"]
    assert _events(ui, Action.SUMMON) == []


def test_a_spell_summons_choice_is_picked_at_the_mouse(tmp_path, monkeypatch):
    _give_find_familiar(monkeypatch, ["Air", "Land"])
    offered: list[str] = []

    def pick_land(menu: QMenu, *args):
        offered.extend(a.text() for a in menu.actions())
        return menu.actions()[1]

    monkeypatch.setattr(QMenu, "exec", pick_land)
    ui = _in_fight(tmp_path)
    _cast(ui, SPELL, 1)
    assert offered == ["Summon Test Familiar (Air)", "Summon Test Familiar (Land)"]
    assert _char(ui, FAMILIAR)[CHOICE_KEY] == "Land"


def test_picking_no_choice_summons_nothing(tmp_path, monkeypatch):
    _give_find_familiar(monkeypatch, ["Air", "Land"])
    monkeypatch.setattr(QMenu, "exec", lambda menu, *args: None)
    ui = _in_fight(tmp_path)
    _cast(ui, SPELL, 1)
    assert FAMILIAR not in _names(ui)
    assert _events(ui, Action.SUMMON) == []


def test_the_use_cast_dialog_summons_with_nobody_targeted(tmp_path, find_familiar):
    ui = _in_fight(tmp_path)
    _char(ui, "Hanna")["spell_slots"][2] = 1
    _cast_in_the_dialog(ui, 2)
    familiar = _char(ui, FAMILIAR)
    assert (familiar[SOURCE_KEY], familiar[SLOT_KEY]) == ("spell:Find Familiar", 2)
    assert _order(ui) == ["Hanna", FAMILIAR, "Tiger"]
    hanna = _char(ui, "Hanna")
    assert hanna["spell_slots"] == {1: 3, 2: 0}
    assert SPELL not in hanna["conditions"]
    assert len(_events(ui, Action.CAST_SPELL)) == 1
    assert [e["value"]["names"] for e in _events(ui, Action.SUMMON)] == [[FAMILIAR]]
    # Undo takes the cast and its summon back together.
    ui._undo_last()
    assert FAMILIAR not in _names(ui)
    assert _char(ui, "Hanna")["spell_slots"][2] == 1
    assert _events(ui, Action.SUMMON) == []
    # Cast again, then reopened: it's built again at its slot.
    _cast_in_the_dialog(ui, 2)
    ui._load_encounter(DEN, restart=False)
    assert _char(ui, FAMILIAR)[SLOT_KEY] == 2
    assert _order(ui) == ["Hanna", FAMILIAR, "Tiger"]


ROWAN_BUILD = "Y2024DruidLandRowanThistledownCharacterBuilder"


def test_casting_giant_insect_in_the_dialog_summons_its_stat_block(
    tmp_path, monkeypatch
):
    # Rowan (Druid 20, Wisdom 20) casts Giant Insect, which she knows with
    # Wisdom, from the Use / Cast dialog with a level 5 slot, picking Spider.
    # Her spell attack modifier is +5 (Wisdom) + 6 (Proficiency Bonus) = +11.
    # The spell's text, at level 5: AC 11 + 5 = 16; HP 30 + 10 for the one
    # level above 4 = 40; Poison Jab reach 10 ft., 1d6 + 3 + 5 = 1d6 + 8
    # Piercing plus 1d4 Poison; Web Bolt range 60 ft.
    sheet = build(ROWAN_BUILD)
    assert sheet.calculate_attack_bonus_for_ability(Ability.WISDOM) == 11

    def pick_spider(menu: QMenu, *args):
        (spider,) = [a for a in menu.actions() if a.text().endswith("(Spider)")]
        return spider

    monkeypatch.setattr(QMenu, "exec", pick_spider)
    ui = _in_fight(tmp_path, sheet)
    rowan = _char(ui, sheet.character_name)
    ui._select_character(rowan)
    ui.target_characters = []
    option = spell_option(SpellFactory.create("Giant Insect"), rowan)
    effect = picked_effect(option, ui._custom_save, owner=rowan)
    assert effect is not None
    ui._apply_custom_effect(dataclasses.replace(effect, slot_level=5))

    insect = _char(ui, f"{sheet.character_name}'s Giant Insect")
    assert (insect[SOURCE_KEY], insect[SLOT_KEY], insect[CHOICE_KEY]) == (
        "spell:Giant Insect",
        5,
        "Spider",
    )
    assert (insect["ac"], insect["hp"], insect["max_hp"]) == (16, 40, 40)
    assert reach_ft(insect) == 10
    rows = {a.name: a.combat_effects[0] for a in insect["actions"] if a.combat_effects}
    jab, bolt = rows["Poison Jab"], rows["Web Bolt"]
    assert (jab.attack_bonus, jab.reach_ft) == (11, 10)
    assert [(d.dice, d.damage_type) for d in jab.damage] == [
        (Dice.parse("1d6 + 8"), DamageType.PIERCING),
        (Dice.parse("1d4"), DamageType.POISON),
    ]
    assert (bolt.attack_bonus, bolt.range_ft) == (11, 60)
