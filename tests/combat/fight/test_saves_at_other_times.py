"""Saves at other times (Notes/active/combat-effects-plan/, step 9.10): a repeat
save that's also made as its target takes damage, and one made once whose
failure gives more (RepeatSave, combat/fight/repeat_saves.py).

Expected values are the rules text's:

- Sleep: "must succeed on a Wisdom saving throw or have the Incapacitated
  condition until the end of its next turn, at which point it must repeat
  the save. If the target fails the second save, the target has the
  Unconscious condition for the duration. The spell ends on a target if it
  takes damage".
- Tasha's Hideous Laughter: "At the end of each of its turns and each time
  it takes damage, it makes another Wisdom saving throw. The target has
  Advantage on the save if the save is triggered by damage. On a successful
  save, the spell ends."
- Unconscious: "When this condition ends, you remain Prone"."""

import random
from dataclasses import replace

import pytest
from PyQt6.QtWidgets import QDialog, QMessageBox

from content.spells.spell_factory import SpellFactory
from combat.encounters.basic_stat_blocks import Pirate, Tiger
from combat.lasting_effects.active_effects import find_effect, repeat_saves
from combat.fight.picker.spell_rows import spell_options
from combat.fight.picked import picked_effect
from combat.fight.repeat_saves import reminder
from combat_effects.combat_effect import CombatEffect, EffectRoll, RepeatSave
from combat_effects.modifiers import RollMode
from rules.abilities import Ability
from rules.conditions import Condition
from tests._combat_ui import make_ui

# ---------------------------------------------------------------------------
# The model


def test_a_repeat_save_reads_back_and_true_stays_true():
    for how in (
        RepeatSave(on_damage=RollMode.ADVANTAGE),
        RepeatSave(on_fail=(Condition.UNCONSCIOUS,)),
        True,
    ):
        effect = CombatEffect(
            roll=EffectRoll.SAVE, save_ability=Ability.WISDOM, repeat_save=how
        )
        assert CombatEffect.from_dict(effect.to_dict()) == effect
    assert RepeatSave(on_fail=(Condition.UNCONSCIOUS,)).on_fail == ("Unconscious",)
    # An older log's plain flag reads as it did.
    assert (
        CombatEffect.from_dict(
            {"roll": "save", "save_ability": "Wisdom", "repeat_save": True}
        ).repeat_save
        is True
    )


def test_a_repeat_save_says_something_and_goes_with_a_save():
    with pytest.raises(ValueError):
        RepeatSave()
    with pytest.raises(ValueError):
        RepeatSave(on_damage="Sometimes")  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        CombatEffect(repeat_save=RepeatSave(on_damage=RollMode.ADVANTAGE))


# ---------------------------------------------------------------------------
# In the window


@pytest.fixture(autouse=True)
def no_modal_dialogs(monkeypatch):
    def refuse(*args, **kwargs):
        raise AssertionError(f"unexpected modal dialog: {args[1:3]}")

    monkeypatch.setattr(QDialog, "exec", refuse)
    monkeypatch.setattr(QMessageBox, "warning", refuse)
    monkeypatch.setattr(QMessageBox, "question", refuse)


@pytest.fixture
def fight(tmp_path):
    """A Pirate and a Tiger, on the Pirate's turn."""
    ui = make_ui(tmp_path, [Pirate(), Tiger()])
    pirate, tiger = ui.characters
    for char, value in zip(ui.characters, (15, 10)):
        ui._initiative_inputs[id(char)].setText(str(value))
    ui._start_combat()
    return ui, pirate, tiger


def _lines(ui) -> list[str]:
    return [
        event["text"].split("] ", 1)[-1]
        for key, events in ui._read_log().items()
        if key.startswith("round_") and isinstance(events, list)
        for event in events
    ]


def _d20s(monkeypatch, *values: int):
    """The dice come up `values` in turn, then 10s."""
    rolls = list(values)
    monkeypatch.setattr(
        random, "randint", lambda low, high: rolls.pop(0) if rolls else 10
    )


