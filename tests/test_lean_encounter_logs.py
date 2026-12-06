"""Lean encounter logs (Notes/lean-encounter-logs-plan.md, phase 1): a log
keeps of a monster, ally or summon only its name, how to build it again
("from") and its fight state; a reopened fight builds it from the code,
replays the log's events onto it and lays its fight state on top
(Combat/Fight/rebuild.py).

The proof of step 0: a scripted fight's log, replayed onto freshly built
combatants, gives exactly the live state, so every change to Hit Points,
conditions, death saves, spell slots and statistics is an event."""

import json
from functools import cache

import pytest
from PyQt6.QtWidgets import QDialog, QLineEdit, QMessageBox, QPushButton

from Combat.Combatants import Priest
from Combat.CombatUIQt import CombatAppQt
from Combat.CombatUIQt.rest import short_rest_dialog
from Combat.EncounterConfig import CombatantSpec, resolve_players
from Combat.EncounterLogs import (
    PLAYER_FIGHT_KEYS,
    LogJSONEncoder,
    prepare_log,
    read_log_status,
    scenario_log_path,
)
from Combat.Fight.combatant import FIGHT_STATE_KEYS, FROM_KEY, REPLAYED_KEYS
from Combat.Fight.rebuild import Definitions, MissingDefinition, rebuilt_combatants
from Combat.LogFiles import read_json
from Combat.Monsters.CR_0.monsters import DraconicSpirit, Wolf
from Combat.Monsters.CR_1.monsters import Tiger
from Combat.Scenario import CombatScenario
from CharacterContent.Spells.SpellFactory import SpellFactory
from tests._combat_ui import qapp
from tests._snapshot_helpers import build

# Warlock 3, a player.
WARLOCK = "Y2024WarlockArchfeyThistleFeydreamCharacterBuilder"
GREYPAW = "Greypaw (Wolf)"
PARTY_ALLIES = [CombatantSpec(Wolf, "Greypaw")]

# What the code defines, changed by a test between a save and a reopen.
TIGER_AC = {"ac": 12}
WITH_PRIEST = {"on": True}


def _monsters() -> list:
    tiger = Tiger()
    tiger.ac = TIGER_AC["ac"]
    return [tiger, Priest()] if WITH_PRIEST["on"] else [tiger]


DEN = CombatScenario(
    name="den",
    title="Den",
    combatants=_monsters,
    party_allies=PARTY_ALLIES,
)
# A summon's stat block without Hit Points: the GM sets them on the
# initiative screen.
SHRINE = CombatScenario(
    name="shrine",
    title="Shrine",
    combatants=lambda: [DraconicSpirit()],
    party_allies=PARTY_ALLIES,
)
LAIR = CombatScenario(
    name="lair",
    title="Lair",
    combatants=lambda: [Tiger()],
    party_allies=PARTY_ALLIES,
)


@pytest.fixture(autouse=True)
def definitions_as_written(monkeypatch):
    """Whatever a hit would ask is declined, and the code's definitions are
    as written at the start of each test."""
    monkeypatch.setattr(QDialog, "exec", lambda dlg: 0)
    monkeypatch.setattr(
        QMessageBox, "question", lambda *a, **k: QMessageBox.StandardButton.No
    )
    monkeypatch.setitem(TIGER_AC, "ac", 12)
    monkeypatch.setitem(WITH_PRIEST, "on", True)


@cache
def _sheet():
    return build(WARLOCK)


def _window(tmp_path) -> CombatAppQt:
    """One launch of the window for the Warlock's party (with Greypaw),
    between encounters, with DEN prepared."""
    qapp()
    logs = tmp_path / "CombatLogs"
    path = scenario_log_path(logs, DEN.name)
    if not path.exists():
        name = _sheet().character_name
        assert name is not None
        prepare_log(path, DEN, resolve_players(DEN.players, [name]))
    ui = CombatAppQt(
        [],
        [_sheet()],
        combat_log_dir=logs,
        player_log_path=str(tmp_path / "PlayerLogs" / "main_party.json"),
        scenarios=[DEN, LAIR, SHRINE],
        party_allies=PARTY_ALLIES,
    )
    ui._build_window()
    return ui


def _char(ui, name: str) -> dict:
    return next(c for c in ui.characters if c["name"] == name)


def _player(ui) -> dict:
    return next(c for c in ui.characters if c.get("_is_player"))


def _fight(tmp_path) -> CombatAppQt:
    """DEN in combat: the Warlock (20), Greypaw (15), the Tiger (10) and the
    Priest (5)."""
    ui = _window(tmp_path)
    ui._load_encounter(DEN, restart=False)
    _start(ui)
    return ui


def _start(ui):
    rolls = {GREYPAW: 15, "Tiger": 10, "Priest": 5}
    for unit in ui._initiative_row_units():
        value = rolls.get(unit[0]["name"], 20)
        ui._initiative_inputs[id(unit[0])].setText(str(value))
    ui._start_combat()


def _reopened(tmp_path, scenario: CombatScenario = DEN) -> CombatAppQt:
    """The next launch, continuing the fight."""
    ui = _window(tmp_path)
    ui._load_encounter(scenario, restart=False)
    assert ui.phase == "COMBAT"
    return ui


