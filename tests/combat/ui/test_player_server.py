"""The player link (combat/ui/player_server.py): a real server on
127.0.0.1, driven through the real window, polled the way the page polls it.
What's expected of /state comes from the rules for what players may see, in
tests/combat/ui/test_fast_play.py's words, not from the server's output."""

import ast
import http.client
import json
import os
import re
import socket
import threading
from pathlib import Path
from typing import NamedTuple
from urllib.parse import urlsplit

import pytest

from rules.abilities import Ability
from rules.creatures import CreatureSize
from rules.damage import DamageType
from engine.creatures.combatants import DamageTypeEntry
from engine.creatures.monster_abilities import MonsterAbility
from PyQt6.QtCore import QSettings
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QLabel,
    QMessageBox,
    QProgressBar,
    QPushButton,
)

from combat.encounters.basic_stat_blocks import Pirate, Tiger
from combat.ui import CombatAppQt, dialogs_mixin, player_server, turn_panel_mixin
from combat.ui.player_server import (
    PLAYER_PORT,
    PlayerFeed,
    PlayerServer,
    PlayerServerError,
    lan_addresses,
    rank_addresses,
)
from combat.ui.steps import show_step, window_step
from combat.ui.window_apply_hooks import WindowApplyHooks
from combat.ui.player_view import (
    PlayerViewHealth,
    PlayerViewRow,
    PlayerViewWindow,
    _limited_health,
    player_view_rows,
)
from combat.fight.player_knowledge import may_read_log_line, note_health
from combat.fight.effect_saves import save_against_effect
from combat.fight.saves import CustomEffect
from combat.encounters.config import CombatantSpec
from combat.fight.encounter_log import prepare_log, scenario_log_path
from combat.fight.new_combatant import combatant_from_stat_block
from combat.logs.player_log import is_round_key
from combat.encounters.scenario import CombatScenario
from tests._combat_ui import make_ui, open_dialog, qapp

PAGE = Path(player_server.__file__).with_name("player_page.html")
WAITING = {"title": "Waiting for the fight to start", "rows": [], "log": []}
_HIT = "Pirate | Tiger takes | 3 Slashing"  # how _hit's line reaches a phone

TIGER = CombatScenario(
    name="tiger_den",
    title="Tiger Den",
    combatants=lambda: [Tiger()],
    monster_summary=["Tiger"],
)
PIRATE = CombatScenario(
    name="pirate_ambush",
    title="Pirate Ambush",
    combatants=lambda: [Pirate()],
    monster_summary=["Pirate"],
)


@pytest.fixture(autouse=True)
def no_modal_dialogs(monkeypatch):
    """A modal dialog would block the test forever; fail it instead."""

    def refuse(*args, **kwargs):
        raise AssertionError(f"unexpected modal dialog: {args[1:3]}")

    monkeypatch.setattr(QDialog, "exec", refuse)
    monkeypatch.setattr(QMessageBox, "warning", refuse)


@pytest.fixture(autouse=True)
def only_this_pc(monkeypatch):
    """Every server here stays on 127.0.0.1, on a free port (a copy of the app
    may hold the real one), and is stopped after its test."""
    started: list[PlayerServer] = []
    real_start = PlayerServer.start

    def start(self, host, port=0):
        assert host in ("127.0.0.1", "localhost")
        started.append(self)
        real_start(self, host, port)

    monkeypatch.setattr(PlayerServer, "start", start)
    monkeypatch.setattr(turn_panel_mixin, "PLAYER_PORT", 0)
    monkeypatch.setattr(
        dialogs_mixin, "lan_addresses", lambda: ["127.0.0.1", "localhost"]
    )
    yield
    for server in started:
        server.stop()


@pytest.fixture
def say_yes(monkeypatch):
    monkeypatch.setattr(
        QMessageBox, "question", lambda *a, **k: QMessageBox.StandardButton.Yes
    )


class Reply(NamedTuple):
    status: int
    headers: http.client.HTTPMessage
    body: bytes


def _port(server: PlayerServer) -> int:
    assert server.url is not None
    port = urlsplit(server.url).port
    assert port is not None
    return port


def _ask(port: int, path="/state", method="GET", headers=None) -> Reply:
    """One request, sent as written: nothing tidies up the path."""
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    try:
        connection.request(method, path, headers=headers or {})
        response = connection.getresponse()
        return Reply(response.status, response.headers, response.read())
    finally:
        connection.close()


def _poll(ui: CombatAppQt, etag: str | None = None) -> Reply:
    headers = {"If-None-Match": etag} if etag else None
    return _ask(_port(ui._player_server), headers=headers)


def _state(ui: CombatAppQt) -> dict:
    reply = _poll(ui)
    assert reply.status == 200
    return json.loads(reply.body)


def _names(state: dict) -> list[str]:
    return [row["name"] for row in state["rows"]]


def _start(ui, *initiatives: int):
    for char, value in zip(ui.characters, initiatives):
        ui._initiative_inputs[id(char)].setText(str(value))
    ui._start_combat()


def _bandit():
    bandit = Pirate()
    bandit.set_name("Bandit")
    return bandit


@pytest.fixture
def fight(tmp_path):
    """A Pirate (15), a 30 HP Tiger (10) and a Bandit (5), on the Pirate's
    turn, with the link running."""
    ui = make_ui(tmp_path, [Pirate(), Tiger(), _bandit()])
    _start(ui, 15, 10, 5)
    ui._start_player_server("127.0.0.1")
    return ui, *ui.characters


def _campaign_ui(tmp_path) -> CombatAppQt:
    """The window for a campaign in tmp_path, with both encounters prepared,
    on the party between encounters."""
    qapp()
    logs = tmp_path / "combat_logs"
    for scenario in (TIGER, PIRATE):
        prepare_log(scenario_log_path(logs, scenario.name), scenario, [])
    ui = CombatAppQt([], [], combat_log_dir=logs, scenarios=[TIGER, PIRATE])
    ui._build_window()
    return ui


# ---------------------------------------------------------------------------
# What /state shows


def _row(
    name: str, details: str, text: str, percent: int, color: str, turn: str
) -> dict:
    return {
        "name": name,
        "details": details,
        "health": [{"name": name, "text": text, "percent": percent, "color": color}],
        "conditions": [],
        "turn": turn,
    }


def _hp(row: dict) -> list[str]:
    return [health["text"] for health in row["health"]]


def test_state_is_the_player_screens_rows(fight):
    ui, _, tiger, _ = fight
    tiger["hp"] = 15
    ui._refresh_views()
    state = _state(ui)
    assert state == {
        "title": "Round 1",
        "rows": [
            _row("Pirate", "AC 14", "33 / 33", 100, "#2ecc71", "now"),
            _row("Tiger", "AC 13", "15 / 30", 50, "#e67e22", "next"),
            _row("Bandit (Pirate)", "AC 14", "33 / 33", 100, "#2ecc71", ""),
        ],
        "log": [],
    }
    filtered = player_view_rows(
        ui.initiative_order,
        ui._current_turn_group(),
        ui._upcoming_turns(),
        ui._char_death_state,
    )
    assert state["rows"] == json.loads(json.dumps([r.as_json() for r in filtered]))


def test_a_players_numbers_size_and_speed_are_on_the_page(fight):
    ui, _, tiger, _ = fight
    tiger.update(_is_player=True, hp=12, temp_hp=4, size=CreatureSize.SMALL, speed=25)
    ui._refresh_views()
    (row,) = [r for r in _state(ui)["rows"] if r["name"] == "Tiger"]
    assert _hp(row) == ["12 / 30 (+4 temp)"]
    assert row["details"] == "Small · AC 13 · Speed 25 ft."


def test_a_monsters_cr_is_on_the_informative_page_not_the_limited_one(fight):
    ui, _, tiger, _ = fight
    tiger.update(cr="1/2", size=CreatureSize.LARGE)
    ui._refresh_views()
    assert _row_of(ui, "Tiger")["details"] == "Large · CR 1/2 · AC 13"
    ui.settings.limited_player_view = True
    ui._refresh_views()
    assert "CR" not in _row_of(ui, "Tiger")["details"]


def test_a_monsters_hp_ac_and_speed_are_on_the_page_but_nothing_else(fight):
    ui, _, tiger, _ = fight
    tiger.update(hp=137, max_hp=293, temp_hp=59, ac=471, speed_ground_ft=613)
    tiger["Ability Scores"] = {"STR": 83}
    tiger["Saving Throws"] = {"DEX": 97}
    tiger["actions"] = [MonsterAbility("Secret Bite", "A nasty surprise")]
    ui._refresh_views()
    body = _poll(ui).body.decode()
    for private in ("83", "97", "Secret Bite", "A nasty surprise"):
        assert private not in body
    state = json.loads(body)
    assert set(state) == {"title", "rows", "log"}
    assert all(
        set(r) == {"name", "details", "health", "conditions", "turn"}
        for r in state["rows"]
    )
    (row,) = [r for r in state["rows"] if r["name"] == "Tiger"]
    assert _hp(row) == ["137 / 293 (+59 temp)"]
    assert row["details"] == "AC 471 · Speed 613 ft."


def test_a_monsters_private_conditions_stay_off_the_page(fight):
    ui, _, tiger, _ = fight
    tiger["conditions"] = ["Prone", "Concentrating", "Bloodied", "Plotting betrayal"]
    ui._refresh_views()
    (row,) = [r for r in _state(ui)["rows"] if r["name"] == "Tiger"]
    assert row["conditions"] == ["Prone"]


def test_a_hidden_monster_isnt_listed_and_its_changes_change_nothing(fight):
    ui, _, tiger, bandit = fight
    tiger["conditions"] = ["Invisible"]
    ui._refresh_views()
    before = _poll(ui)
    assert "Tiger" not in before.body.decode()

    tiger["hp"] = 1
    ui._refresh_views()
    after = _poll(ui)
    assert after.headers["ETag"] == before.headers["ETag"]
    assert after.body == before.body

    bandit["hp"] = 1  # one they can see does
    ui._refresh_views()
    assert _poll(ui).headers["ETag"] != before.headers["ETag"]


def test_a_spec_hidden_from_players_starts_hidden_and_others_have_no_key():
    hidden, shown = (
        combatant_from_stat_block(
            CombatantSpec(Tiger, hidden_from_players=h).build()[0]
        )
        for h in (True, False)
    )
    assert hidden["hidden_from_players"] is True
    # So older logs stay unchanged.
    assert "hidden_from_players" not in shown
    spec = CombatantSpec(Tiger, "Mirelle", hidden_from_players=True)
    assert spec.summary() == "Mirelle (hidden at first)"


def test_a_monster_the_gm_hides_isnt_listed_until_its_revealed(fight):
    ui, pirate, tiger, _ = fight
    ui._toggle_hidden_from_players(tiger)
    ui._refresh_views()
    assert _names(_state(ui)) == ["Pirate", "Bandit (Pirate)"]
    assert [r["turn"] for r in _state(ui)["rows"]] == ["now", "next"]
    _hit(ui, pirate, tiger)
    assert "Tiger" not in str(_lines(ui))

    ui._toggle_hidden_from_players(tiger)
    ui._refresh_views()
    assert _names(_state(ui)) == ["Pirate", "Tiger", "Bandit (Pirate)"]
    assert "hidden_from_players" not in tiger
    lines = _lines(ui)
    assert "Pirate | Tiger appears" in lines
    assert not any("hidden from the players" in line for line in lines)
    assert _HIT not in lines, "What happened while it was hidden stays the GM's"
    assert "Tiger is hidden from the players" in _gm_log(ui)


def test_hiding_from_players_is_one_undo_step(fight):
    ui, _, tiger, _ = fight
    ui._toggle_hidden_from_players(tiger)
    ui._undo_last()
    ui._refresh_views()
    assert "hidden_from_players" not in tiger
    assert "Tiger" in _names(_state(ui))


def test_the_card_menu_hides_a_monster_but_not_a_player(fight):
    ui, pirate, tiger, _ = fight
    pirate["_is_player"] = True

    def hide_action(char):
        actions = ui._card_menu(char).actions()
        return next((a for a in actions if a.text() == "Hidden from players"), None)

    assert hide_action(pirate) is None
    action = hide_action(tiger)
    assert action is not None and not action.isChecked()
    action.trigger()
    assert tiger["hidden_from_players"] is True
    action = hide_action(tiger)
    assert action is not None and action.isChecked()


