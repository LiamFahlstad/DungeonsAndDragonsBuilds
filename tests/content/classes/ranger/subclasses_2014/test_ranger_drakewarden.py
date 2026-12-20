"""Features and level builders of the 2014 subclass in
content/classes/ranger/subclasses_2014/ranger_drakewarden.py.
Like every subclass here, it starts at level 3 (house rule).

Expected values come from its 2014 text (PHB, Xanathar's, Tasha's;
SourceTexts/SubclassTexts2014/), never from the engine's own output."""

import pytest
from content.classes.ranger.subclasses_2014.ranger_drakewarden import (
    DRACONIC_ESSENCE_TYPES,
    DrakeCompanion,
)
from rules.classes import CharacterClass
from rules.damage import DamageType
from engine.spells.summons import (
    OnZeroHp,
    SummonContext,
    SummonCost,
    SummonLifetime,
    SummonTurn,
    WhenFull,
)
from tests._summons import cached_build, feature_of, only_spec

HANNA_BUILD = "Y2024_Ranger_Drakewarden_Hanna"

# ---------------------------------------------------------------------------
# Drake Companion


def test_the_drake_spec_follows_its_rules_text():
    sheet = cached_build(HANNA_BUILD)
    spec = only_spec(sheet, DrakeCompanion)
    assert spec.name == "Drake Companion"
    # "Whenever you summon the drake, choose a damage type listed in its
    # Draconic Essence trait."
    assert spec.choice_label == "Draconic Essence"
    assert spec.choices(sheet) == ["Acid", "Cold", "Fire", "Lightning", "Poison"]
    # "The drake remains until it is reduced to 0 hit points, until you use
    # this feature to summon the drake again, or until you die."
    assert spec.lifetime is SummonLifetime.UNTIL_DISMISSED
    assert spec.when_full is WhenFull.REPLACES
    assert spec.max_out == 1
    assert spec.on_zero_hp is OnZeroHp.VANISHES
    assert spec.drops_with_owner is True
    # "In combat, the drake shares your initiative count, but it takes its
    # turn immediately after yours."
    assert spec.turn is SummonTurn.AFTER_OWNER
    # "Once you summon the drake, you can't do so again until you finish a
    # long rest, unless you expend a spell slot of 1st level or higher."
    assert spec.costs == (SummonCost(), SummonCost(spell_slot=1))
    assert spec.count(sheet, SummonContext()) == 1
    assert spec.duration_seconds is None


@pytest.mark.parametrize("damage_type", DRACONIC_ESSENCE_TYPES, ids=lambda d: d.value)
def test_each_draconic_essence_builds_a_drake_of_that_type(damage_type: DamageType):
    sheet = cached_build(HANNA_BUILD)
    spec = only_spec(sheet, DrakeCompanion)
    drake = spec.build(sheet, SummonContext(choice=damage_type.value))
    assert drake.combatant_type == "Drake Companion"
    assert [e.damage_types for e in drake.damage_immunities or []] == [[damage_type]]
    (infused,) = drake.reactions or []
    assert f"extra 1d6 {damage_type.value} damage" in infused.description
    ranger_level = sheet.get_class_level(CharacterClass.RANGER)
    assert drake.hp == 5 + 5 * ranger_level


def test_no_choice_builds_the_drake_with_the_builds_own_essence():
    sheet = cached_build(HANNA_BUILD)
    feature = feature_of(sheet, DrakeCompanion)
    assert isinstance(feature, DrakeCompanion)
    (spec,) = feature.summons(sheet)
    own = spec.build(sheet, SummonContext())
    assert feature.damage_type is not None
    assert [e.damage_types for e in own.damage_immunities or []] == [
        [feature.damage_type]
    ]


def test_a_drake_with_no_essence_chosen_by_the_build_falls_back_to_fire():
    sheet = cached_build(HANNA_BUILD)
    (spec,) = DrakeCompanion().summons(sheet)
    drake = spec.build(sheet, SummonContext())
    assert [e.damage_types for e in drake.damage_immunities or []] == [
        [DamageType.FIRE]
    ]
