"""Features and level builders of the 2014 subclass in
content/classes/bard/subclasses_2014/bard_creation.py.
Like every subclass here, it starts at level 3 (house rule).

Expected values come from its 2014 text (PHB, Xanathar's, Tasha's;
SourceTexts/SubclassTexts2014/), never from the engine's own output."""

from content.classes.bard.subclasses_2014.bard_creation import AnimatingPerformance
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

CREATION_BUILD = "Y2014BardCreationPiperWrenhollowCharacterBuilder"

# ---------------------------------------------------------------------------
# Animating Performance


def test_the_dancing_item_spec_follows_its_rules_text():
    sheet = cached_build(CREATION_BUILD)
    spec = only_spec(sheet, AnimatingPerformance)
    assert spec.name == "Dancing Item"
    assert spec.choices(sheet) == []
    # "You can have only one item animated by this feature at a time; if you
    # use this action and already have a dancing item from this feature, the
    # first one immediately becomes inanimate."
    assert spec.max_out == 1
    assert spec.when_full is WhenFull.REPLACES
    # "It lives for 1 hour, until it is reduced to 0 hit points, or until you
    # die."
    assert spec.lifetime is SummonLifetime.DURATION
    assert spec.duration_seconds == 60 * 60
    assert spec.on_zero_hp is OnZeroHp.VANISHES
    assert spec.drops_with_owner is True
    # "In combat, the item shares your initiative count, but it takes its
    # turn immediately after yours."
    assert spec.turn is SummonTurn.AFTER_OWNER
    # "Once you animate an item with this feature, you can't do so again
    # until you finish a long rest, unless you expend a spell slot of 3rd
    # level or higher".
    assert spec.costs == (SummonCost(), SummonCost(spell_slot=3))


def test_the_dancing_item_builds_its_stat_block():
    sheet = cached_build(CREATION_BUILD)
    item = only_spec(sheet, AnimatingPerformance).build(sheet, SummonContext())
    assert item.combatant_type == "Dancing Item"
    bard_level = sheet.get_class_level(CharacterClass.BARD)
    # "Armor Class: 16 (natural armor)", "Hit Points: 10 + 5 times your bard
    # level", "Speed: 30 ft., fly 30 ft. (hover)".
    assert item.ac == 16
    assert item.hp == 10 + 5 * bard_level
    assert (item.speed_ground_ft, item.speed_fly_ft) == (30, 30)
    assert [d.value for e in item.damage_immunities or [] for d in e.damage_types] == [
        "Poison",
        "Psychic",
    ]
    assert [t.name for t in item.traits or []] == [
        "Immutable Form",
        "Irrepressible Dance",
    ]
    (slam,) = item.actions or []
    # "Hit: 1d10 + PB force damage", to hit with your spell attack modifier
    # (a bard's: Proficiency Bonus plus Charisma modifier).
    pb = sheet.get_proficiency_bonus()
    assert f"1d10 + {pb} Force damage" in slam.description
    spell_attack = pb + sheet.get_charisma_modifier()
    assert f"{spell_attack:+} to hit" in slam.description