def test_text_typed_by_hand_arrives_as_text(fight):
    ui, pirate, *_ = fight
    pirate.update(_is_player=True, conditions=["<img src=x> & Jätte"])
    ui._refresh_views()
    (row,) = [r for r in _state(ui)["rows"] if r["name"] == "Pirate"]
    assert row["conditions"] == ["<img src=x> & Jätte"]


# ---------------------------------------------------------------------------
# The Limited view


@pytest.fixture
def limited(fight):
    """The fight, with the Limited view on. These stat blocks have no speed of
    their own, so they're given one."""
    ui, *_ = fight
    for char in ui.characters:
        char["speed_ground_ft"] = 40
    ui.settings.limited_player_view = True
    ui._refresh_views()
    return fight


def _row_of(ui, name: str) -> dict:
    (row,) = [r for r in _state(ui)["rows"] if r["name"] == name]
    return row


@pytest.mark.parametrize(
    "hp, word",
    [
        (100, "Healthy"),
        (76, "Healthy"),
        (75, "Injured"),
        (51, "Injured"),
        (50, "Bloodied"),
        (26, "Bloodied"),
        (25, "Dying"),
        (1, "Dying"),
        (0, "Defeated"),
    ],
)
def test_limited_says_a_monsters_hp_as_a_word(limited, hp, word):
    ui, _, tiger, _ = limited
    tiger.update(hp=hp, max_hp=100)
    ui._refresh_views()
    assert _hp(_row_of(ui, "Tiger")) == [word]


@pytest.mark.parametrize("hp, word", [(16, "Bloodied"), (17, "Injured")])
def test_limited_bloodied_is_half_or_fewer_of_an_odd_maximum(limited, hp, word):
    ui, _, tiger, _ = limited
    tiger.update(hp=hp, max_hp=33)
    ui._refresh_views()
    assert _hp(_row_of(ui, "Tiger")) == [word]


def test_limited_says_bloodied_when_the_condition_arrives(limited):
    ui, pirate, tiger, _ = limited
    _hit(ui, pirate, tiger, 14)  # 16 of 30 left
    assert "Bloodied" not in tiger["conditions"]
    assert _hp(_row_of(ui, "Tiger")) == ["Injured"]
    _hit(ui, pirate, tiger, 1)  # 15 of 30 left
    assert "Bloodied" in tiger["conditions"]
    assert _hp(_row_of(ui, "Tiger")) == ["Bloodied"]


def test_a_players_numbers_stay_on_limited(limited):
    """They can tell each other all of it anyway."""
    ui, pirate, *_ = limited
    pirate.update(
        _is_player=True,
        hp=5,
        max_hp=40,
        temp_hp=4,
        size=CreatureSize.SMALL,
        ac=18,
        ac_without_shield=16,
        speed=25,
        speed_ground_ft=None,
        conditions=["Bloodied", "Blessed"],
    )
    ui._refresh_views()
    assert _row_of(ui, "Pirate") == {
        "name": "Pirate",
        "details": "Small · AC 18 · Speed 25 ft.",
        "health": [
            {
                "name": "Pirate",
                "text": "5 / 40 (+4 temp)",
                "percent": 13,
                "color": "#e74c3c",
            }
        ],
        "conditions": ["Bloodied", "Blessed"],
        "turn": "now",
    }


@pytest.mark.parametrize(
    "state",
    [
        {"hp": 33},
        {"hp": 5},
        {"hp": 0, "death_saves_fail": 1, "death_saves_success": 2},
        {"hp": 0, "death_saves_success": 3},
        {"hp": 0, "death_saves_fail": 3},
    ],
)
def test_a_players_row_is_the_same_in_both_views(fight, state):
    ui, pirate, *_ = fight
    pirate.update(_is_player=True, **state)
    ui._refresh_views()
    informative = _row_of(ui, "Pirate")
    ui.settings.limited_player_view = True
    ui._refresh_views()
    assert _row_of(ui, "Pirate") == informative


@pytest.mark.parametrize(
    "fails, saves, word", [(1, 2, "Dying"), (0, 3, "Stable"), (3, 0, "Defeated")]
)
def test_limited_for_a_monster_that_makes_death_saves(limited, fails, saves, word):
    ui, _, tiger, _ = limited
    tiger.update(
        death_saves=True, hp=0, death_saves_fail=fails, death_saves_success=saves
    )
    ui._refresh_views()
    assert _hp(_row_of(ui, "Tiger")) == [word]
    assert _row_of(ui, "Tiger")["health"][0]["percent"] == 0


def test_limited_doesnt_call_a_summon_with_no_hp_yet_dying(limited):
    ui, _, tiger, _ = limited
    tiger.update(hp=0, max_hp=0)
    ui._refresh_views()
    assert _hp(_row_of(ui, "Tiger")) == ["Healthy"]


def test_limited_gives_each_member_of_a_group_its_own_word(tmp_path):
    def tiger(name):
        combatant = Tiger()
        combatant.set_name(name)
        combatant.initiative_group = "Tigers"
        return combatant

    ui = make_ui(tmp_path, [tiger("One"), tiger("Two")])
    _start(ui, 9)
    ui.settings.limited_player_view = True
    ui._start_player_server("127.0.0.1")
    ui.characters[0]["speed_ground_ft"] = 40
    ui.characters[1].update(speed_ground_ft=40, hp=1)
    ui._refresh_views()
    (row,) = _state(ui)["rows"]
    assert [(h["name"], h["text"]) for h in row["health"]] == [
        ("One (Tiger) · 0 damage taken", "Healthy"),
        ("Two (Tiger) · 0 damage taken", "Dying"),
    ]
    assert row["details"] == "Speed 40 ft."

    _hit(ui, ui.characters[0], ui.characters[1], 2)
    (row,) = _state(ui)["rows"]
    assert [h["name"] for h in row["health"]] == [
        "One (Tiger) · 0 damage taken",
        "Two (Tiger) · 2 damage taken",
    ]


def test_limited_says_the_damage_each_one_has_taken(limited):
    ui, pirate, tiger, bandit = limited
    assert _row_of(ui, "Tiger")["details"] == "0 damage taken · Speed 40 ft."
    _hit(ui, pirate, tiger, 3)
    _hit(ui, bandit, tiger, 4)
    _hit(ui, tiger, pirate, 5)
    assert _row_of(ui, "Tiger")["details"].startswith("7 damage taken · ")
    assert _row_of(ui, "Tiger")["details"].endswith(" · Speed 40 ft.")
    assert _row_of(ui, "Pirate")["details"].startswith("5 damage taken")
    assert _row_of(ui, "Bandit (Pirate)")["details"].startswith("0 damage taken")


def test_damage_taken_counts_a_hit_of_several_types_in_full(limited):
    ui, pirate, tiger, _ = limited
    ui._select_character(pirate)
    ui._set_targets([tiger])
    ui.damage_input.setText("7 sl + 3 fi")
    ui._apply_damage()
    QApplication.processEvents()
    assert _row_of(ui, "Tiger")["details"].startswith("10 damage taken")


def test_healing_doesnt_take_damage_taken_back(limited):
    ui, pirate, tiger, _ = limited
    _hit(ui, pirate, tiger, 10)
    ui._select_character(pirate)
    ui._set_targets([tiger])
    ui.heal_input.setText("10")
    ui._apply_heal()
    QApplication.processEvents()
    assert tiger["hp"] == 30
    assert _row_of(ui, "Tiger")["details"].startswith("10 damage taken")


def test_damage_taken_counts_what_temp_hp_soaked(limited):
    """Or the total would come up short by the temp HP the view hides."""
    ui, pirate, tiger, _ = limited
    tiger["temp_hp"] = 5
    _hit(ui, pirate, tiger, 3)
    assert tiger["hp"] == 30
    assert _row_of(ui, "Tiger")["details"].startswith("3 damage taken")


def test_undo_takes_damage_taken_back(limited):
    ui, pirate, tiger, _ = limited
    _hit(ui, pirate, tiger, 3)
    ui._undo_last()
    QApplication.processEvents()
    assert _row_of(ui, "Tiger")["details"].startswith("0 damage taken")


def test_two_monsters_of_one_name_keep_their_own_damage_taken(tmp_path):
    ui = make_ui(tmp_path, [Tiger(), Tiger()])
    _start(ui, 15, 10)
    ui.settings.limited_player_view = True
    ui._start_player_server("127.0.0.1")
    first, second = ui.characters
    _hit(ui, second, first, 3)
    assert [r["details"].split(" · ")[0] for r in _state(ui)["rows"]] == [
        "3 damage taken",
        "0 damage taken",
    ]


def test_restarting_a_fight_starts_damage_taken_again(tmp_path):
    ui = _in_tiger_fight(tmp_path)
    ui.settings.limited_player_view = True
    ui._start_player_server("127.0.0.1")
    tiger = ui.characters[0]
    _hit(ui, tiger, tiger, 3)
    ui._load_encounter(TIGER, restart=True)
    _start(ui, 12)
    QApplication.processEvents()
    assert _row_of(ui, "Tiger")["details"] == "0 damage taken"


def test_damage_taken_survives_leaving_a_fight_and_stays_in_it(tmp_path):
    ui = _in_tiger_fight(tmp_path)
    ui.settings.limited_player_view = True
    ui._start_player_server("127.0.0.1")
    tiger = ui.characters[0]
    _hit(ui, tiger, tiger, 3)

    ui._load_encounter(PIRATE, restart=False)
    _start(ui, 9)
    QApplication.processEvents()
    assert _row_of(ui, "Pirate")["details"] == "0 damage taken"

    ui._load_encounter(TIGER, restart=False)
    QApplication.processEvents()
    assert _row_of(ui, "Tiger")["details"].startswith("3 damage taken")


# ---------------------------------------------------------------------------
# What a monster's word and damage taken show of its maximum HP


def _details(ui) -> str:
    """The Tiger's details, whatever can and can't break on a phone."""
    return _row_of(ui, "Tiger")["details"].replace(" ", " ")


def _max_hp_note(ui) -> str:
    """The Tiger's details between its damage taken and its speed."""
    return " · ".join(_details(ui).split(" · ")[1:-1])


def _heal(ui, healer, target, amount):
    ui._select_character(healer)
    ui._set_targets([target])
    ui.heal_input.setText(str(amount))
    ui._apply_heal()
    QApplication.processEvents()


@pytest.mark.parametrize(
    "max_hp, word, note",
    [
        # Having lost 12, half or fewer left means 24 at most, and more than a
        # quarter left means above 16.
        (17, "Bloodied", "Max HP 17–24"),
        (24, "Bloodied", "Max HP 17–24"),
        (13, "Dying", "Max HP 13–16"),
        (16, "Dying", "Max HP 13–16"),
        (25, "Injured", "Max HP 25–48"),
        (48, "Injured", "Max HP 25–48"),
        (49, "Healthy", "Max HP ≥ 49"),
    ],
)
def test_the_word_and_the_damage_taken_bound_the_maximum(limited, max_hp, word, note):
    ui, pirate, tiger, _ = limited
    tiger.update(hp=max_hp, max_hp=max_hp)
    _hit(ui, pirate, tiger, 12)
    assert _hp(_row_of(ui, "Tiger")) == [word]
    assert _max_hp_note(ui) == note


def test_the_note_is_every_maximum_that_shows_the_same_word():
    def word(max_hp: int, lost: int) -> str:
        char = {"name": "Tiger", "hp": max_hp - lost, "max_hp": max_hp}
        return _limited_health(char, "alive").text

    for lost in range(1, 21):
        for max_hp in range(lost + 1, 100):
            char = {
                "hp": max_hp - lost,
                "max_hp": max_hp,
                "stats": {"damage_taken": lost},
            }
            note_health(char)
            shown = word(max_hp, lost)
            fits = [m for m in range(lost + 1, 200) if word(m, lost) == shown]
            assert char["max_hp_at_least"] == fits[0]
            assert char.get("max_hp_at_most") == (
                None if shown == "Healthy" else fits[-1]
            )


@pytest.mark.parametrize(
    "hits, note",
    [
        ((), ""),
        ((10,), "Max HP 21–40"),
        # Only the best of what's known is said: 15 caps it at 30.
        ((10, 5), "Max HP 21–30"),
        ((10, 5, 8), "Max HP 24–30"),
        # 15 Bloodied caps it at 30, and 22 still Bloodied needs more than 29.
        ((15, 7), "Max HP = 30"),
        # The hit that drops it: all it lost was its maximum, or less.
        ((30,), "Max HP ≤ 30"),
        ((31,), "Max HP ≤ 31"),
        # Overkill shows nothing new.
        ((20, 25), "Max HP 27–40"),
    ],
)
def test_each_word_narrows_the_maximum_down(limited, hits, note):
    ui, pirate, tiger, _ = limited
    for damage in hits:
        _hit(ui, pirate, tiger, damage)
    assert _max_hp_note(ui) == note


