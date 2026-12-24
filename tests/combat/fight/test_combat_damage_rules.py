"""D&D 2024 rules in the combat UI's damage/HP pipeline (damage_mixin.py,
CardsMixin._char_death_state). Expected values come from the rules glossary:

- Hit Points: "you can't have less than 0".
- Damage and Healing: Immunity means no damage; otherwise Resistance (halve,
  round down) applies and then Vulnerability (double).
- Concentration: "If you take damage, you must succeed on a Constitution
  saving throw" - no damage, no save.
- Death Saving Throw: "A player character must make a Death Saving Throw";
  a monster dies at 0 HP unless it opts in with `death_saves=True`.
  A summon whose stat block leaves HP to its spell (max HP 0) isn't dead;
  the initiative screen asks for its HP.
- Temporary Hit Points "aren't cumulative": the creature keeps the higher of
  the old and new amounts.
- Death Saving Throw: a creature that makes them is Unconscious at 0 HP, and
  regaining any Hit Points ends that.
- Dead: "A dead creature has no Hit Points and can't regain them unless it is
  first revived by magic such as the Raise Dead or Revivify spell."
"""

import json
from functools import cache

import pytest
from PyQt6.QtWidgets import QDialog, QMessageBox, QPushButton

from combat.encounters.basic_stat_blocks import Pirate
from combat.ui import CombatAppQt
from content.monsters.cr_0.monsters import DraconicSpirit
from content.monsters.cr_1.monsters import Tiger
from rules.damage import DamageType
from engine.creatures.combatants import DamageTypeEntry
from tests._combat_ui import make_ui
from tests._builds import build

PLAYER_BUILD = "Y2014WarlockHexbladeDravenCursebladeCharacterBuilder"
FIRE = DamageType.FIRE.value


@cache
def _player():
    return build(PLAYER_BUILD)


@pytest.fixture(autouse=True)
def no_modal_dialogs(monkeypatch):
    """A modal dialog would block the test forever; fail it instead."""

    def refuse(*args, **kwargs):
        raise AssertionError(f"unexpected modal dialog: {args[1:3]}")

    monkeypatch.setattr(QDialog, "exec", refuse)
    monkeypatch.setattr(QMessageBox, "warning", refuse)


@pytest.fixture
def fight(tmp_path):
    """A Pirate (initiative 15) attacking a 30 HP Tiger (10) in round 1."""
    ui = make_ui(tmp_path, [Pirate(), Tiger()])
    pirate, tiger = ui.characters
    ui._initiative_inputs[id(pirate)].setText("15")
    ui._initiative_inputs[id(tiger)].setText("10")
    ui._start_combat()
    ui._select_character(pirate)
    ui._select_target_character(tiger)
    return ui, pirate, tiger


def _damage(ui, amount: int, damage_type: str = FIRE, checked: bool = False):
    ui.damage_type_combo.setCurrentIndex(ui.damage_type_combo.findData(damage_type))
    ui.damage_input.setText(str(amount))
    if checked:
        ui._apply_damage_checked()
    else:
        ui._apply_damage()


def _heal(ui, amount: int):
    ui.heal_input.setText(str(amount))
    ui._apply_heal()


def _logged_damage(ui) -> list[dict]:
    """The structured damage values in the encounter log, which the party's
    state is replayed from."""
    log = json.loads(ui.log_file.read_text())
    return [
        entry["value"]
        for key, entries in log.items()
        if key.split("_")[-1].isdigit()
        for entry in entries
        if isinstance(entry, dict) and entry.get("action") == "damage"
    ]


# ---------------------------------------------------------------------------
# 1. Hit Points never go below 0


def test_damage_past_zero_leaves_hp_at_zero(fight):
    ui, _, tiger = fight
    tiger["hp"] = 5
    _damage(ui, 15)
    assert tiger["hp"] == 0


def test_healing_from_zero_gives_the_heal_amount(fight):
    ui, _, tiger = fight
    tiger["death_saves"] = True  # dying at 0 HP, not dead
    tiger["hp"] = 5
    _damage(ui, 15)
    _heal(ui, 8)
    assert tiger["hp"] == 8


