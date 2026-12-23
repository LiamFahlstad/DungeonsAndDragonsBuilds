"""Spell.summons: a spell summons nothing unless its class overrides
summons() (content/spells/spell_summons.py has the factories;
Notes/summon-framework-plan.md, S4.2, and Notes/spell-identity-plan.md,
step 2)."""

from functools import cache

import pytest

from content.spells.spell_factory import ClassSpell, SpellFactory
from rules.abilities import Ability
from engine.spells.spell import Spell
from engine.spells.summons import SummonContext, SummonSpec
from engine.character.view import CharacterView
from tests._builds import build

# Any build will do: Spell.summons hands the character to nothing yet.
WILDFIRE_BUILD = "Y2014DruidWildfireEmberAshgroveCharacterBuilder"


@cache
def _sheet():
    return build(WILDFIRE_BUILD)


def _never_built(character: CharacterView, ctx: SummonContext):
    raise AssertionError("the stat block isn't built in these tests")


def test_a_spell_without_an_override_summons_nothing():
    fireball = SpellFactory.create("Fireball", Ability.INTELLIGENCE)
    assert fireball.summons(_sheet(), 3) == []


def test_an_override_gets_the_ability_this_copy_is_cast_with(monkeypatch):
    spec = SummonSpec(name="Bestial Spirit", build=_never_built)
    abilities: list[Ability | None] = []

    def summons(self, character: CharacterView, slot_level: int) -> list[SummonSpec]:
        abilities.append(self.spell_casting_ability)
        return [spec]

    summon_beast = ClassSpell.named("Summon Beast")
    # monkeypatch.setattr puts the class's own summons() back when the test ends.
    monkeypatch.setattr(summon_beast, "summons", summons)

    spell = SpellFactory.create("Summon Beast", Ability.WISDOM)
    assert spell.summons(_sheet(), 2) == [spec]
    assert abilities == [Ability.WISDOM]


SUMMONING_CLASSES = [
    spell_class
    for spell_class in ClassSpell.all_classes()
    if spell_class.summons is not Spell.summons
]


@pytest.mark.parametrize(
    "spell_class", SUMMONING_CLASSES, ids=[c.rules.name for c in SUMMONING_CLASSES]
)
def test_every_summoning_class_is_summon_tagged(spell_class):
    # A spell that summons a creature carries the Summon chip.
    assert "summon" in spell_class.rules.usage_tags