def test_healing_comes_off_what_the_word_is_measured_against(limited):
    """20 lost caps it at 40 and needs 27. Healed 13, it's down 7 and Healthy,
    so more than four times that: 29."""
    ui, pirate, tiger, _ = limited
    _hit(ui, pirate, tiger, 20)
    _heal(ui, pirate, tiger, 13)
    assert _hp(_row_of(ui, "Tiger")) == ["Healthy"]
    assert _max_hp_note(ui) == "Max HP 29–40"


def test_a_hit_of_several_types_shows_one_word(limited):
    """Players only see the word after the whole hit. The 7 alone would be
    Injured, needing 15."""
    ui, pirate, tiger, _ = limited
    tiger.update(hp=20, max_hp=20)
    ui._select_character(pirate)
    ui._set_targets([tiger])
    ui.damage_input.setText("7 sl + 3 fi")
    ui._apply_damage()
    QApplication.processEvents()
    assert _max_hp_note(ui) == "Max HP 14–20"


def test_temp_hp_that_soaked_damage_never_makes_a_false_note(limited):
    """8 damage taken but only 3 lost: going by the 8, Healthy would say 33 or
    more of a 30 HP Tiger. It dropping is still true of what it took."""
    ui, pirate, tiger, _ = limited
    tiger["temp_hp"] = 5
    _hit(ui, pirate, tiger, 8)
    assert _hp(_row_of(ui, "Tiger")) == ["Healthy"]
    assert _max_hp_note(ui) == ""
    _hit(ui, pirate, tiger, 40)
    assert _max_hp_note(ui) == "Max HP ≤ 48"


def test_a_hit_on_a_hidden_monster_shows_nothing_when_it_reappears(limited):
    ui, pirate, tiger, _ = limited
    tiger["conditions"].append("Invisible")
    _hit(ui, pirate, tiger, 12)
    tiger["conditions"].remove("Invisible")
    ui._refresh_views()
    assert _max_hp_note(ui) == ""


def test_undo_takes_the_note_back(limited):
    ui, pirate, tiger, _ = limited
    _hit(ui, pirate, tiger, 12)
    ui._undo_last()
    QApplication.processEvents()
    assert _max_hp_note(ui) == ""


def test_a_fight_left_and_continued_keeps_the_note(tmp_path):
    ui = _in_tiger_fight(tmp_path)
    ui.settings.limited_player_view = True
    ui._start_player_server("127.0.0.1")
    tiger = ui.characters[0]
    _hit(ui, tiger, tiger, 12)
    ui._load_encounter(PIRATE, restart=False)
    _start(ui, 9)
    ui._load_encounter(TIGER, restart=False)
    QApplication.processEvents()
    assert _details(ui) == "12 damage taken · Max HP 25–48"


def test_restarting_a_fight_forgets_the_note(tmp_path):
    ui = _in_tiger_fight(tmp_path)
    ui.settings.limited_player_view = True
    ui._start_player_server("127.0.0.1")
    tiger = ui.characters[0]
    _hit(ui, tiger, tiger, 12)
    ui._load_encounter(TIGER, restart=True)
    _start(ui, 12)
    QApplication.processEvents()
    assert _row_of(ui, "Tiger")["details"] == "0 damage taken"


def test_the_note_goes_between_the_damage_taken_and_the_ac(limited):
    ui, pirate, tiger, _ = limited
    tiger["ac_above"] = 10
    _hit(ui, pirate, tiger, 3)
    assert _details(ui) == "3 damage taken · Max HP ≥ 13 · AC > 10 · Speed 40 ft."


def test_what_is_known_cant_break_inside_on_a_phone(limited):
    """A lone monster's details wrap in a narrow column, and "Max HP 17–" with
    its "24" on the next line, or half of an AC note, reads as nothing."""
    ui, pirate, tiger, _ = limited
    tiger["ac_above"], tiger["ac_at_most"] = 10, 17
    _hit(ui, pirate, tiger, 12)
    pieces = _row_of(ui, "Tiger")["details"].split(" · ")
    assert not any(" " in piece for piece in pieces[1:3])


def test_each_member_of_a_group_has_its_own_max_hp_note(tmp_path):
    def tiger(name):
        combatant = Tiger()
        combatant.set_name(name)
        combatant.initiative_group = "Tigers"
        return combatant

    ui = make_ui(tmp_path, [tiger("One"), tiger("Two")])
    _start(ui, 9)
    ui.settings.limited_player_view = True
    ui._start_player_server("127.0.0.1")
    _hit(ui, ui.characters[0], ui.characters[1], 3)
    (row,) = _state(ui)["rows"]
    assert [h["name"].replace("\N{NO-BREAK SPACE}", " ") for h in row["health"]] == [
        "One (Tiger) · 0 damage taken",
        "Two (Tiger) · 3 damage taken · Max HP ≥ 13",
    ]


def test_informative_shows_no_max_hp_note(limited):
    ui, pirate, tiger, _ = limited
    _hit(ui, pirate, tiger, 12)
    ui.settings.limited_player_view = False
    ui._refresh_views()
    assert "Max HP" not in _row_of(ui, "Tiger")["details"]


def test_a_player_has_no_max_hp_note(limited):
    """Their row has the number itself, and their damage taken runs on from
    earlier fights."""
    ui, pirate, tiger, _ = limited
    pirate["_is_player"] = True
    _hit(ui, tiger, pirate, 5)
    assert not {"max_hp_at_least", "max_hp_at_most"} & set(pirate)


def test_a_summon_with_no_hp_yet_has_no_note(limited):
    ui, pirate, tiger, _ = limited
    tiger.update(hp=0, max_hp=0)
    _hit(ui, pirate, tiger, 5)
    assert _max_hp_note(ui) == ""


# ---------------------------------------------------------------------------
# What the log shows of a monster's resistances and immunities


def _defenses(*damage_types: str) -> list[DamageTypeEntry]:
    return [DamageTypeEntry([DamageType(t) for t in damage_types])]


def _hit_with(ui, source, target, damage_type: DamageType, amount: int = 10):
    """A hit the Apply button counts the target's defenses against."""
    ui._select_character(source)
    ui._set_targets([target])
    ui.damage_type_combo.setCurrentIndex(
        ui.damage_type_combo.findData(damage_type.value)
    )
    ui.damage_input.setText(str(amount))
    ui._apply_damage_checked()
    QApplication.processEvents()


def _defense_notes(ui) -> str:
    """The Tiger's details with only its defenses left."""
    pieces = _details(ui).split(" · ")
    return " · ".join(p for p in pieces if p.startswith(("Resists", "Immune")))


@pytest.mark.parametrize(
    "key, note",
    [
        ("damage_resistances", "Resists Fire"),
        ("damage_immunities", "Immune to Fire"),
    ],
)
def test_a_damage_line_shows_a_defense(limited, key, note):
    ui, pirate, tiger, _ = limited
    tiger[key] = _defenses("Fire")
    _hit_with(ui, pirate, tiger, DamageType.FIRE)
    assert _defense_notes(ui) == note


def test_a_stat_blocks_defenses_are_hidden_until_they_show(limited):
    ui, pirate, tiger, _ = limited
    tiger["damage_resistances"] = _defenses("Fire")
    tiger["damage_immunities"] = _defenses("Poison")
    _hit_with(ui, pirate, tiger, DamageType.COLD)
    assert _defense_notes(ui) == ""
    assert "Fire" not in _poll(ui).body.decode()


def test_each_defense_is_listed_once_in_the_order_it_showed(limited):
    ui, pirate, tiger, _ = limited
    tiger["damage_resistances"] = _defenses("Fire", "Cold")
    tiger["damage_immunities"] = _defenses("Poison")
    for damage_type in (
        DamageType.COLD,
        DamageType.POISON,
        DamageType.FIRE,
        DamageType.COLD,
    ):
        _hit_with(ui, pirate, tiger, damage_type, 2)
    assert _defense_notes(ui) == "Resists Cold, Fire · Immune to Poison"


def test_a_hit_of_several_types_shows_each_defense(limited):
    ui, pirate, tiger, _ = limited
    tiger["damage_resistances"] = _defenses("Fire")
    ui._select_character(pirate)
    ui._set_targets([tiger])
    ui.damage_input.setText("7 sl + 3 fi")
    ui._apply_damage_checked()
    QApplication.processEvents()
    assert _defense_notes(ui) == "Resists Fire"


def test_a_saved_hit_still_shows_a_resistance(limited):
    ui, pirate, tiger, _ = limited
    tiger["damage_resistances"] = _defenses("Fire")
    ui._saved_targets = [tiger]
    _hit_with(ui, pirate, tiger, DamageType.FIRE)
    assert _defense_notes(ui) == "Resists Fire"


def test_a_resistance_shows_alongside_a_vulnerability(limited):
    ui, pirate, tiger, _ = limited
    tiger["damage_resistances"] = _defenses("Fire")
    tiger["damage_vulnerabilities"] = _defenses("Fire")
    _hit_with(ui, pirate, tiger, DamageType.FIRE)
    assert _defense_notes(ui) == "Resists Fire"


def test_a_custom_effects_damage_shows_a_defense(limited):
    ui, pirate, tiger, _ = limited
    tiger["damage_immunities"] = _defenses("Fire")
    ui._select_character(pirate)
    ui._set_targets([tiger])
    ui._apply_custom_effect(CustomEffect("Burn", "", damage=[(10, "Fire")]))
    QApplication.processEvents()
    assert _defense_notes(ui) == "Immune to Fire"


def test_ignoring_defenses_shows_none(limited):
    """The log says plain damage, so that's all the players know."""
    ui, pirate, tiger, _ = limited
    tiger["damage_resistances"] = _defenses("Fire")
    ui._select_character(pirate)
    ui._set_targets([tiger])
    ui.damage_type_combo.setCurrentIndex(
        ui.damage_type_combo.findData(DamageType.FIRE.value)
    )
    ui.damage_input.setText("10")
    ui._apply_damage()
    QApplication.processEvents()
    assert _defense_notes(ui) == ""


def test_petrified_explains_a_resistance_but_not_an_immunity(limited):
    ui, pirate, tiger, _ = limited
    tiger["conditions"].append("Petrified")
    tiger["damage_immunities"] = _defenses("Poison")
    _hit_with(ui, pirate, tiger, DamageType.FIRE)
    assert "(resisted)" in _gm_log(ui)
    _hit_with(ui, pirate, tiger, DamageType.POISON)
    assert _defense_notes(ui) == "Immune to Poison"


@pytest.mark.parametrize(
    "hidden",
    ["Tiger", "Pirate"],
    ids=["the target", "whose turn it is"],
)
def test_a_line_players_cant_read_shows_no_defense(limited, hidden):
    """It's Pirate's turn and the turn's prefix names Pirate, so even a line
    that's only about the Tiger can be private."""
    ui, _, tiger, _ = limited
    tiger["damage_resistances"] = _defenses("Fire")
    (who,) = [c for c in ui.characters if c["name"] == hidden]
    who["conditions"].append("Invisible")
    _hit_with(ui, tiger, tiger, DamageType.FIRE)
    who["conditions"].remove("Invisible")
    ui._refresh_views()
    assert "(resisted)" in _gm_log(ui)
    assert _lines(ui) == []
    assert _defense_notes(ui) == ""


def test_a_hidden_attackers_hit_shows_no_defense(limited):
    ui, _, tiger, bandit = limited
    tiger["damage_resistances"] = _defenses("Fire")
    bandit["conditions"].append("Invisible")
    _hit_with(ui, bandit, tiger, DamageType.FIRE)
    bandit["conditions"].remove("Invisible")
    ui._refresh_views()
    assert _defense_notes(ui) == ""


def test_a_failed_condition_shows_an_immunity(limited):
    ui, _, tiger, _ = limited
    tiger["condition_immunities"] = ["Frightened"]
    ui._give_effect_condition(tiger, CustomEffect("Fear", "Frightened"), "Frightened")
    QApplication.processEvents()
    assert _defense_notes(ui) == "Immune to Frightened"