def _act(ui, source: dict, target: dict, field, apply, amount: int | str):
    ui._select_character(source)
    ui._set_targets([target])
    field.setText(str(amount))
    apply()


def _damage(ui, source, target, amount: int):
    _act(ui, source, target, ui.damage_input, ui._apply_damage, f"{amount} slashing")


def _play(ui):
    """Damage, healing, temporary Hit Points, conditions on and off, an NPC
    ally's death saves, a monster's spell slots and Concentration, and a
    step undone."""
    player = _player(ui)
    tiger, priest, greypaw = (_char(ui, n) for n in ("Tiger", "Priest", GREYPAW))
    _damage(ui, player, tiger, 10)
    _act(ui, priest, tiger, ui.heal_input, ui._apply_heal, 4)
    _act(ui, priest, tiger, ui.temp_hp_input, ui._apply_temp_hp, 5)
    _damage(ui, player, tiger, 9)  # 5 of it off the temporary Hit Points
    ui._add_condition_to(tiger, "Prone", player)
    ui._add_condition_to(priest, "Poisoned", tiger)
    ui._remove_condition_from(tiger, "Prone")
    ui._spend_slot(priest, 1)
    # Concentration that ends with its spell, ended early.
    ui._select_character(priest)
    ui._set_targets([tiger])
    ui._apply_cast_spell(SpellFactory.create("Bless"))
    assert "Concentrating" in priest["conditions"]
    ui._remove_active_spell(priest, priest["active_spells"][0])
    assert "Concentrating" not in priest["conditions"]
    _damage(ui, tiger, greypaw, greypaw["hp"])
    ui._apply_failed_death_save(greypaw)
    ui._apply_success_death_save(greypaw)
    _damage(ui, player, priest, 7)
    ui._undo_last()  # the Priest's 7 damage


def _plain(char: dict) -> dict:
    """char as JSON has it, without its "_" keys."""
    public = {k: v for k, v in char.items() if not k.startswith("_")}
    return json.loads(json.dumps(public, cls=LogJSONEncoder))


def _non_players(ui) -> dict[str, dict]:
    return {c["name"]: _plain(c) for c in ui.characters if not c.get("_is_player")}


# ---------------------------------------------------------------------------
# Step 0: the events replay to the live state


def test_a_fights_log_replayed_onto_rebuilt_combatants_is_the_live_state(tmp_path):
    ui = _fight(tmp_path)
    _play(ui)
    live = _non_players(ui)
    # The script did what it says.
    assert live["Tiger"]["hp"] == 30 - 10 + 4 - 4
    assert live["Priest"]["hp"] == 38 and live["Priest"]["spell_slots"]["1"] == 2
    assert live["Priest"]["conditions"] == ["Poisoned"]
    assert live[GREYPAW]["hp"] == 0
    assert (
        live[GREYPAW]["death_saves_fail"],
        live[GREYPAW]["death_saves_success"],
    ) == (1, 1)
    assert live["Tiger"]["stats"]["damage_dealt"] == 11
    assert live["Priest"]["stats"]["healing_done"] == 4

    assert ui.log_file is not None
    data = read_json(ui.log_file)
    definitions = Definitions.of(ui.characters, DEN)
    rebuilt = {c["name"]: _plain(c) for c in rebuilt_combatants(data, definitions)}
    assert rebuilt == live


def test_a_reopened_fight_is_as_it_was_left(tmp_path):
    ui = _fight(tmp_path)
    _play(ui)
    ui._advance_turn()
    live = _non_players(ui)
    turn = ui._current_turn_character()
    order = [c["name"] for c in ui.initiative_order]
    positions = {c["name"]: c.get("position") for c in ui.characters}

    again = _reopened(tmp_path)
    assert _non_players(again) == live
    reopened_turn = again._current_turn_character()
    assert turn is not None and reopened_turn is not None
    assert reopened_turn["name"] == turn["name"]
    assert [c["name"] for c in again.initiative_order] == order
    assert {c["name"]: c.get("position") for c in again.characters} == positions
    assert again.round_number == ui.round_number


# ---------------------------------------------------------------------------
# What the log keeps, and the definitions it's rebuilt from


def test_a_saved_log_keeps_how_to_build_each_combatant_and_its_fight_state(tmp_path):
    ui = _fight(tmp_path)
    _play(ui)
    assert ui.log_file is not None
    data = read_json(ui.log_file)
    for entry in data["combatants"]:
        assert set(entry) <= {"name", FROM_KEY} | FIGHT_STATE_KEYS, entry["name"]
        assert not {"hp", "conditions", "traits", "actions", "ac"} & set(entry)
    by_name = {c["name"]: c for c in data["combatants"]}
    assert by_name["Tiger"][FROM_KEY] == {"kind": "encounter", "create_name": "Tiger"}
    assert by_name[GREYPAW][FROM_KEY] == {"kind": "party ally"}
    # How far the fight got still reads from the events.
    status = read_log_status(ui.log_file)
    assert status is not None and (status.total, status.standing) == (3, 2)


