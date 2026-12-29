"""One spell slot a turn, in the fight core (combat/fight/resources.py's
second_slot_lack, paying.py, turn_passing.py).

Expected values come from the 2024 rules on casting spells: "On a turn, you
can expend only one spell slot to cast a spell." A turn is anyone's turn, so
a caster who spent a slot on its own can spend another on an enemy's, as a
Reaction. A cantrip or a free casting expends no slot."""

from dataclasses import replace

import pytest

from combat.fight.asker import ScriptedAsker
from combat.fight.fight import Fight
from combat.fight.initiative import RolledTurn, start_fight
from combat.fight.logger import RecordingLogger
from combat.fight.paying import pay_for_effect
from combat.fight.resources import effect_lacks
from combat.fight.saves import CustomEffect, EffectOption, OptionKind
from combat.fight.step import Step
from combat.fight.turn_passing import pass_turn
from combat.turns import ActionCost, Phase

SECOND_SLOT = "Spell slots: already spent one this turn"


def _creature(name: str) -> dict:
    return {"name": name, "hp": 7, "max_hp": 7, "conditions": []}


@pytest.fixture
def cleric() -> dict:
    return {**_creature("Cleric"), "spell_slots": {1: 4}}


@pytest.fixture
def step(cleric) -> Step:
    """The Cleric's turn, in a fight with a Goblin, whose turn is next."""
    order = [cleric, _creature("Goblin")]
    fight = Fight(
        characters=list(order), initiative_order=list(order), phase=Phase.COMBAT
    )
    return Step(fight, RecordingLogger(), ScriptedAsker())


def _casting(name: str, cost: ActionCost, slot: int | None = 1) -> CustomEffect:
    """A level 1 spell cast with a slot of level `slot`, or free."""
    spell = EffectOption(name, OptionKind.SPELL, spell_level=1, counts_uses=True)
    return CustomEffect(name=name, pick=spell, slot_level=slot, action_cost=cost)


HEALING_WORD = _casting("Healing Word", ActionCost.BONUS_ACTION)
GUIDING_BOLT = _casting("Guiding Bolt", ActionCost.ACTION)
SHIELD = _casting("Shield", ActionCost.REACTION)


def _lacks(step: Step, caster: dict, effect: CustomEffect) -> list[str]:
    return [lack for lack in effect_lacks(step.fight.phase, caster, effect) if lack]


def test_a_second_slot_on_the_same_turn_is_asked_about(step, cleric):
    assert _lacks(step, cleric, HEALING_WORD) == []
    pay_for_effect(step, cleric, HEALING_WORD, "Healing Word")
    assert _lacks(step, cleric, GUIDING_BOLT) == [SECOND_SLOT]


@pytest.mark.parametrize("goes_ahead, slots_left", [(True, 2), (False, 3)])
def test_the_gm_decides_about_the_second_slot(step, cleric, goes_ahead, slots_left):
    pay_for_effect(step, cleric, HEALING_WORD, "Healing Word")
    step.asker.go_ahead_anyway = lambda char, doing, missing: goes_ahead
    pay_for_effect(step, cleric, GUIDING_BOLT, "Guiding Bolt")
    assert cleric["spell_slots"] == {1: slots_left}


def test_a_casting_without_a_slot_is_free_after_one_with_a_slot(step, cleric):
    pay_for_effect(step, cleric, HEALING_WORD, "Healing Word")
    free = _casting("Guiding Bolt", ActionCost.ACTION, slot=None)
    assert _lacks(step, cleric, free) == []


def test_a_casting_without_a_slot_leaves_the_turns_slot(step, cleric):
    free = _casting("Healing Word", ActionCost.BONUS_ACTION, slot=None)
    pay_for_effect(step, cleric, free, "Healing Word")
    assert _lacks(step, cleric, GUIDING_BOLT) == []


def test_a_slot_that_casts_no_spell_leaves_the_turns_slot(step, cleric):
    by_hand = CustomEffect(name="Turned into Focus", slot_level=1)
    pay_for_effect(step, cleric, by_hand, "Turned into Focus")
    assert cleric["spell_slots"] == {1: 3}
    assert _lacks(step, cleric, GUIDING_BOLT) == []


def test_a_spell_cast_earlier_leaves_the_turns_slot(step, cleric):
    """Armor of Agathys deals its Cold damage as its wearer is hit, scaled by
    the slot it was cast with: that's no casting."""
    cast = _casting("Armor of Agathys: Cold damage", ActionCost.REACTION)
    assert cast.pick is not None
    retaliation = replace(
        cast, pick=replace(cast.pick, counts_uses=False), action_cost=None
    )
    pay_for_effect(step, cleric, retaliation, "Armor of Agathys: Cold damage")
    assert _lacks(step, cleric, SHIELD) == []


def test_a_reaction_spell_can_be_cast_with_a_slot_on_the_next_creatures_turn(
    step, cleric
):
    pay_for_effect(step, cleric, GUIDING_BOLT, "Guiding Bolt")
    assert _lacks(step, cleric, SHIELD) == [SECOND_SLOT]
    pass_turn(step, monsters_roll=False)
    assert step.fight.current_turn_name() == "Goblin"
    assert _lacks(step, cleric, SHIELD) == []


def test_a_slot_spent_before_initiative_leaves_the_first_turns_slot(cleric):
    fight = Fight(characters=[cleric], phase=Phase.INITIATIVE)
    step = Step(fight, RecordingLogger(), ScriptedAsker())
    pay_for_effect(step, cleric, HEALING_WORD, "Healing Word")
    fight.phase = Phase.COMBAT
    assert _lacks(step, cleric, GUIDING_BOLT) == []


def test_a_slot_spent_on_the_last_fights_last_turn_is_forgotten(cleric):
    cleric["slot_spent_this_turn"] = True
    fight = Fight(characters=[cleric], phase=Phase.INITIATIVE)
    step = Step(fight, RecordingLogger(), ScriptedAsker())
    assert _lacks(step, cleric, GUIDING_BOLT) == []
    assert start_fight(step, [RolledTurn([cleric], 12)], ask_ties=False)
    assert _lacks(step, cleric, GUIDING_BOLT) == []