def test_petrified_explains_immunity_to_poisoned(limited):
    ui, _, tiger, _ = limited
    tiger["conditions"].append("Petrified")
    ui._give_effect_condition(tiger, CustomEffect("Venom", "Poisoned"), "Poisoned")
    QApplication.processEvents()
    assert "is immune to Poisoned" in _gm_log(ui)
    assert _defense_notes(ui) == ""


def test_a_condition_immunity_on_a_hidden_monster_stays_hidden(limited):
    ui, _, tiger, _ = limited
    tiger["condition_immunities"] = ["Frightened"]
    tiger["conditions"].append("Invisible")
    ui._give_effect_condition(tiger, CustomEffect("Fear", "Frightened"), "Frightened")
    tiger["conditions"].remove("Invisible")
    ui._refresh_views()
    assert _defense_notes(ui) == ""


def test_undo_takes_a_defense_back(limited):
    ui, pirate, tiger, _ = limited
    tiger["damage_resistances"] = _defenses("Fire")
    _hit_with(ui, pirate, tiger, DamageType.FIRE)
    ui._undo_last()
    QApplication.processEvents()
    assert _defense_notes(ui) == ""


def test_undo_keeps_the_defenses_shown_before_it(limited):
    ui, pirate, tiger, _ = limited
    tiger["damage_resistances"] = _defenses("Fire", "Cold")
    _hit_with(ui, pirate, tiger, DamageType.FIRE)
    _hit_with(ui, pirate, tiger, DamageType.COLD)
    ui._undo_last()
    QApplication.processEvents()
    assert _defense_notes(ui) == "Resists Fire"


def test_a_fight_left_and_continued_keeps_the_defenses(tmp_path):
    ui = _in_tiger_fight(tmp_path)
    ui.settings.limited_player_view = True
    ui._start_player_server("127.0.0.1")
    tiger = ui.characters[0]
    tiger["damage_resistances"] = _defenses("Fire")
    tiger["condition_immunities"] = ["Frightened"]
    _hit_with(ui, tiger, tiger, DamageType.FIRE)
    ui._give_effect_condition(tiger, CustomEffect("Fear", "Frightened"), "Frightened")
    ui._save_fight_state()
    ui._load_encounter(PIRATE, restart=False)
    _start(ui, 9)
    ui._load_encounter(TIGER, restart=False)
    QApplication.processEvents()
    assert _defense_notes(ui) == "Resists Fire · Immune to Frightened"


def test_restarting_a_fight_forgets_the_defenses(tmp_path):
    ui = _in_tiger_fight(tmp_path)
    ui.settings.limited_player_view = True
    ui._start_player_server("127.0.0.1")
    tiger = ui.characters[0]
    tiger["damage_resistances"] = _defenses("Fire")
    _hit_with(ui, tiger, tiger, DamageType.FIRE)
    ui._load_encounter(TIGER, restart=True)
    _start(ui, 12)
    QApplication.processEvents()
    assert _row_of(ui, "Tiger")["details"] == "0 damage taken"


def test_defenses_go_after_the_ac_and_before_the_speed(limited):
    ui, pirate, tiger, _ = limited
    tiger["ac_above"] = 10
    tiger["damage_immunities"] = _defenses("Fire")
    _hit_with(ui, pirate, tiger, DamageType.FIRE)
    assert _details(ui) == ("0 damage taken · AC > 10 · Immune to Fire · Speed 40 ft.")


def test_a_list_of_defenses_only_breaks_after_a_comma(limited):
    ui, pirate, tiger, _ = limited
    tiger["known_immunities"] = ["Poison", "Charmed"]
    ui._refresh_views()
    assert "Immune\N{NO-BREAK SPACE}to\N{NO-BREAK SPACE}Poison, Charmed" in (
        _row_of(ui, "Tiger")["details"]
    )


@pytest.mark.parametrize("names", [("Tiger",), ("One", "Two")])
def test_a_long_note_wraps_on_the_player_screen(names):
    """Unwrapped, it would make the window wider than the screen."""
    qapp()
    long = "24 damage taken · Max HP 49–64 · Resists Fire, Cold, Lightning" * 3
    health = tuple(PlayerViewHealth(f"{n} {long}", "Healthy", 100, "") for n in names)
    window = PlayerViewWindow(lambda: None)
    window.show_rows("Round 1", [PlayerViewRow("Tiger", long, health, (), "")])
    assert window.minimumSizeHint().width() < 900


def _big_fight_rows() -> list[PlayerViewRow]:
    """As many rows as time_loop_pr_square: four players, two summons (one
    with its stat block out) and three groups of two."""

    def row(name, members=1, turn="", card=()):
        health = tuple(
            PlayerViewHealth(f"{name} {i}", "27 / 27", 100, "") for i in range(members)
        )
        return PlayerViewRow(
            name, "Medium · AC 15 · Speed 30 ft.", health, (), turn, card
        )

    card = ("STR 16 (+3) · DEX 12 (+1)",) + tuple(
        f"Trait {i}. " + "A long sentence about what this trait does. " * 6
        for i in range(4)
    )
    return (
        [row("Hanna", turn="now"), row("Drake", turn="next", card=card)]
        + [row(name) for name in ("Dessie", "Companion", "Maggie", "Thomas")]
        + [row(name, members=2) for name in ("Sentinels", "Officers", "Dogs")]
    )


def test_a_big_fight_shrinks_to_fit_a_1080p_tv():
    """DI-049: no scrolling a TV, so neither growing past the screen nor
    squashing wrapped lines away; the text gets smaller instead."""
    qapp()
    window = PlayerViewWindow(lambda: None)
    window.resize(1920, 1080)
    window.show_rows("Round 1", _big_fight_rows())
    assert window.height() == 1080
    assert window.scale < 1.0
    assert window.needed_height() <= 1080


def test_a_small_fight_keeps_full_size_text():
    qapp()
    window = PlayerViewWindow(lambda: None)
    window.resize(1920, 1080)
    window.show_rows("Round 1", _big_fight_rows()[:4])
    assert window.scale == 1.0


def test_the_player_screen_refits_when_it_moves_to_a_bigger_screen():
    qapp()
    window = PlayerViewWindow(lambda: None)
    window.resize(1920, 1080)
    window.show_rows("Round 1", _big_fight_rows())
    window.show()
    small = window.scale
    window.resize(1920, 2160)
    qapp().processEvents()
    assert window.scale > small
    assert window.needed_height() <= 2160
    window.close()


def test_each_member_of_a_group_has_its_own_defenses(tmp_path):
    def tiger(name):
        combatant = Tiger()
        combatant.set_name(name)
        combatant.initiative_group = "Tigers"
        return combatant

    ui = make_ui(tmp_path, [tiger("One"), tiger("Two")])
    _start(ui, 9)
    ui.settings.limited_player_view = True
    ui._start_player_server("127.0.0.1")
    ui.characters[1]["damage_resistances"] = _defenses("Fire")
    _hit_with(ui, ui.characters[0], ui.characters[1], DamageType.FIRE)
    (row,) = _state(ui)["rows"]
    assert [h["name"].replace("\N{NO-BREAK SPACE}", " ") for h in row["health"]] == [
        "One (Tiger) · 0 damage taken",
        "Two (Tiger) · 5 damage taken · Max HP ≥ 21 · Resists Fire",
    ]


def test_informative_shows_no_defenses(limited):
    ui, pirate, tiger, _ = limited
    tiger["damage_resistances"] = _defenses("Fire")
    _hit_with(ui, pirate, tiger, DamageType.FIRE)
    ui.settings.limited_player_view = False
    ui._refresh_views()
    assert "Resists" not in _row_of(ui, "Tiger")["details"]


def test_a_player_has_no_defense_notes(limited):
    ui, pirate, tiger, _ = limited
    pirate["_is_player"] = True
    pirate["damage_resistances"] = _defenses("Fire")
    _hit_with(ui, tiger, pirate, DamageType.FIRE)
    assert "known_resistances" not in pirate


def test_limited_sends_none_of_a_monsters_hidden_numbers(limited):
    ui, _, tiger, _ = limited
    tiger.update(
        hp=137,
        max_hp=293,
        temp_hp=59,
        ac=471,
        size=CreatureSize.GARGANTUAN,
        speed=613,
        speed_ground_ft=613,
    )
    ui._refresh_views()
    body = _poll(ui).body.decode()
    for secret in ("137", "293", "59", "471", "Gargantuan", "AC"):
        assert secret not in body
    assert _row_of(ui, "Tiger") == {
        "name": "Tiger",
        "details": "0 damage taken · Speed 613 ft.",
        "health": [
            {"name": "Tiger", "text": "Bloodied", "percent": 50, "color": "#e67e22"}
        ],
        "conditions": [],
        "turn": "next",
    }


def test_limited_shows_the_turn_order_and_visible_conditions_still(limited):
    ui, pirate, tiger, bandit = limited
    tiger["conditions"] = ["Prone", "Concentrating", "Bloodied", "Plotting betrayal"]
    ui._refresh_views()
    state = _state(ui)
    assert state["title"] == "Round 1"
    assert _names(state) == ["Pirate", "Tiger", "Bandit (Pirate)"]
    assert [r["turn"] for r in state["rows"]] == ["now", "next", ""]
    assert _row_of(ui, "Tiger")["conditions"] == ["Prone"]


def test_limited_still_hides_a_hidden_monster(limited):
    ui, pirate, tiger, _ = limited
    tiger["conditions"] = ["Invisible"]
    ui._refresh_views()
    before = _poll(ui)
    assert "Tiger" not in before.body.decode()

    _hit(ui, pirate, tiger, 3)
    assert _poll(ui).body == before.body, "Nor does what it takes show"


def test_a_hit_that_doesnt_change_the_word_leaves_the_bar_alone(limited):
    ui, pirate, tiger, _ = limited
    before = _row_of(ui, "Tiger")["health"]
    _hit(ui, pirate, tiger, 3)  # 27 of 30: still Healthy
    assert tiger["hp"] == 27
    assert _row_of(ui, "Tiger")["health"] == before

    _hit(ui, pirate, tiger, 10)  # 17 of 30: Injured
    assert _row_of(ui, "Tiger")["health"] != before


def test_the_log_is_the_same_on_limited(limited):
    ui, pirate, tiger, _ = limited
    _hit(ui, pirate, tiger)
    assert _lines(ui) == [_HIT]

    ui.settings.limited_player_view = False
    ui._refresh_views()
    assert _lines(ui) == [_HIT]


def test_a_hidden_monsters_lines_stay_out_of_the_log_on_limited(limited):
    ui, pirate, tiger, bandit = limited
    tiger["conditions"] = ["Invisible"]
    _hit(ui, tiger, bandit)
    assert "from Tiger" in _gm_log(ui), "The GM's log keeps it"
    assert "Tiger" not in str(_lines(ui))


def test_the_player_screen_shows_the_limited_view_too(limited):
    ui, _, tiger, _ = limited
    tiger["hp"] = 15
    ui._toggle_player_view()
    text = _screen_text(ui)
    assert "Bloodied" in text and "0 damage taken · Speed 40 ft." in text
    assert "15 / 30" not in text and "AC 13" not in text
    ui._toggle_player_view()


def test_the_link_dialog_picks_the_view_and_saves_it(fight, monkeypatch, tmp_path):
    ui, _, tiger, _ = fight
    store = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    ui._settings_store = store
    tiger["hp"] = 15
    ui._refresh_views()
    dlg = open_dialog(monkeypatch, ui._show_player_link_dialog)
    combo = dlg.findChild(QComboBox, "playerViewCombo")
    assert combo.currentText() == "Informative"
    assert _hp(_row_of(ui, "Tiger")) == ["15 / 30"]

    combo.setCurrentText("Limited")
    assert ui.settings.limited_player_view is True
    assert store.value("limited_player_view", type=bool) is True
    assert _hp(_row_of(ui, "Tiger")) == ["Bloodied"], "On the phones straight away"

    dlg = open_dialog(monkeypatch, ui._show_player_link_dialog)
    combo = dlg.findChild(QComboBox, "playerViewCombo")
    assert combo.currentText() == "Limited"
    combo.setCurrentText("Informative")
    assert ui.settings.limited_player_view is False
    assert _hp(_row_of(ui, "Tiger")) == ["15 / 30"]


