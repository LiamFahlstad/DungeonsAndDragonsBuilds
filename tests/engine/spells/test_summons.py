"""SummonSpec (engine/spells/summons.py) and the Feature hooks that return it:
the dataclass defaults, and that a feature summons nothing unless it says so.
Each summoning feature's own spec is tested with its subclass
(tests/content/classes/<class>/subclasses*/)."""

import dataclasses
import pytest
from content.classes.artificer.subclasses.artificer_reanimator import (
    ReanimatedCompanion,
)
from content.classes.ranger.subclasses_2014.ranger_drakewarden import DrakeCompanion
from engine.features.feature import Feature
from engine.spells.summons import (
    OnZeroHp,
    SummonContext,
    SummonCost,
    SummonLifetime,
    SummonSpec,
    SummonTurn,
    WhenFull,
)
from tests._summons import cached_build, only_spec

DESSIE_BUILD = "Y2024_Artificer_Reanimator_Dessie"

HANNA_BUILD = "Y2024_Ranger_Drakewarden_Hanna"


def _never_built(character, ctx):
    raise AssertionError("not built in this test")


# ---------------------------------------------------------------------------
# The dataclasses


def test_a_spec_defaults_to_one_free_creature_after_its_owner_until_a_long_rest():
    spec = SummonSpec(name="Thing", build=_never_built)
    assert spec.choices(cached_build(HANNA_BUILD)) == []
    assert spec.choice_label == ""
    assert spec.count(cached_build(HANNA_BUILD), SummonContext()) == 1
    assert spec.max_out == 1
    assert spec.when_full is WhenFull.REPLACES
    assert spec.lifetime is SummonLifetime.UNTIL_LONG_REST
    assert spec.duration_seconds is None
    assert spec.turn is SummonTurn.AFTER_OWNER
    assert spec.costs == ()
    assert spec.on_zero_hp is OnZeroHp.VANISHES
    assert spec.drops_with_owner is False


def test_a_copy_of_a_spec_cant_change_the_originals_costs():
    # What Feature.adjust_summon does: a changed copy, not an edited spec.
    original = SummonSpec(name="Original", build=_never_built, costs=(SummonCost(),))
    copy = dataclasses.replace(
        original, costs=original.costs + (SummonCost(spell_slot=1),)
    )
    assert original.costs == (SummonCost(),)
    assert copy.costs == (SummonCost(), SummonCost(spell_slot=1))
    hash(original)  # frozen with no list in it, so it's hashable


def test_context_and_cost_defaults():
    assert SummonContext() == SummonContext(choice=None, slot_level=None)
    # A cost with nothing set is the summoning feature's own use.
    assert SummonCost() == SummonCost(feature_use=None, spell_slot=None)


def test_specs_contexts_and_costs_are_frozen():
    with pytest.raises(AttributeError):
        SummonContext().choice = "Fire"  # type: ignore[misc]
    with pytest.raises(AttributeError):
        SummonCost().spell_slot = 2  # type: ignore[misc]
    with pytest.raises(AttributeError):
        SummonSpec(name="Thing", build=_never_built).max_out = 2  # type: ignore[misc]


@pytest.mark.parametrize(
    "make",
    [
        lambda: SummonCost(spell_slot=0),
        lambda: SummonSpec(name="Thing", build=_never_built, max_out=0),
        lambda: SummonSpec(name="Thing", build=_never_built, duration_seconds=0),
        lambda: SummonSpec(
            name="Thing", build=_never_built, lifetime=SummonLifetime.DURATION
        ),
    ],
    ids=["slot level 0", "max_out 0", "no duration", "DURATION without seconds"],
)
def test_impossible_values_are_refused(make):
    with pytest.raises(ValueError):
        make()


def test_a_duration_summon_with_its_seconds_and_no_limit_is_fine():
    spec = SummonSpec(
        name="Thing",
        build=_never_built,
        lifetime=SummonLifetime.DURATION,
        duration_seconds=3600,
        max_out=None,
    )
    assert (spec.duration_seconds, spec.max_out) == (3600, None)


# ---------------------------------------------------------------------------
# The Feature hooks' defaults


def test_a_feature_summons_nothing_and_changes_no_summon_by_default():
    sheet = cached_build(HANNA_BUILD)
    feature = Feature(name="Plain", origin="Test")
    spec = only_spec(sheet, DrakeCompanion)
    stat_block = spec.build(sheet, SummonContext())
    before = repr(stat_block)
    assert feature.summons(sheet) == []
    assert feature.adjust_summon(sheet, spec) is spec
    assert feature.modify_summon(sheet, spec, stat_block, SummonContext()) is None
    assert repr(stat_block) == before


def test_only_the_two_companion_features_summon_in_these_builds():
    for build_name, feature_type in (
        (HANNA_BUILD, DrakeCompanion),
        (DESSIE_BUILD, ReanimatedCompanion),
    ):
        sheet = cached_build(build_name)
        summoners = [f for f in sheet.features if f.summons(sheet)]
        assert [type(f) for f in summoners] == [feature_type]
