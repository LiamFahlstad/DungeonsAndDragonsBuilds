"""
Rules that Character.validate() enforces on the whole sheet:
- at most one worn body armor (a shield on top is fine);
- at most three attuned magic items (DMG: "no more than three").
"""

import pytest

from builds.test_characters.spell_slot_test_wizard5 import (
    SpellSlotTestWizard5CharacterBuilder,
)
from character_content.items import armor, items
from engine.character.character import Character


@pytest.fixture
def wizard():
    """A built wizard's sources, to add gear to."""
    return SpellSlotTestWizard5CharacterBuilder().build().sources


def attunement_items(n, is_wearing=True):
    classes = [
        items.RingOfIntellect,
        items.CloakOfProtection,
        items.BracersOfArchery,
        items.GauntletsOfStrength,
    ]
    return [cls(is_wearing=is_wearing) for cls in classes[:n]]


class TestArmorRule:
    def test_two_body_armors_rejected(self, wizard):
        wizard.add_armor(armor.LeatherArmor())
        wizard.add_armor(armor.PaddedArmor())
        with pytest.raises(ValueError, match="multiple armors"):
            Character(wizard).validate()

    def test_armor_plus_shield_allowed(self, wizard):
        wizard.add_armor(armor.LeatherArmor())
        wizard.add_armor(armor.ShieldArmor())
        Character(wizard).validate()

    def test_unworn_second_armor_allowed(self, wizard):
        wizard.add_armor(armor.LeatherArmor())
        wizard.add_armor(armor.PaddedArmor(is_wearing=False))
        Character(wizard).validate()


class TestAttunementLimit:
    def test_three_allowed(self, wizard):
        for item in attunement_items(3):
            wizard.add_item(item)
        Character(wizard).validate()

    def test_four_rejected(self, wizard):
        for item in attunement_items(4):
            wizard.add_item(item)
        with pytest.raises(ValueError, match="attune"):
            Character(wizard).validate()

    def test_unworn_items_not_attuned(self, wizard):
        for item in attunement_items(3):
            wizard.add_item(item)
        wizard.add_item(items.GauntletsOfStrength(is_wearing=False))
        Character(wizard).validate()