def test_the_settings_checkbox_changes_the_view_too(fight, monkeypatch):
    ui, _, tiger, _ = fight
    tiger["hp"] = 15
    dlg = open_dialog(monkeypatch, ui._show_settings_dialog)
    dlg.findChild(QCheckBox, "limited_player_view").setChecked(True)
    assert _hp(_row_of(ui, "Tiger")) == ["Bloodied"]

    dlg = open_dialog(monkeypatch, ui._show_player_link_dialog)
    assert dlg.findChild(QComboBox, "playerViewCombo").currentText() == "Limited"


def test_picking_the_view_works_with_the_link_stopped(fight, monkeypatch):
    ui, _, tiger, _ = fight
    ui._player_server.stop()
    tiger["hp"] = 15
    ui._toggle_player_view()
    ui._set_setting("limited_player_view", True)
    assert "Bloodied" in _screen_text(ui)
    ui._toggle_player_view()


# ---------------------------------------------------------------------------
# The encounter log


def _hit(ui, source: dict, target: dict, amount: int = 3):
    ui._select_character(source)
    ui._set_targets([target])
    ui.damage_type_combo.setCurrentIndex(
        ui.damage_type_combo.findData(DamageType.SLASHING.value)
    )
    ui.damage_input.setText(str(amount))
    ui._apply_damage()
    QApplication.processEvents()


def _gm_log(ui) -> str:
    log = ui._read_log()
    events = [event for key in filter(is_round_key, log) for event in log[key]]
    return " ".join(event["text"] for event in events)


def _lines(ui) -> list[str]:
    """Each line a phone is sent: "<turn> | <what happened> | <amount>"."""
    return [
        " | ".join(filter(None, (turn["name"], line["text"], line["amount"])))
        for round_ in _state(ui)["log"]
        for turn in round_["turns"]
        for line in turn["lines"]
    ]


def test_the_log_says_what_happened(fight):
    ui, pirate, tiger, _ = fight
    _hit(ui, pirate, tiger)
    assert _lines(ui) == [_HIT]


def test_a_line_reaches_the_link_without_a_card_changing(fight):
    ui, *_ = fight
    ui._log_event("Pirate ponders", character="Pirate")
    QApplication.processEvents()
    assert _lines(ui) == ["Pirate | Pirate ponders"]


def test_undo_takes_a_line_back_off_the_link(fight):
    ui, pirate, tiger, _ = fight
    _hit(ui, pirate, tiger)
    ui._undo_last()
    QApplication.processEvents()
    assert _lines(ui) == []


def test_the_rounds_stay_in_order_past_nine(fight):
    ui, *_ = fight
    data = ui._read_log()
    data["round_2"] = [{"text": "Second", "public": True}]
    data["round_10"] = [{"text": "Tenth", "public": True}]
    ui._write_log(data)
    ui._refresh_views()
    assert [
        (r["round"], r["turns"][0]["lines"][0]["text"]) for r in _state(ui)["log"]
    ] == [
        (2, "Second"),
        (10, "Tenth"),
    ]


def test_each_round_is_a_heading_over_its_own_lines(fight):
    ui, pirate, tiger, _ = fight
    _hit(ui, pirate, tiger)
    for _ in range(3):
        ui._advance_turn()  # into round 2, which logs its "--- Round 2 ---"
    _hit(ui, pirate, tiger)
    turn = {
        "name": "Pirate",
        "lines": [{"kind": "damage", "text": "Tiger takes", "amount": "3 Slashing"}],
    }
    assert _state(ui)["log"] == [
        {"round": 1, "digest": "3 damage", "turns": [turn]},
        {"round": 2, "digest": "3 damage", "turns": [turn]},
    ]


def test_a_round_nothing_public_happened_in_isnt_listed(fight):
    ui, *_ = fight
    for _ in range(3):
        ui._advance_turn()
    QApplication.processEvents()
    assert _state(ui)["log"] == []


def test_a_line_not_marked_public_stays_private(fight):
    """A fight logged before the link could show it, and plain text from an
    older log still: nobody decided these, so nobody reads them."""
    ui, *_ = fight
    data = ui._read_log()
    data["round_1"] = ["Plain old line", {"text": "Old event", "character": "Tiger"}]
    ui._write_log(data)
    ui._refresh_views()
    assert _lines(ui) == []


def test_a_hidden_monster_stays_out_of_lines_about_others(fight):
    ui, pirate, tiger, bandit = fight
    tiger["conditions"] = ["Invisible"]
    _hit(ui, tiger, bandit)
    assert "from Tiger" in _gm_log(ui), "The GM's log keeps it"
    assert "Tiger" not in str(_lines(ui))


def test_a_hidden_monsters_turn_stays_out_of_the_prefix(fight):
    ui, pirate, tiger, _ = fight
    tiger["visibility_states"] = ["Hidden"]
    ui._advance_turn()
    ui._log_event("Pirate uses Reaction", character=pirate["name"])
    QApplication.processEvents()
    assert "Reaction" in _gm_log(ui)
    assert not [line for line in _lines(ui) if "Reaction" in line]


def test_a_hidden_groups_turn_stays_out_of_the_prefix(tmp_path):
    def tiger(name):
        combatant = Tiger()
        combatant.set_name(name)
        combatant.initiative_group = "Tigers"
        return combatant

    ui = make_ui(tmp_path, [tiger("One"), tiger("Two")])
    _start(ui, 9)
    one, two = ui.characters
    ui._start_player_server("127.0.0.1")
    one["conditions"] = ["Invisible"]
    two["conditions"] = ["Invisible"]
    ui._log_event("Something stirs")
    QApplication.processEvents()
    assert _lines(ui) == []

    two["conditions"] = []  # one they can see is enough
    ui._log_event("A tiger growls")
    QApplication.processEvents()
    assert _lines(ui) == ["Tigers | A tiger growls"]


def test_going_hidden_isnt_announced(fight):
    ui, _, tiger, _ = fight
    ui._select_character(tiger)
    ui.visibility_combo.setCurrentText("Invisible")
    ui._add_visibility()
    QApplication.processEvents()
    assert "gains Invisible" in _gm_log(ui)
    assert _lines(ui) == []


@pytest.mark.parametrize("state", ["Invisible", "Half Cover", "Lightly Obscured"])
def test_a_monsters_visibility_stays_out_of_the_log(fight, state):
    """The page doesn't show it, and losing Invisible says how it was hidden."""
    ui, _, tiger, _ = fight
    ui._select_character(tiger)
    ui.visibility_combo.setCurrentText(state)
    ui._add_visibility()
    ui._remove_visibility()
    QApplication.processEvents()
    assert f"loses {state}" in _gm_log(ui)
    assert _lines(ui) == []


def test_a_players_visibility_is_in_the_log(fight):
    ui, pirate, *_ = fight
    pirate["_is_player"] = True
    ui._select_character(pirate)
    ui.visibility_combo.setCurrentText("Invisible")
    ui._add_visibility()
    QApplication.processEvents()
    assert _lines(ui) == ["Pirate | Pirate gains Invisible"]


def test_a_newcomer_isnt_announced_before_it_can_be_hidden(fight):
    ui, *_ = fight
    ui._add_ad_hoc_combatant("Assassin in the rafters")
    QApplication.processEvents()
    assert "Assassin" in _gm_log(ui)
    assert _lines(ui) == []


def test_nothing_from_before_the_fight_reaches_the_link(tmp_path):
    ui = make_ui(tmp_path, [Pirate()])
    ui._start_player_server("127.0.0.1")
    ui._add_ad_hoc_combatant("Assassin in the rafters")
    ui._log_event("Something before the fight")
    QApplication.processEvents()
    assert "Something before" in _gm_log(ui)
    assert _state(ui) == WAITING

    _start(ui, 15, 10)
    QApplication.processEvents()
    assert _lines(ui) == []


def test_the_fights_title_stays_off_the_link(tmp_path, say_yes):
    ui = _in_tiger_fight(tmp_path)
    ui._start_player_server("127.0.0.1")
    tiger = ui.characters[0]
    _hit(ui, tiger, tiger)
    ui._end_encounter()
    ui._load_encounter(TIGER, restart=False)
    QApplication.processEvents()
    assert "ended" in _gm_log(ui)
    assert len(_lines(ui)) == 1 and "ended" not in _lines(ui)[0]


def test_a_line_about_a_hidden_monster_is_private_even_if_it_doesnt_name_it(fight):
    ui, _, tiger, _ = fight
    tiger["conditions"] = ["Invisible"]
    ui._log_event("Something unseen", note_turn=False, character=tiger["name"])
    QApplication.processEvents()
    assert _lines(ui) == []


def test_two_monsters_of_one_name_keep_their_private_conditions(tmp_path):
    ui = make_ui(tmp_path, [Tiger(), Tiger()])
    _start(ui, 15, 10)
    ui._start_player_server("127.0.0.1")
    ui.characters[1]["conditions"] = ["Plotting betrayal"]
    ui._log_event(
        "Tiger's Plotting betrayal expires", note_turn=False, character="Tiger"
    )
    QApplication.processEvents()
    assert _lines(ui) == []


def _effect(name: str) -> dict:
    return {"name": name, "concentration": True, "applied": [], "time_left": 6}


def _next_round(ui, tiger, entry):
    for _ in range(3):
        ui._advance_turn()


@pytest.mark.parametrize(
    "end",
    [
        lambda ui, tiger, entry: ui._remove_active_spell(tiger, entry),
        lambda ui, tiger, entry: ui._end_concentration_spells(tiger),
        lambda ui, tiger, entry: ui._start_concentration(tiger, "Secret pact"),
        _next_round,
    ],
    ids=["dismissed", "concentration lost", "new concentration", "ran out"],
)
def test_a_monsters_effect_ending_stays_out_of_the_log(fight, end):
    """By then the condition's gone, or was never on it: only the call says what
    the line is about."""
    ui, _, tiger, _ = fight
    entry = _effect("Plotting betrayal")
    tiger["active_spells"] = [entry]
    end(ui, tiger, entry)
    QApplication.processEvents()
    assert "Plotting betrayal" in _gm_log(ui)
    assert "Plotting betrayal" not in str(_lines(ui))
    assert "Secret pact" not in str(_lines(ui))


def test_an_effect_ending_on_another_monster_stays_out_of_the_log(fight):
    ui, _, tiger, bandit = fight
    tiger["active_spells"] = [
        {
            "name": "Whispered order",
            "ends_with_conditions": True,
            "applied": [{"target": bandit["name"], "condition": "Whispered order"}],
        }
    ]
    bandit["conditions"] = ["Whispered order"]
    ui._remove_condition_from(bandit, "Whispered order")
    QApplication.processEvents()
    assert "Tiger's Whispered order ends" in _gm_log(ui)
    assert _lines(ui) == []


def test_a_players_effect_ending_is_in_the_log(fight):
    ui, pirate, *_ = fight
    pirate["_is_player"] = True
    entry = _effect("Bless")
    pirate["active_spells"] = [entry]
    ui._remove_active_spell(pirate, entry)
    QApplication.processEvents()
    assert _lines(ui) == ["Pirate | Pirate's Bless ends early"]


@pytest.mark.parametrize("kept", [True, False])
def test_a_monsters_concentration_stays_out_of_the_log(fight, kept):
    ui, _, tiger, _ = fight
    tiger["conditions"] = ["Concentrating"]
    ui._settle_concentration(tiger, 10, kept, 15)
    QApplication.processEvents()
    assert "concentration (DC 10, rolled 15)" in _gm_log(ui)
    assert _lines(ui) == []


def test_a_players_concentration_is_in_the_log(fight):
    ui, pirate, *_ = fight
    pirate["_is_player"] = True
    pirate["conditions"] = ["Concentrating"]
    ui._settle_concentration(pirate, 10, True, 15)
    QApplication.processEvents()
    assert _lines(ui) == ["Pirate | Pirate keeps concentration (DC 10, rolled 15)"]


def _save_against(ui: CombatAppQt, target: dict, effect: CustomEffect):
    """target's save against effect, rolled and logged as the window's Apply
    rolls it (combat/fight/effect_saves.py), then drawn."""
    step = window_step(ui)
    hooks = WindowApplyHooks(ui, step)
    ask = ui.settings.ask_triggers
    save_against_effect(step, target, effect, None, hooks, ask=ask)
    show_step(ui, step.result)


def test_a_save_against_a_private_effect_stays_out_of_the_log(fight):
    ui, _, tiger, _ = fight
    effect = CustomEffect("Secret pact", "Bound by pact", ability=Ability.WISDOM, dc=30)
    _save_against(ui, tiger, effect)
    QApplication.processEvents()
    assert "against Secret pact" in _gm_log(ui)
    assert _lines(ui) == []