def test_a_reopened_fight_takes_its_stat_blocks_from_the_code(tmp_path):
    ui = _fight(tmp_path)
    _damage(ui, _player(ui), _char(ui, "Tiger"), 6)
    assert _char(ui, "Tiger")["ac"] == 12
    TIGER_AC["ac"] = 17
    tiger = _char(_reopened(tmp_path), "Tiger")
    assert (tiger["ac"], tiger["hp"]) == (17, 24)


def test_a_combatant_the_code_no_longer_has_stops_the_reopen_naming_it(tmp_path):
    ui = _fight(tmp_path)
    _damage(ui, _player(ui), _char(ui, "Priest"), 6)
    WITH_PRIEST["on"] = False
    with pytest.raises(MissingDefinition, match="Priest is no longer one of"):
        _reopened(tmp_path)


def test_one_the_gm_added_is_rebuilt_from_its_name_hp_and_ac(tmp_path):
    ui = _fight(tmp_path)
    ui._add_ad_hoc_combatant("Barrel", hp=10, ac=14)
    _damage(ui, _player(ui), _char(ui, "Barrel"), 3)
    assert ui.log_file is not None
    (barrel,) = [
        c for c in read_json(ui.log_file)["combatants"] if c["name"] == "Barrel"
    ]
    assert barrel[FROM_KEY] == {"kind": "ad hoc", "hp": 10, "ac": 14}
    again = _char(_reopened(tmp_path), "Barrel")
    assert (again["hp"], again["max_hp"], again["ac"]) == (7, 10, 14)


def test_an_older_logs_whole_combatants_still_open(tmp_path):
    ui = _fight(tmp_path)
    _damage(ui, _player(ui), _char(ui, "Tiger"), 6)
    assert ui.log_file is not None
    data = read_json(ui.log_file)
    # An older log held the Tiger whole, as the fight left it.
    whole = {k: v for k, v in _plain(_char(ui, "Tiger")).items() if k != FROM_KEY}
    whole.update(hp=5, ac=11)
    data["combatants"] = [
        whole if c["name"] == "Tiger" else c for c in data["combatants"]
    ]
    ui.log_file.write_text(json.dumps(data), encoding="utf-8")
    tiger = _char(_reopened(tmp_path), "Tiger")
    assert (tiger["hp"], tiger["ac"]) == (5, 11)
    assert FROM_KEY not in tiger


def test_a_carried_over_party_ally_starts_its_fight_as_the_last_one_left_it(
    tmp_path,
):
    ui = _fight(tmp_path)
    _damage(ui, _char(ui, "Tiger"), _char(ui, GREYPAW), 7)
    ui._load_encounter(LAIR, restart=False)
    assert _char(ui, GREYPAW)["hp"] == 4
    _start(ui)
    _damage(ui, _char(ui, "Tiger"), _char(ui, GREYPAW), 1)
    # Reopened, it's built again at the 4 HP it came in with (its "start"),
    # and the Lair's damage replayed.
    again = _reopened(tmp_path, LAIR)
    greypaw = _char(again, GREYPAW)
    assert (greypaw["hp"], greypaw["max_hp"]) == (3, 11)
    # Between encounters, how it left the Lair is read the same way.
    again._leave_encounter()
    assert _char(again, GREYPAW)["hp"] == 3


def test_hit_points_set_on_the_initiative_screen_are_where_it_starts(tmp_path):
    ui = _window(tmp_path)
    ui._load_encounter(SHRINE, restart=False)
    spirit = next(c for c in ui.characters if c["create_name"] == "Draconic Spirit")
    ui._initiative_hp_inputs[id(spirit)].setText("50")
    _start(ui)
    _damage(ui, _player(ui), spirit, 6)
    again = _char(_reopened(tmp_path, SHRINE), spirit["name"])
    assert (again["hp"], again["max_hp"]) == (44, 50)


def test_a_non_players_fight_state_has_every_key_a_players_has():
    assert set(PLAYER_FIGHT_KEYS) <= FIGHT_STATE_KEYS
    assert not REPLAYED_KEYS & FIGHT_STATE_KEYS


def test_a_short_rest_before_the_fight_is_where_a_party_ally_starts(tmp_path):
    ui = _fight(tmp_path)
    _damage(ui, _char(ui, "Tiger"), _char(ui, GREYPAW), 7)
    ui._load_encounter(LAIR, restart=False)

    def heal_greypaw():
        dialog = short_rest_dialog(ui)
        *_, heal_input = dialog.findChildren(QLineEdit)
        heal_input.setText("3")
        apply = next(
            b
            for b in dialog.findChildren(QPushButton)
            if b.text() == "Apply Short Rest"
        )
        apply.click()

    # The rest is the player log's, not the Lair's: nothing in it yet.
    ui._record_short_rest(heal_greypaw)
    assert _char(ui, GREYPAW)["hp"] == 7
    _start(ui)
    _damage(ui, _char(ui, "Tiger"), _char(ui, GREYPAW), 1)
    assert _char(_reopened(tmp_path, LAIR), GREYPAW)["hp"] == 6
