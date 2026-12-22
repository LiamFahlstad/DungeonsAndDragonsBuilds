"""picked_effect: what a picker row applies picked and nothing edited, as the
trigger pop-up's Apply uses it. Divine Smite: "The target takes an extra 2d8
Radiant damage from the strike. The damage increases by 1d8 if the target is a
Fiend or an Undead" (DI-168: the trigger pop-up's Apply dropped that 1d8)."""

import random

import pytest

from combat.fight.picked import picked_effect
from combat.fight.picker.spell_rows import spell_option
from combat.lasting_effects.outcomes import AttackOutcome
from content.spells.spell_factory import SpellFactory

PALADIN = {"name": "Paladin", "spell_save_dc": 14, "spell_attack_bonus": 6}


@pytest.fixture(autouse=True)
def every_die_a_1(monkeypatch):
    monkeypatch.setattr(random, "randint", lambda low, high: 1)


def _smite():
    return spell_option(SpellFactory.create("Divine Smite"), PALADIN)


def test_the_fiend_or_undead_damage_ticked_goes_to_that_target_only():
    zombie, ogre = {"name": "Zombie"}, {"name": "Ogre"}
    effect = picked_effect(_smite(), {}, ticked=(0,), target=zombie)
    assert effect is not None
    assert effect.damage == [(2, "Radiant")]  # 2d8, each a 1
    assert effect.conditional_on(zombie) == [(1, "Radiant")]  # 1d8 more
    assert effect.conditional_on(ogre) == []


def test_nothing_ticked_deals_no_conditional_damage():
    zombie = {"name": "Zombie"}
    effect = picked_effect(_smite(), {}, target=zombie)
    assert effect is not None
    assert effect.conditional_damage == ()
    assert effect.conditional_on(zombie) == []


def test_a_critical_hit_rolls_the_ticked_dice_twice_too():
    # Rules Glossary, Critical Hit: roll the attack's damage dice twice; a
    # smite's dice are part of the strike's damage.
    zombie = {"name": "Zombie"}
    hit = AttackOutcome(PALADIN, zombie, True, critical=True)
    effect = picked_effect(_smite(), {}, hit, PALADIN, ticked=(0,), target=zombie)
    assert effect is not None
    assert effect.damage == [(4, "Radiant")]  # 4d8
    assert effect.conditional_on(zombie) == [(2, "Radiant")]  # 2d8


def test_ticked_damage_with_no_target_is_refused():
    with pytest.raises(ValueError):
        picked_effect(_smite(), {}, ticked=(0,))