@pytest.mark.parametrize("condition", ["", "Prone"])
def test_a_save_against_a_visible_effect_is_in_the_log(fight, condition):
    ui, _, tiger, _ = fight
    _save_against(
        ui, tiger, CustomEffect("Fireball", condition, ability=Ability.DEXTERITY, dc=30)
    )
    QApplication.processEvents()
    assert "against Fireball" in _lines(ui)[0]


def test_casting_is_public_but_the_badge_it_leaves_isnt(fight):
    ui, _, tiger, _ = fight
    ui._log_event("Tiger casts Mage Armor", character=tiger["name"])
    ui._add_condition_to(tiger, "Mage Armor")
    QApplication.processEvents()
    assert "gains Mage Armor" in _gm_log(ui)
    assert _lines(ui) == ["Pirate | Tiger casts Mage Armor"]


def test_a_line_from_while_it_was_hidden_stays_private_after_the_reveal(fight):
    ui, _, tiger, bandit = fight
    tiger["conditions"] = ["Invisible"]
    _hit(ui, tiger, bandit)
    tiger["conditions"] = []
    ui._refresh_views()
    assert "Tiger" not in str(_lines(ui))


def test_a_line_they_already_read_stays_when_the_monster_hides(fight):
    ui, pirate, tiger, _ = fight
    _hit(ui, pirate, tiger)
    tiger["conditions"] = ["Invisible"]
    ui._refresh_views()
    assert len(_lines(ui)) == 1


@pytest.mark.parametrize("condition", ["Plotting betrayal", "Concentrating", "Bless"])
def test_a_monsters_private_conditions_stay_out_of_the_log(fight, condition):
    ui, _, tiger, _ = fight
    ui._add_condition_to(tiger, condition)
    ui._remove_condition_from(tiger, condition)
    QApplication.processEvents()
    assert condition in _gm_log(ui)
    assert _lines(ui) == []


def test_a_private_condition_expiring_stays_out_of_the_log(fight):
    """This line has no condition in its data: only its text names it."""
    ui, _, tiger, _ = fight
    tiger["conditions"].append("Plotting betrayal")
    ui._log_event(
        "Tiger's Plotting betrayal expires", note_turn=False, character="Tiger"
    )
    QApplication.processEvents()
    assert _lines(ui) == []


def test_a_monsters_visible_conditions_are_in_the_log(fight):
    ui, _, tiger, _ = fight
    ui._add_condition_to(tiger, "Prone")
    ui._remove_condition_from(tiger, "Prone")
    QApplication.processEvents()
    log = _lines(ui)
    assert len(log) == 2
    assert "Tiger gains Prone" in log[0]
    assert "Tiger loses Prone" in log[1]


def test_a_monster_gaining_bloodied_is_in_the_log_but_not_losing_it(fight):
    ui, _, tiger, _ = fight
    ui._add_condition_to(tiger, "Bloodied")
    ui._remove_condition_from(tiger, "Bloodied")
    QApplication.processEvents()
    log = _lines(ui)
    assert len(log) == 1
    assert "Tiger gains Bloodied" in log[0]


def test_a_players_own_custom_condition_is_in_the_log(fight):
    ui, pirate, *_ = fight
    pirate["_is_player"] = True
    ui._add_condition_to(pirate, "Inspired by a song")
    QApplication.processEvents()
    assert "Pirate gains Inspired by a song" in _lines(ui)[0]


# ---------------------------------------------------------------------------
# Keeping it current


def test_the_fight_reaches_the_link_by_itself(fight):
    ui, pirate, tiger, bandit = fight
    ui._select_character(pirate)
    ui._select_target_character(tiger)
    ui.damage_type_combo.setCurrentIndex(
        ui.damage_type_combo.findData(DamageType.SLASHING.value)
    )
    ui.damage_input.setText("20")
    ui._apply_damage()
    QApplication.processEvents()
    assert _hp(_state(ui)["rows"][1]) == ["10 / 30"]

    ui._undo_last()
    QApplication.processEvents()
    assert _hp(_state(ui)["rows"][1]) == ["30 / 30"]

    tiger["conditions"].append("Prone")
    ui._rebuild_card(tiger)
    QApplication.processEvents()
    assert _state(ui)["rows"][1]["conditions"] == ["Prone"]

    ui._advance_turn()
    QApplication.processEvents()
    assert [r["turn"] for r in _state(ui)["rows"]] == ["", "now", "next"]

    ui._advance_turn()
    ui._advance_turn()
    QApplication.processEvents()
    assert _state(ui)["title"] == "Round 2"


def test_starting_the_link_shows_the_fight_as_it_is_now(fight):
    ui, _, tiger, _ = fight
    ui._player_server.stop()
    tiger["hp"] = 15
    ui._refresh_views()
    ui._start_player_server("127.0.0.1")
    assert _hp(_state(ui)["rows"][1]) == ["15 / 30"]


def test_before_the_fight_the_link_waits(tmp_path):
    ui = make_ui(tmp_path, [Pirate()])
    ui._start_player_server("127.0.0.1")
    assert _state(ui) == WAITING


def test_nothing_listens_until_the_gm_starts_it(tmp_path):
    ui = make_ui(tmp_path, [Pirate()])
    assert not ui._player_server.running
    assert ui._player_server.url is None
    assert not [t for t in threading.enumerate() if t.name == "player-server"]


def _screen_text(ui) -> str:
    """The Player Screen's title and rows. Not findChildren: the rows it
    replaced stay children until Qt's event loop deletes them."""
    view = ui._player_view
    rows = [
        view._rows_layout.itemAt(i).widget() for i in range(view._rows_layout.count())
    ]
    labels = [view._title] + [l for row in rows for l in row.findChildren(QLabel)]
    bars = [bar for row in rows for bar in row.findChildren(QProgressBar)]
    return " ".join([l.text() for l in labels] + [bar.format() for bar in bars])


def test_the_screen_and_the_link_dont_need_each_other(fight):
    ui, _, tiger, bandit = fight
    ui._toggle_player_view()
    tiger["hp"] = 15
    ui._refresh_views()
    assert _hp(_state(ui)["rows"][1]) == ["15 / 30"]
    assert "15 / 30" in _screen_text(ui)

    ui._toggle_player_view()  # closed: the link carries on
    assert ui._player_view is None
    bandit["hp"] = 1
    ui._refresh_views()
    assert _hp(_state(ui)["rows"][2]) == ["1 / 33"]

    ui._toggle_player_view()  # stopped: the screen carries on, nothing's published
    ui._player_server.stop()
    published = ui._player_server.feed.latest()
    tiger["hp"] = 30
    ui._refresh_views()
    assert "30 / 30" in _screen_text(ui) and "15 / 30" not in _screen_text(ui)
    assert ui._player_server.feed.latest() == published
    ui._toggle_player_view()


# ---------------------------------------------------------------------------
# Leaving and loading encounters


def _in_tiger_fight(tmp_path) -> CombatAppQt:
    ui = _campaign_ui(tmp_path)
    ui._load_encounter(TIGER, restart=False)
    _start(ui, 12)
    QApplication.processEvents()  # no refresh left pending to hide a missing one
    return ui


def test_end_encounter_clears_the_player_screen(tmp_path, say_yes):
    """DI-029: it stayed on the last round, monsters included."""
    ui = _in_tiger_fight(tmp_path)
    ui._toggle_player_view()
    assert "Round 1" in _screen_text(ui) and "Tiger" in _screen_text(ui)
    ui._end_encounter()
    assert _screen_text(ui) == "Waiting for the fight to start"
    ui._toggle_player_view()


def test_end_encounter_clears_the_link(tmp_path, say_yes):
    ui = _in_tiger_fight(tmp_path)
    ui._start_player_server("127.0.0.1")
    assert _names(_state(ui)) == ["Tiger"]
    ui._end_encounter()
    assert _state(ui) == WAITING


def test_load_encounter_takes_the_last_fight_off_the_link(tmp_path):
    ui = _in_tiger_fight(tmp_path)
    ui._start_player_server("127.0.0.1")
    ui._load_encounter(PIRATE, restart=False)
    QApplication.processEvents()
    assert _state(ui) == WAITING
    _start(ui, 9)
    QApplication.processEvents()
    assert _names(_state(ui)) == ["Pirate"]


def test_loading_a_fight_in_progress_shows_it_on_the_link(tmp_path):
    ui = _in_tiger_fight(tmp_path)
    tiger = ui.characters[0]
    ui._select_character(tiger)
    ui._select_target_character(tiger)
    ui.damage_type_combo.setCurrentIndex(
        ui.damage_type_combo.findData(DamageType.SLASHING.value)
    )
    ui.damage_input.setText("1")
    ui._apply_damage()
    ui._advance_turn()  # round 2, with one combatant
    ui._load_encounter(PIRATE, restart=False)
    ui._start_player_server("127.0.0.1")
    QApplication.processEvents()
    assert _state(ui) == WAITING

    ui._load_encounter(TIGER, restart=False)
    QApplication.processEvents()
    state = _state(ui)
    assert state["title"] == "Round 2"
    assert _names(state) == ["Tiger"]


# ---------------------------------------------------------------------------
# The HTTP side


def test_a_repeated_poll_gets_304_until_something_changes(fight):
    ui, _, tiger, _ = fight
    first = _poll(ui)
    assert first.status == 200
    etag = first.headers["ETag"]

    again = _poll(ui, etag)
    assert again.status == 304
    assert again.body == b""

    tiger["hp"] = 15
    ui._refresh_views()
    changed = _poll(ui, etag)
    assert changed.status == 200
    assert changed.headers["ETag"] != etag
    assert b"15 / 30" in changed.body


def test_state_is_never_cached_and_says_its_json(fight):
    ui, *_ = fight
    reply = _poll(ui)
    assert reply.headers["Cache-Control"] == "no-store"
    assert reply.headers["Content-Type"].startswith("application/json")
    assert _poll(ui, reply.headers["ETag"]).headers["Cache-Control"] == "no-store"


def test_the_page_is_served_at_the_root(fight):
    ui, *_ = fight
    reply = _ask(_port(ui._player_server), "/")
    assert reply.status == 200
    assert reply.headers["Content-Type"].startswith("text/html")
    assert reply.body == PAGE.read_bytes()


def test_the_page_is_read_once_when_the_server_starts(fight, monkeypatch, tmp_path):
    ui, *_ = fight
    monkeypatch.setattr(player_server, "_PAGE_PATH", tmp_path / "gone.html")
    assert _ask(_port(ui._player_server), "/").body == PAGE.read_bytes()


def test_a_tracking_parameter_on_the_link_changes_nothing(fight):
    ui, *_ = fight
    port = _port(ui._player_server)
    assert _ask(port, "/?fbclid=abc").body == PAGE.read_bytes()
    assert _ask(port, "/state?x=1").body == _poll(ui).body
    assert _ask(port, "/requirements.txt?x=1").status == 404


@pytest.mark.parametrize(
    "path",
    [
        "/nope",
        "/../requirements.txt",
        "/%2e%2e/requirements.txt",
        "/requirements.txt",
        "/player_page.html",
        "/player_server.py",
        "/combat/ui/player_view.py",
        "/campaigns/curse_of_the_lich/player_logs/main_party.json",
        "/index.html",
        "/state/",
        "/state.json",
    ],
)
def test_nothing_else_is_served(fight, path):
    ui, *_ = fight
    reply = _ask(_port(ui._player_server), path)
    assert reply.status == 404
    assert b"PyQt6" not in reply.body and b"import" not in reply.body


@pytest.mark.parametrize("method", ["POST", "PUT", "DELETE", "PATCH"])
@pytest.mark.parametrize("path", ["/", "/state"])
def test_it_cant_be_written_to(fight, method, path):
    ui, *_ = fight
    before = _poll(ui).body
    assert _ask(_port(ui._player_server), path, method).status in (405, 501)
    assert _poll(ui).body == before


def test_polls_print_nothing(fight, capfd):
    ui, *_ = fight
    _poll(ui)
    _ask(_port(ui._player_server), "/nope")
    _ask(_port(ui._player_server), "/state", "POST")
    captured = capfd.readouterr()
    assert (captured.out, captured.err) == ("", "")


