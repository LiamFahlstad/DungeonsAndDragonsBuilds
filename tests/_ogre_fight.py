"""The fight the hit-by tests share: an Ogre attacks Clover and Kivi in the
combat UI, on the Ogre's turn. Used by test_hit_by_triggers.py (Shield,
Deflect Attacks) and test_table_rolls.py (amounts rolled at the table).

Import the `party` fixture by name into a test module to use it."""

import pytest

from builds.characters.y2024_bard_valor_clover import (
    Y2024BardValorCloverCharacterBuilder as Clover,
)
from builds.characters.y2024_monk_elements_kivi_jatti import (
    Y2024MonkElementsKiviJattiCharacterBuilder as Kivi,
)
from content.monsters.cr_2.monsters import Ogre
from tests._combat_ui import make_ui

FREE_SHIELD = "Shield (Magic Initiate)"


@pytest.fixture
def party(tmp_path):
    """An Ogre (Large, AC 11), Clover (AC 18, Shield) and Kivi (AC 17,
    Deflect Attacks), in a fight, on the Ogre's turn. Clover has cast her
    free Shield (Magic Initiate) already, so a slot's Shield is asked."""
    ui = make_ui(tmp_path, [Ogre()], [Clover().build(), Kivi().build()])
    clover, kivi, ogre = ui.characters
    for char, value in zip(ui.characters, (5, 3, 20)):
        ui._initiative_inputs[id(char)].setText(str(value))
    ui._start_combat()
    clover["feature_uses_used"] = {FREE_SHIELD: 1}
    ui._select_character(ogre)
    return ui, clover, kivi, ogre


def log_lines(ui) -> list[str]:
    """Every round's log lines, without the "[...] " before each."""
    return [
        event["text"].split("] ", 1)[-1]
        for key, events in ui._read_log().items()
        if key.startswith("round_") and isinstance(events, list)
        for event in events
    ]


def typed_hit(ui, target, roll="20", damage="13 bludgeoning"):
    """The Ogre's attack roll and damage typed in the main window, one Enter."""
    ui._set_targets([target])
    ui.attack_roll_input.setText(roll)
    ui.damage_input.setText(damage)
    ui._apply_damage_checked()