def _cast(ui, caster, target, spell: str):
    """`spell` cast by caster on target, which fails its save (a 1 typed)."""
    option = spell_options(SpellFactory.create(spell), caster)[0]
    effect = picked_effect(option, {})
    assert effect is not None
    ui._select_character(caster)
    ui._set_targets([target])
    ui._apply_custom_effect(replace(effect, typed_totals={id(target): 1}))


def _hit(ui, attacker, target, damage="5 slashing"):
    ui._select_character(attacker)
    ui._set_targets([target])
    ui.attack_roll_input.setText("30")
    ui.damage_input.setText(damage)
    ui._apply_damage_checked()


def _to_the_end_of_the_tigers_turn(ui):
    """Next twice: the Tiger's turn, then past it."""
    ui._advance_turn()
    ui._advance_turn()


def test_sleep_failing_its_second_save_is_unconscious_for_the_duration(
    fight, monkeypatch
):
    ui, pirate, tiger = fight
    _cast(ui, pirate, tiger, "Sleep")
    assert {"Incapacitated", "Sleep"} <= set(tiger["conditions"])
    _d20s(monkeypatch, 1, 1)
    _to_the_end_of_the_tigers_turn(ui)
    conditions = set(tiger["conditions"])
    assert {"Unconscious", "Sleep"} <= conditions
    # Its own Incapacitated ran out; Unconscious is Incapacitated anyway.
    assert repeat_saves(tiger) == []
    assert any(
        "Tiger fails a DC" in line and "Unconscious" in line for line in _lines(ui)
    )
    # Another turn of its: no save again, still asleep.
    ui._advance_turn()
    ui._advance_turn()
    assert {"Unconscious", "Sleep"} <= set(tiger["conditions"])


def test_sleep_waking_on_damage_ends_its_unconscious_and_leaves_it_prone(
    fight, monkeypatch
):
    ui, pirate, tiger = fight
    _cast(ui, pirate, tiger, "Sleep")
    _d20s(monkeypatch, 1, 1)
    _to_the_end_of_the_tigers_turn(ui)
    assert "Unconscious" in tiger["conditions"]
    _hit(ui, pirate, tiger)
    assert not {"Unconscious", "Sleep"} & set(tiger["conditions"])
    assert "Prone" in tiger["conditions"]


def test_sleep_ends_with_its_casters_concentration(fight, monkeypatch):
    ui, pirate, tiger = fight
    _cast(ui, pirate, tiger, "Sleep")
    _d20s(monkeypatch, 1, 1)
    _to_the_end_of_the_tigers_turn(ui)
    assert "Unconscious" in tiger["conditions"]
    ui._remove_condition_from(pirate, "Concentrating")
    assert not {"Unconscious", "Sleep"} & set(tiger["conditions"])


def test_sleep_succeeding_its_second_save_ends_it(fight, monkeypatch):
    ui, pirate, tiger = fight
    _cast(ui, pirate, tiger, "Sleep")
    _d20s(monkeypatch, 20, 20)
    _to_the_end_of_the_tigers_turn(ui)
    assert not {"Incapacitated", "Sleep", "Unconscious"} & set(tiger["conditions"])
    assert any("Tiger ends Incapacitated and Sleep" in line for line in _lines(ui))


def test_undoing_the_turn_takes_the_unconscious_back(fight, monkeypatch):
    ui, pirate, tiger = fight
    _cast(ui, pirate, tiger, "Sleep")
    ui._advance_turn()
    _d20s(monkeypatch, 1, 1)
    ui._advance_turn()
    tiger = ui.characters[1]
    assert "Unconscious" in tiger["conditions"]
    ui._undo_last()
    tiger = ui.characters[1]
    assert {"Incapacitated", "Sleep"} <= set(tiger["conditions"])
    assert "Unconscious" not in tiger["conditions"]


