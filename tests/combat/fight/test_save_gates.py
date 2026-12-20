"""Gates on who an effect works on and on a target's save (Notes/combat-
effects-plan/, step 9.10): CombatEffect.gates (model/content/combat_gates.py),
settled for each target where the simulator rolls the save
(combat/fight/gates.py).

Expected values are the rules text's (2024):

- Hold Person: "Choose a Humanoid that you can see within range."
- Charm Person: "One Humanoid you can see within range makes a Wisdom
  saving throw. It does so with Advantage if you or your allies are
  fighting it."
- Turn Undead: "each Undead of your choice within 30 feet of you".
- Shatter: "A Construct has Disadvantage on the save."
- Ensnaring Strike: "A Large or larger creature has Advantage on this save."
- Sleep: "Creatures that don't sleep, such as elves, or that have Immunity
  to the Exhaustion condition automatically succeed on saves against this
  spell."
- Enlarge/Reduce: "If the target is an unwilling creature, it can make a
  Constitution saving throw. On a successful save, the spell has no
  effect."
- Ebon Blade's Death Coil: "Your creature type becomes Undead."
"""

import random

import pytest
from PyQt6.QtWidgets import QDialog, QMessageBox

from character_content.features.class_features.cleric.cleric_features import (
    ChannelDivinity,
)
from character_content.features.subclass_features.paladin.paladin_ebon_blade_features import (
    DeathCoil,
)
from character_content.spells.spell_classes import (
    CharmPerson,
    EnlargeReduce,
    EnsnaringStrike,
    Friends,
    HoldPerson,
    Shatter,
    Sleep,
)
from combat.encounters.basic_stat_blocks import Pirate, Tiger
from combat.effects.always_on import SaveAgainst
from combat.fight.picker.spell_rows import spell_options
from combat.fight.gates import creature_type_of, gated_save, unaffected_text
from combat.fight.saves import CustomEffect, roll_save, save_against, save_reminder
from rules.abilities import Ability
from rules.classes import CharacterClass
from rules.conditions import Condition
from rules.creatures import CreatureSize
from model.creatures.combatants import MonsterType
from model.content.combat_effect import CombatEffect, EffectRoll
from model.content.combat_gates import (
    CombatGates,
    CreatureType,
    GateSide,
    SaveGate,
    SaveGateResult,
)
from tests._combat_ui import make_ui
from combat.effects.roll_modes import DISADVANTAGE, NEUTRAL


def _gates(spell, row: int = 0) -> CombatGates:
    gates = spell().combat_effects()[row].gates
    assert gates is not None
    return gates


def _against(spell, row: int = 0, user_side: bool | None = None) -> SaveAgainst:
    return SaveAgainst(
        spell=True,
        gates=_gates(spell, row),
        user_on_party_side=user_side,
        gate_label=spell.rules.name,
    )


def _monster(
    kind: MonsterType | None = None, size: CreatureSize | None = None, **more
) -> dict:
    char = {"name": "Ogre", "conditions": [], "traits": [], **more}
    if kind is not None:
        char["monster_type"] = kind
    if size:
        char["size"] = size
    return char


PLAYER = {"name": "Clover", "conditions": [], "_is_player": True}


# ---------------------------------------------------------------------------
# The model


def test_gates_read_back_as_they_were_written():
    effect = CombatEffect(
        roll=EffectRoll.SAVE,
        save_ability=Ability.WISDOM,
        gates=CombatGates(
            creature_types=(CreatureType.HUMANOID,),
            saves=(
                SaveGate(SaveGateResult.ADVANTAGE, size_at_least=CreatureSize.LARGE),
                SaveGate(SaveGateResult.NO_SAVE, side=GateSide.USERS),
                SaveGate(SaveGateResult.SUCCEEDS, immune_to=(Condition.EXHAUSTION,)),
                SaveGate(SaveGateResult.FAILS, conditions=(Condition.CHARMED,)),
                SaveGate(SaveGateResult.SUCCEEDS, when="it doesn't sleep"),
            ),
        ),
    )
    data = effect.to_dict()
    assert data["gates"]["saves"][0] == {"gives": "Advantage", "size_at_least": "Large"}
    assert CombatEffect.from_dict(data) == effect


@pytest.mark.parametrize(
    "data, problem",
    [
        ({"gates": {}}, "creature_types or saves"),
        ({"gates": {"creature_types": ["Dragonborn"]}}, "Dragonborn"),
        ({"gates": {"saves": [{"creature_types": ["Ooze"]}]}}, "needs 'gives'"),
        ({"gates": {"saves": [{"gives": "Advantage"}]}}, "says when it holds"),
        ({"gates": {"saves": [{"gives": "Advantage", "size": "Large"}]}}, "size"),
    ],
)
def test_wrong_gates_are_refused(data, problem):
    data = {"roll": "save", "save_ability": "Wisdom", **data}
    with pytest.raises(ValueError, match=problem):
        CombatEffect.from_dict(data, "Hold Person")