def test_logged_hp_delta_is_the_clamped_change(fight):
    ui, _, tiger = fight
    tiger["hp"] = 5
    _damage(ui, 15)
    (value,) = _logged_damage(ui)
    assert value["hp_delta"] == -5
    assert value["dmg"] == 15
    assert value["knockout"] is True

    # Replaying the logged delta onto the pre-hit state lands on 0, not -10.
    replayed = {"name": "Tiger", "hp": 5, "max_hp": 30, "temp_hp": 0, "conditions": []}
    ui._apply_replay_action(replayed, "damage", value)
    assert replayed["hp"] == 0


def test_hit_on_a_creature_already_at_zero_changes_no_hp(fight):
    ui, _, tiger = fight
    tiger["hp"] = 0
    _damage(ui, 7)
    assert tiger["hp"] == 0
    (value,) = _logged_damage(ui)
    assert value["hp_delta"] == 0
    assert value["knockout"] is False


@pytest.mark.parametrize("text", ["-5", "3-8"])
@pytest.mark.parametrize("apply", ["_apply_damage", "_apply_heal", "_apply_temp_hp"])
def test_negative_amount_is_refused(fight, apply, text):
    """Negative damage would heal (it soaked into temporary HP as a gain) and
    negative healing would hurt; the field keeps what was typed instead."""
    ui, _, tiger = fight
    tiger["hp"] = 20
    field = {
        "_apply_damage": ui.damage_input,
        "_apply_heal": ui.heal_input,
        "_apply_temp_hp": ui.temp_hp_input,
    }[apply]
    field.setText(text)
    getattr(ui, apply)()
    assert (tiger["hp"], tiger["temp_hp"]) == (20, 0)
    assert field.text() == text
    assert ui._status_label.text().startswith("Nothing applied")


# ---------------------------------------------------------------------------
# 2. Immunity, Resistance and Vulnerability


@pytest.mark.parametrize(
    "resist, vuln, immune, expected, outcome",
    [
        (True, True, False, 10, "resisted and vulnerable"),  # 11 // 2 * 2
        (True, False, False, 5, "resisted"),
        (False, True, False, 22, "vulnerable"),
        (False, False, True, 0, "immune"),
        (True, True, True, 0, "immune"),
        (False, False, False, 11, None),
    ],
)
def test_damage_type_modifiers(fight, resist, vuln, immune, expected, outcome):
    ui, _, tiger = fight
    fire = [DamageTypeEntry(damage_types=[DamageType.FIRE])]
    tiger["damage_resistances"] = fire if resist else []
    tiger["damage_vulnerabilities"] = fire if vuln else []
    tiger["damage_immunities"] = fire if immune else []

    assert ui._damage_type_modifier(tiger, 11, FIRE) == (expected, outcome)

    _damage(ui, 11, checked=True)
    assert tiger["hp"] == 30 - expected
    (value,) = _logged_damage(ui)
    assert value["outcome"] == outcome


def test_resist_and_vulnerable_shows_in_the_log_line(fight):
    ui, _, tiger = fight
    fire = [DamageTypeEntry(damage_types=[DamageType.FIRE])]
    tiger["damage_resistances"] = fire
    tiger["damage_vulnerabilities"] = fire
    _damage(ui, 11, checked=True)
    text = ui.log_file.read_text()
    assert "takes 10 Fire damage" in text
    assert "(resisted and vulnerable)" in text


# ---------------------------------------------------------------------------
# 3. Concentration saves only for damage taken


@pytest.fixture
def save_requests(fight, monkeypatch):
    ui, _, tiger = fight
    tiger["conditions"].append("Concentrating")
    asked: list[int] = []
    monkeypatch.setattr(
        "combat.fight.damage.ask_concentration_save",
        lambda step, char, dmg, **settings: asked.append(dmg),
    )
    return asked


def test_immune_concentrator_makes_no_save(fight, save_requests):
    ui, _, tiger = fight
    tiger["damage_immunities"] = [DamageTypeEntry(damage_types=[DamageType.FIRE])]
    _damage(ui, 10, checked=True)
    assert save_requests == []
    assert "Concentrating" in tiger["conditions"]


def test_damaged_concentrator_makes_a_save(fight, save_requests):
    ui, _, _ = fight
    _damage(ui, 10)
    assert save_requests == [10]