@pytest.mark.parametrize(
    "error, printed", [(ConnectionResetError(), False), (ValueError("a bug"), True)]
)
def test_a_dropped_phone_is_quiet_but_a_bug_is_not(fight, capsys, error, printed):
    ui, *_ = fight
    http_server = ui._player_server._http
    try:
        raise error
    except Exception:  # handle_error reads the exception being handled
        http_server.handle_error(None, ("127.0.0.1", 1))
    assert bool(capsys.readouterr().err) == printed


def test_a_client_that_goes_quiet_doesnt_keep_its_thread(fight, monkeypatch):
    ui, *_ = fight
    timeout = player_server._Handler.timeout
    assert timeout is not None and 0 < timeout <= 10
    monkeypatch.setattr(player_server._Handler, "timeout", 0.2)
    address = ("127.0.0.1", _port(ui._player_server))
    with socket.create_connection(address, timeout=5) as quiet:
        assert quiet.recv(1) == b"", "The server hangs up on it"


def test_its_threads_die_with_the_app(fight):
    ui, *_ = fight
    _poll(ui)
    (thread,) = [t for t in threading.enumerate() if t.name == "player-server"]
    assert thread.daemon
    assert ui._player_server._http.daemon_threads


def test_starting_needs_no_reverse_dns(monkeypatch):
    def refuse(*args):
        raise AssertionError("a reverse DNS lookup can freeze the window")

    monkeypatch.setattr(socket, "getfqdn", refuse)
    server = PlayerServer()
    server.start("127.0.0.1", 0)
    assert server.running


# ---------------------------------------------------------------------------
# Starting and stopping


def test_stop_closes_the_port_and_it_can_start_again(fight):
    ui, *_ = fight
    server = ui._player_server
    port = _port(server)
    server.stop()
    assert not server.running and server.url is None and server.host is None
    with pytest.raises(OSError):
        _ask(port)
    server.stop()  # twice is fine

    ui._start_player_server("127.0.0.1")
    assert _state(ui)["title"] == "Round 1"


@pytest.mark.skipif(
    os.name != "nt",
    reason="Without reuse-address, POSIX holds a closed port for a minute",
)
def test_a_stopped_server_can_have_its_port_back(fight):
    ui, *_ = fight
    server = ui._player_server
    port = _port(server)
    _poll(ui)
    server.stop()
    server.start("127.0.0.1", port)
    assert _port(server) == port
    assert _state(ui)["title"] == "Round 1"


def test_the_real_port_is_the_one_links_rely_on():
    assert PLAYER_PORT == 8765


def test_a_busy_port_is_a_plain_error():
    with socket.socket() as taken:
        taken.bind(("127.0.0.1", 0))
        taken.listen()
        port = taken.getsockname()[1]
        server = PlayerServer()
        with pytest.raises(PlayerServerError) as caught:
            server.start("127.0.0.1", port)
    assert str(caught.value) == (
        f"Port {port} is already in use on 127.0.0.1, so the link couldn't "
        "start. Is another copy of the combat app running?"
    )
    assert not server.running and server.url is None


def test_a_second_copy_of_the_app_cant_share_the_port():
    """allow_reuse_address would let it, on Windows, and a busy port would look
    like a working one."""
    first = PlayerServer()
    first.start("127.0.0.1", 0)
    port = _port(first)
    second = PlayerServer()
    with pytest.raises(PlayerServerError):
        second.start("127.0.0.1", port)
    assert not second.running
    assert _ask(port).status == 200


def test_any_other_failure_is_a_plain_error_too(monkeypatch, tmp_path):
    monkeypatch.setattr(player_server, "_PAGE_PATH", tmp_path / "gone.html")
    server = PlayerServer()
    with pytest.raises(PlayerServerError, match="The link couldn't start"):
        server.start("127.0.0.1", 0)
    assert not server.running


# ---------------------------------------------------------------------------
# The feed


def test_the_etag_hashes_the_content():
    feed = PlayerFeed()
    feed.publish("Round 1", [{"name": "Tiger"}])
    _, etag = feed.latest()
    feed.publish("Round 2", [{"name": "Tiger"}])
    _, other = feed.latest()
    feed.publish("Round 1", [{"name": "Tiger"}])
    assert other != etag
    assert feed.latest()[1] == etag, "The same content is the same ETag"
    assert re.fullmatch(r'"[^"]{16,}"', etag), "A quoted ETag, not a small counter"


def test_the_feed_keeps_finished_bytes_not_the_rows_it_was_given():
    feed = PlayerFeed()
    rows: list[dict] = [{"name": "Tiger"}]
    feed.publish("Round 1", rows)
    before = feed.latest()
    rows[0]["hp"] = 30
    rows.append({"name": "Hidden"})
    assert feed.latest() == before
    assert isinstance(before[0], bytes)