def test_a_save_gate_needs_a_save():
    with pytest.raises(ValueError, match="for a 'save' only"):
        CombatEffect(
            gates=CombatGates(
                saves=(SaveGate(SaveGateResult.ADVANTAGE, when="it's angry"),)
            )
        )


def test_the_picker_row_says_its_gates():
    clover = {"name": "Clover", "conditions": []}
    (hold,) = spell_options(HoldPerson(), clover)
    assert hold.gates == _gates(HoldPerson)
    assert "It affects only a Humanoid." in hold.note
    (shatter,) = spell_options(Shatter(), clover)
    assert "A Construct has Disadvantage on the save." in shatter.note


# ---------------------------------------------------------------------------
# Creature types


def test_creature_types():
    assert creature_type_of(PLAYER) is CreatureType.HUMANOID
    assert creature_type_of(_monster(MonsterType.GIANT)) is CreatureType.GIANT
    # A summon's "Celestial or Fey or Fiend (your choice)" is no one type.
    assert creature_type_of(_monster()) is None
    undead = {**PLAYER, "_feature_objects": [DeathCoil()]}
    assert creature_type_of(undead) is CreatureType.UNDEAD


def test_hold_person_passes_over_a_non_humanoid():
    gates = _gates(HoldPerson)
    assert (
        unaffected_text(_monster(MonsterType.GIANT), gates, "Hold Person")
        == "Ogre is a Giant: Hold Person affects only a Humanoid"
    )
    assert unaffected_text(PLAYER, gates, "Hold Person") == ""
    # Not known: it's applied, as the GM picked the target.
    assert unaffected_text(_monster(), gates, "Hold Person") == ""


def test_turn_undead_works_only_on_undead(make_character):
    cleric = make_character(levels={CharacterClass.CLERIC: 2})
    effects = ChannelDivinity().combat_effects(cleric)
    (turn,) = [e for e in effects if e.name == "Turn Undead"]
    assert (
        unaffected_text(_monster(MonsterType.UNDEAD), turn.gates, "Turn Undead") == ""
    )
    assert unaffected_text(PLAYER, turn.gates, "Turn Undead")
    undead = {**PLAYER, "_feature_objects": [DeathCoil()]}
    assert unaffected_text(undead, turn.gates, "Turn Undead") == ""
    assert unaffected_text(undead, _gates(HoldPerson), "Hold Person")


def test_friends_works_only_on_humanoids():
    assert unaffected_text(_monster(MonsterType.BEAST), _gates(Friends), "Friends")


# ---------------------------------------------------------------------------
# Save gates


def _modes(gated) -> list[tuple[str, str, str]]:
    return [(label, m.mode.value, m.when) for label, m in gated.sources]


def test_shatter_gives_a_construct_disadvantage():
    construct = gated_save(
        _monster(MonsterType.CONSTRUCT), _against(Shatter), "Shatter"
    )
    assert _modes(construct) == [("Shatter", "Disadvantage", "")]
    assert (
        gated_save(_monster(MonsterType.GIANT), _against(Shatter), "Shatter").sources
        == ()
    )
    unknown = gated_save(_monster(), _against(Shatter), "Shatter")
    assert _modes(unknown) == [("Shatter", "Disadvantage", "it's a Construct")]


def test_shatters_disadvantage_counts_in_the_roll():
    plan = save_reminder(
        _monster(MonsterType.CONSTRUCT), Ability.CONSTITUTION, _against(Shatter)
    )
    assert plan.mode == DISADVANTAGE
    assert save_reminder(
        _monster(MonsterType.HUMANOID), Ability.CONSTITUTION, _against(Shatter)
    ).mode == (NEUTRAL)


@pytest.mark.parametrize(
    "size, modes",
    [
        (CreatureSize.LARGE, [("Ensnaring Strike", "Advantage", "")]),
        (CreatureSize.GARGANTUAN, [("Ensnaring Strike", "Advantage", "")]),
        (CreatureSize.MEDIUM, []),
        (None, [("Ensnaring Strike", "Advantage", "it's Large or larger")]),
    ],
)
def test_ensnaring_strike_gives_a_large_creature_advantage(size, modes):
    gated = gated_save(
        _monster(size=size), _against(EnsnaringStrike), "Ensnaring Strike"
    )
    assert _modes(gated) == modes