def test_damage_soaked_by_temp_hp_still_forces_a_save(fight, save_requests):
    ui, _, tiger = fight
    tiger["temp_hp"] = 10
    _damage(ui, 6)
    assert tiger["hp"] == 30 and tiger["temp_hp"] == 4
    assert save_requests == [6]


# ---------------------------------------------------------------------------
# 4. Who makes Death Saving Throws


DEATH_SAVE_BUTTONS = ["✗ Fail", "Nat 1", "Nat 20", "✓ Save"]


def _death_buttons(ui, char) -> list[str]:
    card = ui._make_card(char)
    return [
        b.text()
        for b in card.findChildren(QPushButton)
        if b.objectName() in ("deathFailBtn", "deathSuccessBtn")
    ]


def test_monster_at_zero_hp_is_dead(tmp_path):
    ui = make_ui(tmp_path, [Tiger()])
    (tiger,) = ui.characters
    assert tiger["death_saves"] is False
    tiger["hp"] = 0
    assert ui._char_death_state(tiger) == "dead"
    assert _death_buttons(ui, tiger) == []


def test_plain_basic_combatant_at_zero_hp_is_dead(tmp_path):
    ui = make_ui(tmp_path, [Pirate()])
    (pirate,) = ui.characters
    pirate["hp"] = 0
    assert ui._char_death_state(pirate) == "dead"


def test_monster_opting_in_to_death_saves_is_dying(tmp_path):
    tiger_data = Tiger()
    tiger_data.death_saves = True
    ui = make_ui(tmp_path, [tiger_data])
    (tiger,) = ui.characters
    tiger["hp"] = 0
    assert ui._char_death_state(tiger) == "dying"
    assert _death_buttons(ui, tiger) == DEATH_SAVE_BUTTONS


def test_player_at_zero_hp_is_dying(tmp_path):
    ui = make_ui(tmp_path, [], [_player()])
    (player,) = ui.characters
    player["hp"] = 0
    assert ui._char_death_state(player) == "dying"
    assert _death_buttons(ui, player) == DEATH_SAVE_BUTTONS


def test_monster_killed_by_damage_takes_no_death_saves(fight):
    ui, _, tiger = fight
    _damage(ui, 40)
    assert tiger["hp"] == 0
    assert ui._char_death_state(tiger) == "dead"
    ui._apply_failed_death_save(tiger)
    assert tiger["death_saves_fail"] == 0


def test_resumed_log_without_the_key_defaults_to_no_death_saves():
    # Combat logs saved before the flag existed have no "death_saves" key.
    old = {"name": "Tiger", "hp": 0, "death_saves_fail": 0}
    assert CombatAppQt._char_death_state(old) == "dead"
    assert CombatAppQt._char_death_state({**old, "death_saves": True}) == "dying"


def test_summon_without_hp_is_not_dead(tmp_path):
    ui = make_ui(tmp_path, [DraconicSpirit()])
    (spirit,) = ui.characters
    assert (spirit["hp"], spirit["max_hp"]) == (0, 0)
    assert ui._char_death_state(spirit) == "alive"


def test_initiative_screen_asks_for_summon_hp(tmp_path):
    ui = make_ui(tmp_path, [DraconicSpirit(), Tiger()])
    spirit, tiger = ui.characters
    assert list(ui._initiative_hp_inputs) == [id(spirit)]
    ui._initiative_inputs[id(spirit)].setText("12")
    ui._initiative_inputs[id(tiger)].setText("10")
    assert not ui._start_combat_btn.isEnabled()
    for bad in ("", "abc", "0", "-5"):
        ui._initiative_hp_inputs[id(spirit)].setText(bad)
        assert not ui._start_combat_btn.isEnabled(), bad
    ui._initiative_hp_inputs[id(spirit)].setText("50")
    assert ui._start_combat_btn.isEnabled()
    ui._start_combat()
    assert (spirit["hp"], spirit["max_hp"]) == (50, 50)
    assert tiger["hp"] == tiger["max_hp"] == 30
    ui._select_character(tiger)
    ui._select_target_character(spirit)
    _damage(ui, 60)
    assert spirit["hp"] == 0
    assert ui._char_death_state(spirit) == "dead"


