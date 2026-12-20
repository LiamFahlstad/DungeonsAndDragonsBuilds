"""The combat UI's Custom Condition (ConditionsMixin._add_custom_condition and
its dialog): any condition typed in goes on every target, with an optional
note and a duration that ends it by itself at the right turn boundary."""

import pytest
from PyQt6.QtWidgets import QComboBox, QLabel, QLineEdit
from PyQt6.QtWidgets import QPushButton, QSpinBox

from combat.encounters.basic_stat_blocks import Pirate, Tiger
from combat.effects.active_effects import CUSTOM, KEY as ACTIVE_EFFECTS
from combat.effects.active_effects import active_effects, find_effect
from combat.effects.active_effects import timed_effects, timers
from tests._combat_ui import make_ui, open_dialog
from combat.effects.active_effects import ForSeconds, UntilTurn
from combat_effects.combat_effect import TurnEdge, TurnOf

UNTIL_START_OF_SOURCE = UntilTurn(TurnEdge.START, TurnOf.SOURCE)
UNTIL_END_OF_SOURCE = UntilTurn(TurnEdge.END, TurnOf.SOURCE)
UNTIL_START_OF_TARGET = UntilTurn(TurnEdge.START, TurnOf.TARGET)
UNTIL_END_OF_TARGET = UntilTurn(TurnEdge.END, TurnOf.TARGET)
UNTIL_END_OF_CURRENT = UntilTurn(TurnEdge.END, TurnOf.CURRENT)


@pytest.fixture
def fight(tmp_path):
    """A Pirate (initiative 15) and a Tiger (10) in round 1, the Pirate's
    turn, the Pirate the source and the Tiger the target."""
    ui = make_ui(tmp_path, [Pirate(), Tiger()])
    pirate, tiger = ui.characters
    ui._initiative_inputs[id(pirate)].setText("15")
    ui._initiative_inputs[id(tiger)].setText("10")
    ui._start_combat()
    ui._select_character(pirate)
    ui._select_target_character(tiger)
    return ui, pirate, tiger


def _turns(ui, count: int):
    for _ in range(count):
        ui._advance_turn()


def _whose_turn(ui) -> tuple[int, str]:
    return ui.round_number, ui.initiative_order[ui.current_turn_idx]["name"]


def test_untimed_condition_stays_until_removed(fight):
    ui, _, tiger = fight
    ui._add_custom_condition("Hexed", None, "Extra 1d6 necrotic from the Pirate")

    _turns(ui, 10)

    assert "Hexed" in tiger["conditions"]
    assert timed_effects(tiger) == []
    description, _ = ui._condition_description_and_color(tiger, "Hexed")
    assert description == "Extra 1d6 necrotic from the Pirate"


def test_until_start_of_source_next_turn(fight):
    ui, _, tiger = fight
    ui._add_custom_condition("Dodging the Pirate", UNTIL_START_OF_SOURCE)

    _turns(ui, 1)  # the Tiger's turn
    assert "Dodging the Pirate" in tiger["conditions"]
    _turns(ui, 1)  # round 2, the Pirate's turn starts
    assert _whose_turn(ui) == (2, "Pirate")
    assert "Dodging the Pirate" not in tiger["conditions"]
    assert timed_effects(tiger) == []


def test_until_end_of_source_next_turn_given_on_its_own_turn(fight):
    """Given on the Pirate's turn, its *next* turn is round 2's."""
    ui, _, tiger = fight
    ui._add_custom_condition("Vexed", UNTIL_END_OF_SOURCE)

    _turns(ui, 2)  # round 1 Pirate turn ended, round 2 Pirate turn started
    assert "Vexed" in tiger["conditions"]
    _turns(ui, 1)  # round 2 Pirate turn ends
    assert _whose_turn(ui) == (2, "Tiger")
    assert "Vexed" not in tiger["conditions"]


def test_until_end_of_target_next_turn(fight):
    ui, _, tiger = fight
    ui._add_custom_condition("Sapped", UNTIL_END_OF_TARGET)

    _turns(ui, 1)  # the Tiger's turn starts
    assert "Sapped" in tiger["conditions"]
    _turns(ui, 1)  # ... and ends
    assert "Sapped" not in tiger["conditions"]


def test_until_end_of_the_current_turn(fight):
    """Sentinel's Halt: "Speed becomes 0 for the rest of the current turn".
    Given on the Pirate's turn, it ends as that turn ends, not a next one."""
    ui, _, tiger = fight
    ui._add_custom_condition("Halt", UNTIL_END_OF_CURRENT)

    assert timers(tiger)[0]["text"] == "Until the end of Pirate's turn"
    _turns(ui, 1)  # the Pirate's turn ends
    assert _whose_turn(ui) == (1, "Tiger")
    assert "Halt" not in tiger["conditions"]


def test_until_end_of_the_current_turn_given_on_the_targets_turn(fight):
    """Steady Aim on its owner's own turn ends with that turn too."""
    ui, _, tiger = fight
    _turns(ui, 1)  # the Tiger's turn
    ui._add_custom_condition("Steady Aim", UNTIL_END_OF_CURRENT, targets=[tiger])
    assert "Steady Aim" in tiger["conditions"]
    _turns(ui, 1)
    assert "Steady Aim" not in tiger["conditions"]


def test_until_end_of_the_current_turn_outside_combat_lasts_until_removed(tmp_path):
    ui = make_ui(tmp_path, [Pirate(), Tiger()])
    _, tiger = ui.characters
    ui._add_custom_condition("Halt", UNTIL_END_OF_CURRENT, targets=[tiger])
    assert "Halt" in tiger["conditions"]
    assert timed_effects(tiger) == []