def test_sleep_on_a_creature_immune_to_exhaustion_succeeds():
    undead = _monster(MonsterType.UNDEAD, condition_immunities=["Exhaustion"])
    gated = gated_save(undead, _against(Sleep), "Sleep")
    assert gated.succeeds.startswith("Sleep: a creature with Immunity to Exhaustion")
    result = roll_save(
        undead, Ability.WISDOM, 30, NEUTRAL, typed=1, against=_against(Sleep)
    )
    assert result.success and result.total is None


def test_sleep_on_anyone_else_notes_that_one_that_doesnt_sleep_succeeds():
    gated = gated_save(_monster(MonsterType.HUMANOID), _against(Sleep), "Sleep")
    assert not gated.succeeds
    assert gated.notes == (
        "Sleep: succeeds automatically if it doesn't sleep (an Elf, for one)",
    )


def test_charm_person_has_advantage_against_one_its_user_is_fighting():
    # The user is on the party's side; the Ogre isn't.
    fighting = gated_save(
        _monster(MonsterType.HUMANOID), _against(CharmPerson, 0, True), "Charm"
    )
    assert _modes(fighting) == [("Charm", "Advantage", "")]
    ally = gated_save(PLAYER, _against(CharmPerson, 0, True), "Charm")
    assert ally.sources == ()
    unknown = gated_save(PLAYER, _against(CharmPerson), "Charm")
    assert _modes(unknown) == [("Charm", "Advantage", "it's fighting its user")]


@pytest.mark.parametrize("row", [0, 1])  # Enlarge, Reduce
def test_enlarge_reduces_willing_target_makes_no_save(row):
    against = _against(EnlargeReduce, row, user_side=True)
    willing = roll_save(PLAYER, Ability.CONSTITUTION, 15, NEUTRAL, against=against)
    assert (willing.success, willing.skipped, willing.total) == (False, True, None)
    assert "makes no save" in willing.note
    unwilling = gated_save(_monster(MonsterType.GIANT), against, "Enlarge/Reduce")
    assert unwilling == type(unwilling)()  # it saves, as anyone does


def test_save_against_takes_the_rows_gates_and_its_users_side():
    (hold,) = spell_options(HoldPerson(), {"name": "Clover", "conditions": []})
    against = save_against(hold, "Paralyzed", PLAYER)
    assert (against.gates, against.user_on_party_side) == (hold.gates, True)
    assert save_against(hold, "Paralyzed").user_on_party_side is None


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
    """A Pirate (a Humanoid, the source) and a Tiger (a Beast, the target),
    both on the monsters' side."""
    ui = make_ui(tmp_path, [Pirate(), Tiger()])
    pirate, tiger = ui.characters
    for char, value in zip(ui.characters, (15, 10)):
        ui._initiative_inputs[id(char)].setText(str(value))
    ui._start_combat()
    pirate["monster_type"] = MonsterType.HUMANOID
    tiger["monster_type"] = MonsterType.BEAST
    ui._select_character(pirate)
    ui._select_target_character(tiger)
    return ui, pirate, tiger


def _effect(spell, pirate: dict, row: int = 0, **more) -> CustomEffect:
    option = spell_options(spell(), pirate)[row]
    return CustomEffect(
        name=option.name,
        ability=option.ability,
        dc=14,
        condition=option.condition,
        pick=option,
        **more,
    )


def test_hold_person_on_a_beast_does_nothing(fight, monkeypatch):
    ui, pirate, tiger = fight
    monkeypatch.setattr(random, "randint", lambda low, high: 1)  # would fail
    ui._apply_custom_effect(_effect(HoldPerson, pirate))
    assert "Paralyzed" not in tiger["conditions"]
    log = str(ui._read_log())
    assert "Tiger is a Beast: Hold Person affects only a Humanoid" in log
    assert "Wisdom save" not in log


def test_enlarge_on_an_ally_lands_without_a_save(fight, monkeypatch):
    ui, pirate, tiger = fight
    monkeypatch.setattr(random, "randint", lambda low, high: 20)  # would succeed
    ui._apply_custom_effect(_effect(EnlargeReduce, pirate, 0))
    assert "Enlarge/Reduce" in tiger["conditions"]
    assert "Tiger skips a DC 14 Constitution save" in str(ui._read_log())


def test_shatter_on_a_construct_rolls_with_disadvantage(fight, monkeypatch):
    ui, pirate, tiger = fight
    tiger["monster_type"] = MonsterType.CONSTRUCT
    rolls = iter((15, 3))
    monkeypatch.setattr(random, "randint", lambda low, high: next(rolls, 4))
    ui._apply_custom_effect(_effect(Shatter, pirate, damage=[(10, "Thunder")]))
    # The lower d20 (3) + CON +2.
    assert (
        "Tiger fails a DC 14 Constitution save against Shatter, rolled 5,"
        " Shatter: Disadvantage" in str(ui._read_log())
    )