def test_a_player_or_an_unrolled_monster_gets_a_reminder(fight):
    ui, pirate, tiger = fight
    _cast(ui, pirate, tiger, "Sleep")
    (effect,) = repeat_saves(tiger)
    assert reminder(tiger, effect).endswith(
        "Wisdom save to end Incapacitated, or Unconscious"
    )
    ui.settings.monsters_roll_turn_dice = False
    _to_the_end_of_the_tigers_turn(ui)
    # Left to the GM: Incapacitated runs out, and the Sleep badge with it.
    assert "Unconscious" not in tiger["conditions"]


def test_tashas_hideous_laughter_saves_with_advantage_as_it_takes_damage(
    fight, monkeypatch
):
    """A 1 and a 20: Advantage takes the 20, and the spell ends."""
    ui, pirate, tiger = fight
    _cast(ui, pirate, tiger, "Tasha's Hideous Laughter")
    assert {"Incapacitated", "Prone"} <= set(tiger["conditions"])
    _d20s(monkeypatch, 1, 20)
    _hit(ui, pirate, tiger)
    assert not {"Incapacitated", "Prone"} & set(tiger["conditions"])
    assert any(
        "Tiger ends Incapacitated and Prone with a DC" in line
        and "save as it takes damage" in line
        for line in _lines(ui)
    )


def test_tashas_hideous_laughter_failed_damage_save_keeps_it(fight, monkeypatch):
    ui, pirate, tiger = fight
    _cast(ui, pirate, tiger, "Tasha's Hideous Laughter")
    _d20s(monkeypatch, 1, 1)
    _hit(ui, pirate, tiger)
    assert {"Incapacitated", "Prone"} <= set(tiger["conditions"])
    entry = find_effect(tiger, "Incapacitated")
    assert entry is not None and entry["repeat_save"] is not None
    assert any("keeps Incapacitated" in line for line in _lines(ui))


def test_tashas_damage_save_is_a_reminder_when_rolled_at_the_table(fight):
    ui, pirate, tiger = fight
    _cast(ui, pirate, tiger, "Tasha's Hideous Laughter")
    ui.settings.monsters_roll_turn_dice = False
    _hit(ui, pirate, tiger)
    assert {"Incapacitated", "Prone"} <= set(tiger["conditions"])
    assert any(
        "Wisdom save with Advantage to end Incapacitated (at the table)" in line
        for line in _lines(ui)
    )


def test_sleep_cast_from_the_dialog_keeps_its_one_save(tmp_path, monkeypatch):
    """Thum's Sleep picked and applied in the Use / Cast dialog: the
    Repeat box is ticked, and the Tiger's record says what failing gives."""
    from PyQt6.QtCore import Qt
    from PyQt6.QtWidgets import QCheckBox, QPushButton, QTreeWidget

    from builds.characters.y2024_rogue_arcane_trickster_thum_schtock import (
        Y2024RogueArcaneTricksterThumSchtockCharacterBuilder as Thum,
    )
    from tests._combat_ui import open_dialog

    ui = make_ui(tmp_path, [Tiger()], [Thum().build()])
    thum, tiger = ui.characters
    ui._initiative_inputs[id(thum)].setText("15")
    ui._initiative_inputs[id(tiger)].setText("10")
    ui._start_combat()
    ui._select_character(thum)
    ui._select_target_character(tiger)
    dlg = open_dialog(monkeypatch, ui._show_custom_condition_dialog)
    tree = dlg.findChild(QTreeWidget, "effectOptions")
    rows = [
        tree.topLevelItem(i).child(j)
        for i in range(tree.topLevelItemCount())
        for j in range(tree.topLevelItem(i).childCount())
    ]
    tree.setCurrentItem(
        next(r for r in rows if r.data(0, Qt.ItemDataRole.UserRole).name == "Sleep")
    )
    assert dlg.findChild(QCheckBox, "repeatSave").isChecked()
    _d20s(monkeypatch, 1, 1)
    next(b for b in dlg.findChildren(QPushButton) if b.text() == "Apply").click()
    (effect,) = repeat_saves(tiger)
    assert effect["repeat_save"]["on_fail"] == ["Unconscious"]
    assert effect["repeat_save"]["also"] == ["Sleep"]