# ---------------------------------------------------------------------------
# 5. Temporary Hit Points don't stack


def _temp_hp(ui, amount: int):
    ui.temp_hp_input.setText(str(amount))
    ui._apply_temp_hp()


@pytest.mark.parametrize("first, second, expected", [(5, 8, 8), (8, 5, 8)])
def test_temp_hp_keep_the_higher_amount(fight, first, second, expected):
    ui, _, tiger = fight
    _temp_hp(ui, first)
    _temp_hp(ui, second)
    assert tiger["temp_hp"] == expected


@pytest.mark.parametrize("first, second, expected", [(5, 8, 8), (8, 5, 8)])
def test_replayed_temp_hp_keep_the_higher_amount(fight, first, second, expected):
    ui, _, _ = fight
    char = {"name": "Tiger", "hp": 30, "max_hp": 30, "temp_hp": 0, "conditions": []}
    for amount in (first, second):
        ui._apply_replay_action(char, "add_temp_hp", {"amount": amount})
    assert char["temp_hp"] == expected


# ---------------------------------------------------------------------------
# 6. Unconscious at 0 HP


@pytest.fixture
def dying_tiger(fight):
    """The fight's Tiger opted in to death saves, so 0 HP leaves it dying."""
    ui, pirate, tiger = fight
    tiger["death_saves"] = True
    return ui, pirate, tiger


def test_knocked_out_creature_is_unconscious(dying_tiger):
    ui, _, tiger = dying_tiger
    _damage(ui, 40)
    assert ui._char_death_state(tiger) == "dying"
    assert "Unconscious" in tiger["conditions"]


def test_knocked_out_concentrator_loses_concentration(dying_tiger):
    ui, _, tiger = dying_tiger
    tiger["conditions"].append("Concentrating")
    _damage(ui, 40)
    assert "Concentrating" not in tiger["conditions"]


def test_creature_killed_at_zero_hp_isnt_marked_unconscious(fight):
    ui, _, tiger = fight
    _damage(ui, 40)
    assert ui._char_death_state(tiger) == "dead"
    assert "Unconscious" not in tiger["conditions"]


def test_healing_ends_unconscious_and_resets_death_saves(dying_tiger):
    ui, _, tiger = dying_tiger
    _damage(ui, 40)
    ui._apply_failed_death_save(tiger)
    ui._apply_success_death_save(tiger)
    _heal(ui, 3)
    assert tiger["hp"] == 3
    assert "Unconscious" not in tiger["conditions"]
    assert (tiger["death_saves_fail"], tiger["death_saves_success"]) == (0, 0)


def test_a_natural_1_on_a_death_save_is_two_failures(dying_tiger):
    """Death Saving Throws: "When you roll a 1 on the d20 for a Death Saving
    Throw, you suffer two failures." """
    ui, _, tiger = dying_tiger
    _damage(ui, 40)
    ui._apply_natural_1_death_save(tiger)
    assert tiger["death_saves_fail"] == 2
    ui._apply_natural_1_death_save(tiger)
    assert ui._char_death_state(tiger) == "dead"
    ui._undo_last()
    assert tiger["death_saves_fail"] == 2


def test_a_natural_20_on_a_death_save_regains_1_hit_point(dying_tiger):
    """Death Saving Throws: "If you roll a 20 on the d20, you regain 1 Hit
    Point." Regaining any ends Unconscious and starts the saves over."""
    ui, _, tiger = dying_tiger
    _damage(ui, 40)
    ui._apply_failed_death_save(tiger)
    ui._apply_natural_20_death_save(tiger)
    assert tiger["hp"] == 1
    assert ui._char_death_state(tiger) == "alive"
    assert "Unconscious" not in tiger["conditions"]
    assert tiger["death_saves_fail"] == 0


def test_replayed_natural_1_counts_two_failures():
    dying = {
        "name": "Hero",
        "hp": 0,
        "max_hp": 20,
        "temp_hp": 0,
        "conditions": ["Unconscious"],
        "death_saves_fail": 1,
        "death_saves_success": 0,
        "_is_player": True,
    }
    app = CombatAppQt.__new__(CombatAppQt)
    value = {"newly_dead": True, "failures": 2, "ends_stable": False}
    app._apply_replay_action(dying, "death_save_fail", {**value, "massive": False})
    assert dying["death_saves_fail"] == 3
    assert CombatAppQt._char_death_state(dying) == "dead"


