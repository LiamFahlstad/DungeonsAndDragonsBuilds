"""A stat block's row that goes off as its owner drops to 0 Hit Points and
lands on the creatures around it (a Death Burst: the Curse Channeler of the
Black Tongues' Curse Burst, "bursts when it dies ... each creature in a
10-foot Emanation originating from the channeler"), aimed with
TriggerAim.OTHERS; the turn column's button for a legendary action that
makes another attack (Harald's "Lightning (Costs 1 Action)"); and a triggered
row whose Reaction only its trigger says (`reaction=True`, DI-167)."""

import random

import attr
import pytest
from PyQt6.QtWidgets import QDialog, QMessageBox

from builds.characters.y2024_barbarian_berserker_ymira_skullcrusher import (
    Y2024BarbarianBerserkerYmiraSkullcrusherCharacterBuilder as Ymira,
)
from combat.lasting_effects.damage_firings import drop_firings
from combat.lasting_effects.triggers import attack_roll_firings
from combat.lasting_effects.firings import TriggerChoice, TriggerMode
from combat.lasting_effects.outcomes import DropOutcome
from combat.fight.monster_actions import monster_actions
from combat.fight.picker.trigger_rows import triggered_rows
from content.monsters.cr_1.monsters_homebrew import CurseChannelerOfTheBlackTongues
from content.monsters.cr_4.monsters_homebrew import VoldWarlordOfTheBlackTongues
from content.monsters.cr_7.monsters_homebrew import HaraldCursed
from combat_effects.triggers import CombatTrigger, TriggerAim, TriggerEvent
from engine.creatures.monster_abilities import MonsterAbility
from tests._combat_ui import make_ui


def test_others_needs_no_other_creature_in_the_event():
    trigger = CombatTrigger(TriggerEvent.DROPS_TO_ZERO, aim=TriggerAim.OTHERS)
    assert trigger.aim is TriggerAim.OTHERS
    with pytest.raises(ValueError):
        CombatTrigger(TriggerEvent.DROPS_TO_ZERO, aim=TriggerAim.ANOTHER)


@pytest.fixture(autouse=True)
def no_modal_dialogs(monkeypatch):
    def refuse(*args, **kwargs):
        raise AssertionError(f"unexpected modal dialog: {args[1:3]}")

    monkeypatch.setattr(QDialog, "exec", refuse)
    monkeypatch.setattr(QMessageBox, "warning", refuse)
    monkeypatch.setattr(QMessageBox, "question", refuse)


class Answers:
    """Stands in for the pop-up: applies every firing, aiming one aimed at
    other creatures at `aim_at`."""

    def __init__(self, aim_at=()):
        self.aim_at = list(aim_at)
        self.asked: list[str] = []

    def __call__(self, firings):
        self.asked += [f.question for f in firings]
        aimed = tuple(
            (f, tuple(c for c in self.aim_at if any(c is o for o in f.others)))
            for f in firings
        )
        return TriggerChoice(apply=tuple(firings), aimed=aimed)


def _named(ui, part: str) -> dict:
    return next(c for c in ui.characters if part in c["name"])


@pytest.fixture
def fight(tmp_path, monkeypatch):
    """Ymira against a Curse Channeler, Harald and Vold, on Ymira's turn.
    Dice: every d20 a 5 (the burst's DC 12 save fails), damage dice their
    maximum."""
    monkeypatch.setattr(random, "randint", lambda a, b: 5 if b == 20 else b)
    ui = make_ui(
        tmp_path,
        [
            CurseChannelerOfTheBlackTongues(),
            HaraldCursed(),
            VoldWarlordOfTheBlackTongues(),
        ],
        [Ymira().build()],
    )
    ymira = ui.characters[0]
    channeler = _named(ui, "Channeler")
    harald, vold = _named(ui, "Harald"), _named(ui, "Vold")
    for char, value in zip(ui.characters, (20, 15, 10, 5)):
        ui._initiative_inputs[id(char)].setText(str(value))
    ui._start_combat()
    ui._select_character(ymira)
    return ui, ymira, channeler, harald, vold


def test_curse_burst_asks_even_when_the_channeler_is_killed_outright(fight):
    _, ymira, channeler, _, _ = fight
    # 60 damage at 22 Hit Points: 38 past 0, past its maximum of 22.
    outcome = DropOutcome(channeler, ymira, 60, 38)
    found, spent = drop_firings(outcome, triggered_rows, maximum=22)
    assert spent == []
    (firing,) = found
    assert firing.row.name == "Curse Burst"
    # Not optional, but who's near it is the GM's to say.
    assert firing.mode is TriggerMode.ASK
    assert "It goes on the creatures near" in firing.question


