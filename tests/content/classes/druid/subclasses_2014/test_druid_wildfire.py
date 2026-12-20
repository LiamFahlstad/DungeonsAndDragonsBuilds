"""Features and level builders of the 2014 subclass in
content/classes/druid/subclasses_2014/druid_wildfire.py.
Like every subclass here, it starts at level 3 (house rule).

Expected values come from its 2014 text (PHB, Xanathar's, Tasha's;
SourceTexts/SubclassTexts2014/), never from the engine's own output."""

from content.classes.druid.subclasses_2014.druid_wildfire import SummonWildfireSpirit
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

WILDFIRE_BUILD = "Y2014DruidWildfireEmberAshgroveCharacterBuilder"

# ---------------------------------------------------------------------------
# Wildfire Spirit


def test_the_wildfire_spirit_spec_follows_its_rules_text():
    sheet = cached_build(WILDFIRE_BUILD)
    spec = only_spec(sheet, SummonWildfireSpirit)
    assert spec.name == "Wildfire Spirit"
    assert spec.choices(sheet) == []
    # "The spirit manifests for 1 hour, until it is reduced to 0 hit points,
    # until you use this feature to summon the spirit again, or until you die."
    assert spec.lifetime is SummonLifetime.DURATION
    assert spec.duration_seconds == 60 * 60
    assert spec.max_out == 1
    assert spec.when_full is WhenFull.REPLACES
    assert spec.on_zero_hp is OnZeroHp.VANISHES
    assert spec.drops_with_owner is True
    # "In combat, the spirit shares your initiative count, but it takes its
    # turn immediately after yours."
    assert spec.turn is SummonTurn.AFTER_OWNER
    # "you can expend one use of your Wild Shape feature to summon your
    # wildfire spirit".
    assert spec.costs == (SummonCost(feature_use="Wild Shape"),)


def test_the_wildfire_spirit_is_paid_with_a_feature_the_druid_has():
    sheet = cached_build(WILDFIRE_BUILD)
    (cost,) = only_spec(sheet, SummonWildfireSpirit).costs
    names = {f.name for f in sheet.iter_features_with_extensions()}
    assert cost.feature_use in names


def test_the_wildfire_spirit_builds_its_stat_block():
    sheet = cached_build(WILDFIRE_BUILD)
    spirit = only_spec(sheet, SummonWildfireSpirit).build(sheet, SummonContext())
    assert spirit.combatant_type == "Wildfire Spirit"
    druid_level = sheet.get_class_level(CharacterClass.DRUID)
    # "Hit Points 5 + five times your druid level", "Armor Class 13".
    assert spirit.hp == 5 + 5 * druid_level
    assert spirit.ac == 13
    assert [a.name for a in spirit.actions or []] == [
        "Flame Seed",
        "Fiery Teleportation",
    ]