def test_a_creature_whose_unconscious_ends_is_left_prone(dying_tiger):
    """Unconscious: "When this condition ends, you remain Prone" (DI-067).
    Once, logged; undoing the heal takes the Prone back off."""
    ui, _, tiger = dying_tiger
    _damage(ui, 40)
    assert "Prone" not in tiger["conditions"], "Unconscious gives Prone itself"
    _heal(ui, 3)
    assert tiger["conditions"].count("Prone") == 1
    assert "Tiger gains Prone" in str(ui._read_log())
    ui._undo_last()
    assert "Prone" not in tiger["conditions"]
    assert "Unconscious" in tiger["conditions"]


def test_a_creature_already_prone_isnt_given_a_second(dying_tiger):
    ui, _, tiger = dying_tiger
    _damage(ui, 40)
    tiger["conditions"].append("Prone")
    _heal(ui, 3)
    assert tiger["conditions"].count("Prone") == 1


# ---------------------------------------------------------------------------
# 7. Healing doesn't raise the dead; Revive does


def _revive_buttons(ui, char) -> list[QPushButton]:
    """The Revive buttons on char's card as shown in the grid."""
    card = ui._card_widgets[id(char)]
    return [b for b in card.findChildren(QPushButton) if b.objectName() == "reviveBtn"]


def _kill(ui, tiger):
    _damage(ui, 40)
    for _ in range(3):
        ui._apply_failed_death_save(tiger)
    assert ui._char_death_state(tiger) == "dead"


def test_healing_a_dead_creature_does_nothing(dying_tiger):
    ui, _, tiger = dying_tiger
    _kill(ui, tiger)
    _heal(ui, 10)
    assert tiger["hp"] == 0
    assert ui._char_death_state(tiger) == "dead"


def test_only_a_dead_creature_has_a_revive_button(dying_tiger):
    ui, _, tiger = dying_tiger
    assert _revive_buttons(ui, tiger) == []
    _damage(ui, 40)
    assert _revive_buttons(ui, tiger) == []
    for _ in range(3):
        ui._apply_failed_death_save(tiger)
    assert len(_revive_buttons(ui, tiger)) == 1


def test_revive_brings_a_dead_creature_back_with_one_hp(dying_tiger):
    ui, _, tiger = dying_tiger
    _kill(ui, tiger)
    (button,) = _revive_buttons(ui, tiger)
    button.click()
    assert tiger["hp"] == 1
    assert ui._char_death_state(tiger) == "alive"
    assert (tiger["death_saves_fail"], tiger["death_saves_success"]) == (0, 0)
    assert "Unconscious" not in tiger["conditions"]
    assert "Bloodied" in tiger["conditions"]
    assert _revive_buttons(ui, tiger) == []


def test_revive_works_on_a_monster_without_death_saves(fight):
    ui, _, tiger = fight
    _damage(ui, 40)
    ui._revive(tiger)
    assert tiger["hp"] == 1


def test_revive_does_nothing_to_a_living_creature(fight):
    ui, _, tiger = fight
    ui._revive(tiger)
    assert tiger["hp"] == 30


def test_revive_can_be_undone(dying_tiger):
    ui, _, tiger = dying_tiger
    _kill(ui, tiger)
    ui._revive(tiger)
    ui._undo_last()
    assert tiger["hp"] == 0
    assert ui._char_death_state(tiger) == "dead"


def test_replayed_revive_restores_one_hp():
    dead = {
        "name": "Hero",
        "hp": 0,
        "max_hp": 20,
        "temp_hp": 0,
        "conditions": ["Unconscious"],
        "death_saves_fail": 3,
        "death_saves_success": 1,
        "_is_player": True,
    }
    app = CombatAppQt.__new__(CombatAppQt)
    app._apply_replay_action(dead, "revive", {"hp": 1, "target_name": "Hero"})
    assert dead["hp"] == 1
    assert (dead["death_saves_fail"], dead["death_saves_success"]) == (0, 0)
    assert CombatAppQt._char_death_state(dead) == "alive"