def test_curse_burst_lands_on_the_creatures_picked_not_the_channeler(fight):
    ui, ymira, channeler, harald, _ = fight
    answers = Answers(aim_at=[ymira])
    ui._ask_triggers = answers
    ymira_hp, harald_hp = ymira["hp"], harald["hp"]
    ui._set_targets([channeler])
    ui.damage_input.setText("30 slashing")
    ui._apply_damage_checked()
    assert len(answers.asked) == 1 and "Curse Burst" in answers.asked[0]
    assert channeler["hp"] == 0
    # 2d6 at its maximum, a failed save: 12 Necrotic, Ymira's alone.
    assert ymira["hp"] == ymira_hp - 12
    assert harald["hp"] == harald_hp


def test_curse_burst_with_nobody_picked_goes_on_nobody(fight):
    ui, ymira, channeler, _, _ = fight
    ui._ask_triggers = Answers(aim_at=[])
    ymira_hp = ymira["hp"]
    ui._set_targets([channeler])
    ui.damage_input.setText("30 slashing")
    ui._apply_damage_checked()
    assert channeler["hp"] == 0
    assert ymira["hp"] == ymira_hp
    assert "Curse Burst: no creature picked to go on, not used" in (
        ui._status_label.text()
    )


def test_a_legendary_action_button_rolls_the_attack_it_makes(fight, monkeypatch):
    ui, ymira, _, harald, _ = fight
    monkeypatch.setattr(random, "randint", lambda a, b: 15 if b == 20 else b)
    legendary = next(
        actions
        for title, actions in monster_actions(harald)
        if title == "Legendary Actions"
    )
    lightning = next(a for a in legendary if a.name == "Lightning (Costs 1 Action)")
    ui._select_character(harald)
    ui._set_targets([ymira])
    ui._use_monster_action(harald, lightning)
    # One Lightning attack: +8, then 1d6 + 6 at its maximum, its damage
    # type Harald's choice ("type" stands in until the GM types one).
    assert ui._action_result_label.text().startswith("Lightning: rolled 23 (15+8)")
    assert ui.damage_input.text() == "12 type"
    assert harald["legendary_actions_left"] == 2


def test_warlords_fury_gives_vold_advantage_once_he_is_bloodied(fight):
    ui, _, _, _, vold = fight
    ui._set_targets([vold])
    ui.damage_input.setText("45 slashing")  # 82 Hit Points: 37 left, Bloodied
    ui._apply_damage_checked()
    assert "Bloodied" in vold["conditions"]
    assert "Warlord's Fury" in vold["conditions"]


def _channeler_whose_trigger_says_its_reaction():
    """A Curse Channeler whose Black Mending says its Reaction only as
    `reaction=True` on its trigger, not as its action."""
    channeler = CurseChannelerOfTheBlackTongues()
    assert channeler.reactions is not None
    (mending,) = channeler.reactions
    (effect,) = mending.combat_effects
    effect = attr.evolve(
        effect,
        action_type=None,
        trigger=attr.evolve(effect.trigger, reaction=True),
    )
    channeler.reactions = [
        MonsterAbility(
            name=mending.name,
            description=mending.description,
            combat_effects=(effect,),
        )
    ]
    return channeler


def test_a_reaction_only_its_trigger_says_is_spent_as_its_used(tmp_path):
    ui = make_ui(
        tmp_path,
        [_channeler_whose_trigger_says_its_reaction(), HaraldCursed()],
        [Ymira().build()],
    )
    ymira, channeler, harald = (
        ui.characters[0],
        _named(ui, "Channeler"),
        _named(ui, "Harald"),
    )
    for char, value in zip(ui.characters, (20, 15, 10)):
        ui._initiative_inputs[id(char)].setText(str(value))
    ui._start_combat()

    def mendings():
        found = attack_roll_firings(ymira, harald, ui.characters, triggered_rows)
        return [f for f in found if f.owner is channeler]

    (firing,) = mendings()
    assert firing.row.reaction_unsaid
    hp = harald["hp"] = harald["hp"] - 20
    assert ui._use_trigger(firing, [], [harald])
    assert harald["hp"] > hp  # healed
    assert channeler["action_uses"]["Reaction"] == 1
    # Its Reaction used, it isn't offered again this round.
    assert mendings() == []
