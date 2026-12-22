"""The trigger pop-up (combat/ui/trigger_prompt.py): a box for damage only
some targets take, under the row it comes with (DI-168: Divine Smite's 1d8
more "if the target is a Fiend or an Undead")."""

from PyQt6.QtWidgets import QCheckBox

from combat.fight.picker.spell_rows import spell_option
from combat.lasting_effects.firings import HitFiring, TriggerMode, TriggerRow
from combat.lasting_effects.outcomes import AttackOutcome
from combat.ui.trigger_prompt import TriggerPrompt
from content.spells.spell_factory import SpellFactory
from tests._combat_ui import qapp

PALADIN = {"name": "Paladin", "spell_save_dc": 14, "spell_attack_bonus": 6}
ZOMBIE = {"name": "Zombie"}


def _smite_firing() -> HitFiring:
    spell = SpellFactory.create("Divine Smite")
    (effect,) = spell.combat_effects() or []
    assert effect.trigger is not None
    row = TriggerRow(
        name="Divine Smite",
        trigger=effect.trigger,
        option=spell_option(spell, PALADIN),
    )
    outcome = AttackOutcome(PALADIN, ZOMBIE, True)
    return HitFiring(PALADIN, ZOMBIE, row, TriggerMode.ASK, outcome)


def _conditional_boxes(prompt: TriggerPrompt) -> list[QCheckBox]:
    return prompt.findChildren(QCheckBox, "triggerConditional")


def test_the_fiend_or_undead_damage_has_a_box_unchecked():
    qapp()
    prompt = TriggerPrompt(None, [_smite_firing()])
    (box,) = _conditional_boxes(prompt)
    assert box.text() == ("+1d8 Radiant if the target is a Fiend or an Undead (Zombie)")
    assert not box.isChecked()


def test_apply_gives_the_parts_ticked():
    qapp()
    firing = _smite_firing()
    prompt = TriggerPrompt(None, [firing])
    (box,) = _conditional_boxes(prompt)
    box.setChecked(True)
    prompt.apply_button.click()
    assert prompt.choice().conditional_for(firing) == (0,)


def test_left_unticked_it_gives_none():
    qapp()
    firing = _smite_firing()
    prompt = TriggerPrompt(None, [firing])
    prompt.apply_button.click()
    assert prompt.choice().conditional_for(firing) == ()