def test_the_server_never_imports_the_combatants_or_qt():
    tree = ast.parse(Path(player_server.__file__).read_text(encoding="utf-8"))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported |= {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            imported.add("." * node.level + (node.module or ""))
    roots = {name.split(".")[0] for name in imported}
    assert roots <= {
        "collections",
        "errno",
        "hashlib",
        "http",
        "ipaddress",
        "json",
        "pathlib",
        "socket",
        "socketserver",
        "sys",
        "threading",
    }, "the standard library only"


# ---------------------------------------------------------------------------
# Which address to offer


def test_addresses_rank_wifi_first():
    addresses = [
        "172.22.80.1",  # WSL
        "10.5.0.2",  # a VPN
        "192.168.0.143",
        "172.31.0.9",
        "10.0.0.7",
    ]
    assert rank_addresses(addresses) == [
        "192.168.0.143",
        "10.5.0.2",
        "10.0.0.7",
        "172.22.80.1",
        "172.31.0.9",
    ]


def test_a_tailscale_address_is_offered_after_every_other_kind():
    addresses = ["100.101.102.103", "172.22.80.1", "10.5.0.2", "192.168.0.143"]
    assert rank_addresses(addresses) == [
        "192.168.0.143",
        "10.5.0.2",
        "172.22.80.1",
        "100.101.102.103",
    ]


def test_ranking_keeps_the_given_order_within_a_kind():
    assert rank_addresses(["192.168.56.1", "192.168.0.143"]) == [
        "192.168.56.1",
        "192.168.0.143",
    ]


@pytest.mark.parametrize(
    "address",
    [
        "169.254.13.37",  # no network was found
        "127.0.0.1",
        "0.0.0.0",
        "8.8.8.8",  # public: that would face the internet
        "172.15.255.255",  # just outside 172.16-31
        "172.32.0.1",
        "100.63.255.255",  # just outside Tailscale's 100.64-127
        "100.128.0.0",
        "fe80::1",
    ],
)
def test_ranking_drops_what_players_cant_or_shouldnt_reach(address):
    assert rank_addresses([address, "192.168.0.143"]) == ["192.168.0.143"]


def test_ranking_drops_repeats():
    assert rank_addresses(["10.0.0.7", "10.0.0.7"]) == ["10.0.0.7"]


def test_lan_addresses_offers_the_way_out_and_the_adapters_ranked(monkeypatch):
    def adapter(address: str):
        return (socket.AF_INET, socket.SOCK_STREAM, 0, "", (address, 0))

    monkeypatch.setattr(socket.socket, "connect", lambda self, address: None)
    monkeypatch.setattr(socket.socket, "getsockname", lambda self: ("10.5.0.2", 50000))
    monkeypatch.setattr(
        socket,
        "getaddrinfo",
        lambda *a: [
            adapter("172.22.80.1"),
            adapter("192.168.0.143"),
            adapter("169.254.13.37"),
        ],
    )
    assert lan_addresses() == ["192.168.0.143", "10.5.0.2", "172.22.80.1"]


def test_lan_addresses_survives_a_pc_with_no_network(monkeypatch):
    def fail(*args):
        raise OSError("no network")

    monkeypatch.setattr(socket, "getaddrinfo", fail)
    monkeypatch.setattr(socket.socket, "connect", fail)
    assert lan_addresses() == []


# ---------------------------------------------------------------------------
# The Player Link dialog


def _button(parent, text: str) -> QPushButton:
    return next(b for b in parent.findChildren(QPushButton) if b.text() == text)


def _link(dlg) -> str:
    return dlg.findChild(QLabel, "playerLink").text()


def _message(dlg) -> str:
    return dlg.findChild(QLabel, "playerLinkMessage").text()


def test_the_button_starts_the_link_and_shows_it(tmp_path, monkeypatch):
    ui = make_ui(tmp_path, [Pirate()])
    dlg = open_dialog(monkeypatch, _button(ui._window, "Player Link").click)
    assert ui._player_server.running
    assert ui._player_server.host == "127.0.0.1"
    assert _link(dlg) == ui._player_server.url
    assert _link(dlg).startswith("http://127.0.0.1:")
    assert _message(dlg) == ""
    assert _state(ui) == WAITING
    combo = dlg.findChild(QComboBox)
    assert [combo.itemText(i) for i in range(combo.count())] == [
        "127.0.0.1",
        "localhost",
    ]


def test_copy_puts_the_link_on_the_clipboard(tmp_path, monkeypatch):
    ui = make_ui(tmp_path, [Pirate()])
    dlg = open_dialog(monkeypatch, ui._show_player_link_dialog)
    _button(dlg, "Copy").click()
    clipboard = QApplication.clipboard()
    assert clipboard is not None and clipboard.text() == ui._player_server.url
    assert _message(dlg) == "Link copied."


def test_the_main_window_says_the_link_is_on_until_its_stopped(tmp_path, monkeypatch):
    ui = make_ui(tmp_path, [Pirate()])
    dlg = open_dialog(monkeypatch, _button(ui._window, "Player Link").click)
    _button(dlg, "Close").click()
    assert ui._player_server.running
    assert _button(ui._window, "Player Link (on)") is ui._player_link_btn

    dlg = open_dialog(monkeypatch, ui._player_link_btn.click)
    _button(dlg, "Stop").click()
    assert not ui._player_server.running
    assert _button(ui._window, "Player Link") is ui._player_link_btn


def test_closing_leaves_it_running_and_reopening_shows_the_same_link(
    tmp_path, monkeypatch
):
    ui = make_ui(tmp_path, [Pirate()])
    dlg = open_dialog(monkeypatch, ui._show_player_link_dialog)
    url = ui._player_server.url
    _button(dlg, "Close").click()
    assert ui._player_server.url == url
    assert _ask(_port(ui._player_server)).status == 200

    dlg = open_dialog(monkeypatch, ui._show_player_link_dialog)
    assert ui._player_server.url == url, "On port 0, a restart would change it"
    assert _link(dlg) == url


def test_reopening_shows_the_running_address_not_the_best_one(tmp_path, monkeypatch):
    ui = make_ui(tmp_path, [Pirate()])
    dlg = open_dialog(monkeypatch, ui._show_player_link_dialog)
    dlg.findChild(QComboBox).setCurrentText("localhost")
    url = ui._player_server.url
    dlg = open_dialog(monkeypatch, ui._show_player_link_dialog)
    assert dlg.findChild(QComboBox).currentText() == "localhost"
    assert ui._player_server.url == url


def test_stop_ends_it_and_the_button_starts_it_again(tmp_path, monkeypatch):
    ui = make_ui(tmp_path, [Pirate()])
    dlg = open_dialog(monkeypatch, ui._show_player_link_dialog)
    port = _port(ui._player_server)
    _button(dlg, "Stop").click()
    assert not ui._player_server.running
    assert ui._status_label.text() == "Player link stopped."
    with pytest.raises(OSError):
        _ask(port)

    dlg = open_dialog(monkeypatch, ui._show_player_link_dialog)
    assert ui._player_server.running
    assert _link(dlg) == ui._player_server.url


def test_a_restart_goes_back_to_the_address_the_gm_picked(tmp_path, monkeypatch):
    """Or phones on that link would stay on Lost connection, and the link would
    be back on the address the GM had rejected."""
    ui = make_ui(tmp_path, [Pirate()])
    dlg = open_dialog(monkeypatch, ui._show_player_link_dialog)
    dlg.findChild(QComboBox).setCurrentText("localhost")
    _button(dlg, "Stop").click()

    dlg = open_dialog(monkeypatch, ui._show_player_link_dialog)
    assert ui._player_server.host == "localhost"
    assert dlg.findChild(QComboBox).currentText() == "localhost"
    assert _link(dlg).startswith("http://localhost:")


def test_a_restart_takes_the_best_address_if_the_picked_one_is_gone(
    tmp_path, monkeypatch
):
    ui = make_ui(tmp_path, [Pirate()])
    dlg = open_dialog(monkeypatch, ui._show_player_link_dialog)
    dlg.findChild(QComboBox).setCurrentText("localhost")
    _button(dlg, "Stop").click()

    monkeypatch.setattr(dialogs_mixin, "lan_addresses", lambda: ["127.0.0.1"])
    dlg = open_dialog(monkeypatch, ui._show_player_link_dialog)
    assert ui._player_server.host == "127.0.0.1"


def test_picking_another_address_moves_the_link(tmp_path, monkeypatch):
    ui = make_ui(tmp_path, [Pirate()])
    dlg = open_dialog(monkeypatch, ui._show_player_link_dialog)
    old_port = _port(ui._player_server)
    dlg.findChild(QComboBox).setCurrentText("localhost")
    assert ui._player_server.host == "localhost"
    assert _link(dlg) == ui._player_server.url
    assert _link(dlg).startswith("http://localhost:")
    assert _ask(_port(ui._player_server)).status == 200
    with pytest.raises(OSError):
        _ask(old_port)


def test_a_running_address_the_pc_no_longer_lists_is_still_shown(tmp_path, monkeypatch):
    ui = make_ui(tmp_path, [Pirate()])
    open_dialog(monkeypatch, ui._show_player_link_dialog)
    url = ui._player_server.url
    monkeypatch.setattr(dialogs_mixin, "lan_addresses", lambda: ["localhost"])
    dlg = open_dialog(monkeypatch, ui._show_player_link_dialog)
    assert dlg.findChild(QComboBox).currentText() == "127.0.0.1"
    assert ui._player_server.url == url


def test_a_busy_port_is_said_in_the_dialog(tmp_path, monkeypatch):
    ui = make_ui(tmp_path, [Pirate()])
    with socket.socket() as taken:
        taken.bind(("127.0.0.1", 0))
        taken.listen()
        port = taken.getsockname()[1]
        monkeypatch.setattr(turn_panel_mixin, "PLAYER_PORT", port)
        dlg = open_dialog(monkeypatch, ui._show_player_link_dialog)
    assert f"Port {port} is already in use" in _message(dlg)
    assert "Traceback" not in _message(dlg) and "Error" not in _message(dlg)
    assert _link(dlg) == "Not running"
    assert not _button(dlg, "Stop").isEnabled()
    assert not _button(dlg, "Copy").isEnabled()
    assert not ui._player_server.running
    assert ui._player_link_btn.text() == "Player Link"

    # The port's free now: picking an address tries again.
    monkeypatch.setattr(turn_panel_mixin, "PLAYER_PORT", 0)
    dlg.findChild(QComboBox).setCurrentText("localhost")
    assert ui._player_server.running
    assert _message(dlg) == ""
    assert _button(dlg, "Stop").isEnabled() and _button(dlg, "Copy").isEnabled()


def test_with_no_network_it_says_so(tmp_path, monkeypatch):
    monkeypatch.setattr(dialogs_mixin, "lan_addresses", lambda: [])
    ui = make_ui(tmp_path, [Pirate()])
    dlg = open_dialog(monkeypatch, ui._show_player_link_dialog)
    assert _link(dlg) == "Not running"
    assert "No network found" in _message(dlg)
    assert not ui._player_server.running
    assert not dlg.findChild(QComboBox).isEnabled()


# ---------------------------------------------------------------------------
# The page (read, not run: a browser would have to run it)


def _page() -> str:
    return PAGE.read_text(encoding="utf-8")


def test_the_page_needs_nothing_from_the_internet():
    page = _page()
    assert not re.search(r"https?:|[\"'(]//|<link|@import|url\(|src=", page)


def test_the_page_never_builds_html_from_text():
    page = _page()
    assert "textContent" in page
    for risky in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write"):
        assert risky not in page


def test_the_page_is_laid_out_for_a_phone_in_the_player_screens_colors():
    page = _page()
    assert (
        '<meta name="viewport" content="width=device-width, initial-scale=1">' in page
    )
    for color in ("#1a1a2e", "#c9a84c", "#3a2e00", "#0f3460"):
        assert color in page


def test_the_page_polls_without_letting_requests_pile_up():
    page = _page()
    assert "setInterval" not in page
    assert "setTimeout(poll, POLL_MS)" in page
    assert re.search(r"POLL_MS = 1000\b", page)
    assert re.search(r"TIMEOUT_MS = 3000\b", page)
    assert re.search(r"FAILURES_BEFORE_BANNER = 3\b", page)
    assert "visibilitychange" in page
    assert "Lost connection" in page
    assert "If-None-Match" in page
    # Without these, a quiet fight would put the banner on every phone, and the
    # banner would never leave.
    assert "response.status === 304" in page
    assert "banner.hidden = true" in page
    assert "if (polling)" in page


def test_the_log_opens_by_itself_and_stays_open_through_an_update():
    """A <details> needs no script, and only the lines inside it are replaced."""
    page = _page()
    assert re.search(r'<details id="log" hidden>\s*<summary>Encounter log', page)
    assert 'lines.textContent = "";' in page
    assert "log.textContent" not in page


def test_a_round_the_reader_opened_or_closed_stays_that_way():
    """Every update rebuilds the rounds, so the page has to remember."""
    page = _page()
    assert "chosenRounds.set(round.round, !element.open)" in page
    assert "chosenRounds.has(round.round)" in page
    assert "chosenRounds.clear()" in page


# ---------------------------------------------------------------------------
# A player's summon: theirs to know


# The stat block the summon fixture gives the Tiger, and its lines on the card.
_SUMMON_STAT_BLOCK = {
    "Ability Scores": {"STR": 18, "DEX": 14},
    "Saving Throws": {"STR": 4, "DEX": 5},
    "skills": {"Perception": 3},
    "damage_resistances": _defenses("Cold"),
    "condition_immunities": ["Charmed"],
    "senses": "Darkvision 60 ft.",
    "traits": [MonsterAbility("Keen Smell", "Advantage on smell.")],
    "actions": [MonsterAbility("Rend", "Melee Attack Roll: +6.")],
    "bonus_actions": [MonsterAbility("Pounce", "It leaps.")],
}
_SUMMON_CARD = [
    "STR\N{NO-BREAK SPACE}18\N{NO-BREAK SPACE}(+4) · DEX\N{NO-BREAK SPACE}14"
    "\N{NO-BREAK SPACE}(+2) · Saving\N{NO-BREAK SPACE}Throws\N{NO-BREAK SPACE}DEX +5",
    "Skills Perception +3",
    "Resistances Cold",
    "Condition Immunities Charmed",
    "Senses Darkvision 60 ft.",
    "Keen Smell. Advantage on smell.",
    "Rend (Action). Melee Attack Roll: +6.",
    "Pounce (Bonus Action). It leaps.",
]


@pytest.fixture
def summoned(fight):
    """The fight, with the Pirate a player and the Tiger (12 of 30 HP) the
    Pirate's summon, out."""
    ui, pirate, tiger, bandit = fight
    pirate["_is_player"] = True
    tiger.update(_SUMMON_STAT_BLOCK, summon_of="Pirate", hp=12, speed_ground_ft=40)
    ui._refresh_views()
    return fight


def _rows_now(ui) -> list[PlayerViewRow]:
    return player_view_rows(
        ui.initiative_order,
        ui._current_turn_group(),
        ui._upcoming_turns(),
        ui._char_death_state,
        limited=ui.settings.limited_player_view,
    )


@pytest.mark.parametrize("limited_view", [False, True])
def test_a_players_summon_shows_its_numbers_and_card_in_both_views(
    summoned, limited_view
):
    ui, _, tiger, _ = summoned
    tiger["conditions"] = ["Prone", "Blessed"]  # a badge, which a monster hides
    ui.settings.limited_player_view = limited_view
    ui._refresh_views()
    assert _row_of(ui, "Tiger") == {
        "name": "Tiger",
        "details": "AC 13 · Speed 40 ft.",
        "health": [
            {"name": "Tiger", "text": "12 / 30", "percent": 40, "color": "#e67e22"}
        ],
        "conditions": ["Prone", "Blessed"],
        "turn": "next",
        "card": _SUMMON_CARD,
    }


def test_a_summons_card_is_on_its_turn_and_the_one_before(summoned):
    """The Pirate's turn, then the Tiger's: then the Bandit's has no room for it."""
    ui, *_ = summoned
    cards = []
    for _ in range(3):
        cards.append([r.get("card", []) == _SUMMON_CARD for r in _state(ui)["rows"]])
        ui._advance_turn()
    assert cards == [[False, True, False], [False, True, False], [False, False, False]]
    assert _row_of(ui, "Tiger")["turn"] == "next"
    assert _row_of(ui, "Tiger")["card"] == _SUMMON_CARD


def test_the_link_sends_exactly_the_player_screens_rows(summoned):
    """And a "card" only on the summon's row."""
    ui, *_ = summoned
    state = _state(ui)
    assert state["rows"] == json.loads(json.dumps([r.as_json() for r in _rows_now(ui)]))
    assert [name for name in _names(state) if "card" in _row_of(ui, name)] == ["Tiger"]


def test_the_player_screen_shows_a_summons_card(summoned):
    ui, *_ = summoned
    window = PlayerViewWindow(lambda: None)
    window.show_rows("Round 1", _rows_now(ui))
    texts = []
    for i in range(window._rows_layout.count()):
        item = window._rows_layout.itemAt(i)
        frame = item.widget() if item is not None else None
        assert frame is not None
        texts.append(
            [label.text() for label in frame.findChildren(QLabel, "playerViewCard")]
        )
    assert texts == [[], ["\n".join(_SUMMON_CARD)], []]


def test_a_summon_the_gm_still_hides_isnt_listed_or_read_about(summoned):
    ui, pirate, tiger, _ = summoned
    tiger["hidden_from_players"] = True
    ui._refresh_views()
    body = _poll(ui).body.decode()
    assert _names(json.loads(body)) == ["Pirate", "Bandit (Pirate)"]
    for private in ("Tiger", "Rend", "Keen Smell"):
        assert private not in body
    _hit(ui, pirate, tiger)
    assert "Tiger" not in str(_lines(ui))


def test_an_invisible_summon_is_listed_as_its_invisible_owner_would_be(summoned):
    ui, _, tiger, bandit = summoned
    tiger["conditions"] = ["Invisible"]
    ui._refresh_views()
    assert _row_of(ui, "Tiger")["conditions"] == ["Invisible"]
    _hit(ui, tiger, bandit)
    assert "Pirate | Bandit (Pirate) takes from Tiger | 3 Slashing" in _lines(ui)


def test_lines_about_a_players_summon_are_read_as_a_players(summoned):
    ui, pirate, tiger, bandit = summoned
    chars = ui.characters
    tiger["conditions"] = ["Blessed"]
    bandit["conditions"] = ["Blessed"]
    badge = {"condition": "Blessed"}
    assert may_read_log_line("Tiger gains Blessed", "Tiger", badge, chars)
    assert may_read_log_line("Pirate hits Tiger (Blessed)", "Pirate", None, chars)
    name = bandit["name"]
    assert not may_read_log_line(f"{name} gains Blessed", name, badge, chars)


def test_a_summon_at_0_hp_keeps_its_numbers_but_not_its_card(summoned):
    """A body that's no longer out has no use for its actions."""
    ui, _, tiger, _ = summoned
    tiger["hp"] = 0
    ui.settings.limited_player_view = True
    ui._refresh_views()
    row = _row_of(ui, "Tiger")
    assert _hp(row) == ["Defeated"]
    assert row["details"] == "AC 13 · Speed 40 ft."
    assert "card" not in row


@pytest.mark.parametrize("owner", ["Bandit (Pirate)", "Nobody here"])
def test_a_monsters_summon_is_a_monster(summoned, owner):
    """Its owner isn't a player in the fight: a monster's, or one whose owner
    isn't here to know it."""
    ui, _, tiger, _ = summoned
    tiger.update(summon_of=owner, conditions=["Prone", "Blessed"])
    ui.settings.limited_player_view = True
    ui._refresh_views()
    body = _poll(ui).body.decode()
    for private in ("12 / 30", "AC 13", "Rend", "Keen Smell", "Blessed"):
        assert private not in body
    row = _row_of(ui, "Tiger")
    assert _hp(row) == ["Bloodied"]
    assert row["conditions"] == ["Prone"]
    assert "card" not in row
    ui.settings.limited_player_view = False
    ui._refresh_views()
    assert "card" not in _row_of(ui, "Tiger")
