"""Features and level builders of the subclass in
content/classes/artificer/subclasses/artificer_reanimator.py.

Expected values come from its 2024 text in SourceTexts/SubclassTexts2024/
(quoted beside each assertion), never from the engine's own output."""

from content.classes.artificer.subclasses.artificer_reanimator import (
    ReanimatedCompanion,
)
from rules.classes import CharacterClass
from engine.spells.summons import (
    OnZeroHp,
    SummonContext,
    SummonCost,
    SummonLifetime,
    SummonTurn,
    WhenFull,
)
from tests._summons import cached_build, only_spec

DESSIE_BUILD = "Y2024_Artificer_Reanimator_Dessie"

# ---------------------------------------------------------------------------
# Reanimated Companion


def test_the_reanimated_companion_spec_follows_its_rules_text():
    sheet = cached_build(DESSIE_BUILD)
    spec = only_spec(sheet, ReanimatedCompanion)
    assert spec.name == "Reanimated Companion"
    assert spec.choices(sheet) == []
    # "You can have only one companion at a time and can't create one while
    # your companion is present."
    assert spec.max_out == 1
    assert spec.when_full is WhenFull.REFUSED
    # "It lasts until you finish a Long Rest ... It immediately drops to 0
    # Hit Points and dies (triggering its Death Burst trait) if you die."
    assert spec.lifetime is SummonLifetime.UNTIL_LONG_REST
    assert spec.on_zero_hp is OnZeroHp.DIES
    assert spec.drops_with_owner is True
    # "In combat, the companion acts during your turn."
    assert spec.turn is SummonTurn.AFTER_OWNER
    # "Once you create a companion, you can't do so again until you finish a
    # Long Rest or expend a spell slot to create one."
    assert spec.costs == (SummonCost(), SummonCost(spell_slot=1))
    assert spec.count(sheet, SummonContext()) == 1


def test_the_reanimated_companion_builds_its_stat_block():
    sheet = cached_build(DESSIE_BUILD)
    spec = only_spec(sheet, ReanimatedCompanion)
    companion = spec.build(sheet, SummonContext())
    assert companion.combatant_type == "Reanimated Companion"
    artificer_level = sheet.get_class_level(CharacterClass.ARTIFICER)
    assert companion.hp == 5 + 5 * artificer_level
    assert companion.ac == 10 + sheet.get_intelligence_modifier()
    assert [t.name for t in companion.traits or []] == [
        "Death Burst",
        "Lightning Absorption",
    ]