def test_the_dialog_offers_the_current_turn(fight, monkeypatch):
    ui, _, _ = fight
    dlg = open_dialog(monkeypatch, ui._show_custom_condition_dialog)
    duration_combo = dlg.findChild(QComboBox, "conditionDuration")
    # findData compares Python objects by identity, so compare each item.
    labels = [
        duration_combo.itemText(i)
        for i in range(duration_combo.count())
        if duration_combo.itemData(i) == UNTIL_END_OF_CURRENT
    ]
    assert labels == ["Until the end of this turn"]


def test_target_durations_follow_each_target_own_turn(fight):
    """Two targets: each one's condition ends at its own next turn."""
    ui, pirate, tiger = fight
    ui._select_target_character(pirate, ctrl=True)
    assert ui.target_characters == [tiger, pirate]
    ui._add_custom_condition("Shaken", UNTIL_START_OF_TARGET)

    _turns(ui, 1)  # the Tiger's turn starts
    assert "Shaken" not in tiger["conditions"]
    assert "Shaken" in pirate["conditions"]
    _turns(ui, 1)  # the Pirate's turn starts
    assert "Shaken" not in pirate["conditions"]


def test_one_round_lasts_until_the_same_turn_next_round(fight):
    ui, _, tiger = fight
    _turns(ui, 1)  # given on the Tiger's turn
    ui._select_target_character(tiger)  # targets clear when the turn changes
    ui._add_custom_condition("Off Balance", ForSeconds(6))

    _turns(ui, 1)  # round 2, the Pirate's turn
    assert "Off Balance" in tiger["conditions"]
    _turns(ui, 1)  # round 2, the Tiger's turn
    assert "Off Balance" not in tiger["conditions"]


def test_one_minute_lasts_ten_rounds(fight):
    ui, _, tiger = fight
    ui._add_custom_condition("Blessed", ForSeconds(60))

    _turns(ui, 19)  # round 10, the Tiger's turn
    assert _whose_turn(ui) == (10, "Tiger")
    assert "Blessed" in tiger["conditions"]
    assert timers(tiger)[0]["time_left"] == 6
    _turns(ui, 1)  # round 11, the Pirate's turn
    assert "Blessed" not in tiger["conditions"]


def test_giving_it_again_replaces_its_duration(fight):
    ui, _, tiger = fight
    ui._add_custom_condition("Marked", ForSeconds(6))
    ui._add_custom_condition("Marked", ForSeconds(60))

    assert tiger["conditions"].count("Marked") == 1
    assert [t["time_left"] for t in timers(tiger)] == [60]

    ui._add_custom_condition("Marked", None)
    assert timed_effects(tiger) == []


def test_removing_the_condition_drops_its_timer(fight):
    ui, _, tiger = fight
    ui._add_custom_condition("Marked", ForSeconds(60), "a note")

    ui._remove_condition_from(tiger, "Marked")

    assert timed_effects(tiger) == []
    assert find_effect(tiger, "Marked") is None


def test_undo_takes_it_back(fight):
    ui, _, tiger = fight
    ui._add_custom_condition("Marked", ForSeconds(60), "a note")

    ui._undo_last()

    assert "Marked" not in tiger["conditions"]
    assert ACTIVE_EFFECTS not in tiger


def test_card_shows_timed_conditions(fight):
    ui, _, tiger = fight
    ui._add_custom_condition("Vexed", UNTIL_END_OF_SOURCE)

    texts = [lbl.text() for lbl in ui._card_widgets[id(tiger)].findChildren(QLabel)]
    assert "Timed Conditions:" in texts
    assert "Until the end of Pirate's next turn" in texts


def test_dialog_applies_a_custom_duration(fight, monkeypatch):
    ui, _, tiger = fight
    dlg = open_dialog(monkeypatch, ui._show_custom_condition_dialog)
    name_combo = dlg.findChild(QComboBox, "conditionName")
    duration_combo = dlg.findChild(QComboBox, "conditionDuration")
    unit_combo = dlg.findChild(QComboBox, "durationUnit")
    name_combo.setCurrentText("Restrained by vines")
    dlg.findChild(QLineEdit, "conditionNotes").setText("DC 13 Str save ends")
    duration_combo.setCurrentIndex(duration_combo.findData("custom"))
    dlg.findChild(QSpinBox, "durationAmount").setValue(3)
    unit_combo.setCurrentText("rounds")
    apply_btn = next(b for b in dlg.findChildren(QPushButton) if b.text() == "Apply")
    apply_btn.click()

    assert "Restrained by vines" in tiger["conditions"]
    assert timers(tiger)[0]["time_left"] == 18
    assert {
        e["name"]: e["tooltip"]
        for e in active_effects(tiger)
        if e["tooltip_from"] == CUSTOM
    } == {"Restrained by vines": "DC 13 Str save ends"}


def test_dialog_names_the_source_in_its_durations(fight, monkeypatch):
    ui, _, _ = fight
    dlg = open_dialog(monkeypatch, ui._show_custom_condition_dialog)
    duration_combo = dlg.findChild(QComboBox, "conditionDuration")
    labels = [duration_combo.itemText(i) for i in range(duration_combo.count())]
    assert "Until the start of Pirate's next turn" in labels
    assert labels[-1] == "Custom..."


def test_dialog_opens_without_a_target(fight, monkeypatch):
    """It opens anyway, and says the target is missing."""
    ui, _, _ = fight
    ui._set_targets([])

    dlg = open_dialog(monkeypatch, ui._show_custom_condition_dialog)

    assert not dlg.findChild(QLabel, "targetMissing").isHidden()
