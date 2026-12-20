"""SpellList and the named lists (model/content/spell_list.py,
character_content/spells/lists.py), from Notes/spell-identity-plan.md. Until
its step 6 these tests also compared every list with the generated enum of
SpellLists.py that it replaced.
"""

import pytest

from core.definitions import CharacterClass
from character_content.spells import lists
from character_content.spells import spell_classes as Spells
from character_content.spells.spell_factory import ClassSpell
from model.content.spell_enums import School
from model.content.spell_list import SpellList


def _names(spells) -> set[str]:
    return {spell.rules.name for spell in spells}


# A Dunamancy spell's school reads "Evocation (Dunamancy:Graviturgy)" as text,
# which the deleted enums filed under no school (DI-136). The lists read
# rules.school, so each is on its school's list.
DUNAMANCY = [
    (Spells.Wristpocket, lists.CONJURATION[2]),
    (Spells.RealityBreak, lists.CONJURATION[8]),
    (Spells.GiftOfAlacrity, lists.DIVINATION[1]),
    (Spells.FortunesFavor, lists.DIVINATION[2]),
    (Spells.PulseWave, lists.EVOCATION[3]),
    (Spells.GravitySinkhole, lists.EVOCATION[4]),
    (Spells.GravityFissure, lists.EVOCATION[6]),
    (Spells.DarkStar, lists.EVOCATION[8]),
    (Spells.RavenousVoid, lists.EVOCATION[9]),
    (Spells.SappingSting, lists.NECROMANCY[0]),
    (Spells.TetherEssence, lists.NECROMANCY[7]),
    (Spells.TimeRavage, lists.NECROMANCY[9]),
    (Spells.MagnifyGravity, lists.TRANSMUTATION[1]),
    (Spells.ImmovableObject, lists.TRANSMUTATION[2]),
    (Spells.TemporalShunt, lists.TRANSMUTATION[5]),
]


@pytest.mark.parametrize(
    "spell, school_list", DUNAMANCY, ids=[s.__name__ for s, _ in DUNAMANCY]
)
def test_dunamancy_spells_are_on_their_school_list(spell, school_list):
    assert spell in school_list
    assert spell in set(school_list)


# -- Behaviour -------------------------------------------------------------


def test_one_spell_is_one_object_on_every_list():
    """The old enums held Detect Magic as two members; the lists hold its class."""
    assert Spells.DetectMagic in lists.WIZARD[1]
    assert Spells.DetectMagic in lists.DIVINATION[1]
    assert Spells.DetectMagic in (lists.DIVINATION[1] | lists.ENCHANTMENT[1])
    assert Spells.DetectMagic not in lists.WIZARD[2]


def test_membership_reads_the_rules_not_the_catalog(monkeypatch):
    def no_catalog():
        raise AssertionError("membership read the catalog")

    monkeypatch.setattr(ClassSpell, "all_classes", staticmethod(no_catalog))
    assert Spells.Bless in lists.CLERIC[1]
    assert Spells.Fireball not in lists.CLERIC.up_to(9)
    assert Spells.Fireball in lists.EVOCATION[3] | lists.CLERIC[1]


def test_membership_refuses_text():
    with pytest.raises(TypeError, match="ClassSpell.named"):
        lists.CLERIC[1].__contains__("Bless")  # type: ignore[arg-type]


def test_narrowing_to_nothing_is_empty_not_everything():
    nothing = lists.CLERIC[1][2]
    assert list(nothing) == []
    assert Spells.Bless not in nothing
    assert list(lists.CLERIC.up_to(2)[3]) == []
    assert _names(lists.CLERIC.up_to(3)[2]) == _names(lists.CLERIC[2])


def test_iteration_is_by_level_then_name():
    spells = list(lists.DRUID.up_to(2))
    assert spells == sorted(spells, key=lambda s: (s.rules.level, s.rules.name))
    assert {s.rules.level for s in spells} == {1, 2}


def test_a_union_narrows_each_part():
    fey_touched = lists.DIVINATION | lists.ENCHANTMENT
    assert _names(fey_touched[1]) == _names(lists.DIVINATION[1]) | _names(
        lists.ENCHANTMENT[1]
    )
    assert (fey_touched[1]).either == (lists.DIVINATION[1], lists.ENCHANTMENT[1])


def test_picks():
    arid = SpellList.of_picks(
        Spells.FireBolt, Spells.BurningHands, Spells.Blur, label="arid Circle spell"
    )
    assert list(arid) == [Spells.FireBolt, Spells.BurningHands, Spells.Blur]
    assert Spells.MistyStep not in arid
    assert list(arid[1]) == [Spells.BurningHands]
    assert arid[1].describe() == "one of: Burning Hands"
    with pytest.raises(TypeError, match="spell class"):
        SpellList.of_picks("Fire Bolt")  # type: ignore[arg-type]


def test_lists_are_values():
    """Equal lists compare and hash equal, so they can be Annotated metadata."""
    assert lists.CLERIC[1] == SpellList(classes={CharacterClass.CLERIC}, levels={1})
    assert hash(lists.CLERIC[1]) == hash(lists.CLERIC[1])


@pytest.mark.parametrize(
    "spell_list, text",
    [
        (lists.CLERIC[1], "level 1 Cleric spell"),
        (lists.WIZARD[0], "Wizard cantrip"),
        (lists.DRUID.up_to(3), "level 1-3 Druid spell"),
        (lists.CONJURATION[2], "level 2 Conjuration spell"),
        (lists.ANY, "spell"),
        (lists.ANY[3], "level 3 spell"),
        (
            lists.DIVINATION[1] | lists.ENCHANTMENT[1],
            "level 1 Divination spell or level 1 Enchantment spell",
        ),
        (SpellList(levels={1, 3, 5}), "level 1, 3 or 5 spell"),
        (lists.RITUALS[1], "level 1 ritual spell"),
    ],
)
def test_describe(spell_list, text):
    assert spell_list.describe() == text


def test_check_names_the_spell_and_the_list():
    fey_touched = lists.DIVINATION[1] | lists.ENCHANTMENT[1]
    fey_touched.check(Spells.DetectMagic, "Fey Touched")
    with pytest.raises(
        ValueError,
        match="^Fey Touched: Wish isn't a level 1 Divination spell or level 1 "
        "Enchantment spell$",
    ):
        fey_touched.check(Spells.Wish, "Fey Touched")
    with pytest.raises(ValueError, match="isn't an Abjuration cantrip$"):
        lists.ABJURATION[0].check(Spells.Wish, "Test")


def test_rituals_reads_the_ritual_tag():
    """Ritual Caster's choice: level 1 spells with the Ritual tag."""
    assert Spells.DetectMagic in lists.RITUALS[1]
    assert Spells.MagicMissile not in lists.RITUALS[1]
    assert Spells.MagicMissile in SpellList(levels={1}, rituals=False)
    assert all(spell.rules.casting_time.ritual for spell in lists.RITUALS)
    # Narrowing keeps it; a union carries it in each part.
    assert Spells.Alarm in (lists.RITUALS[1] | lists.CLERIC[2])
    assert Spells.Augury not in lists.RITUALS[1]


@pytest.mark.parametrize("level", [-1, 10])
def test_levels_are_0_to_9(level):
    with pytest.raises(ValueError):
        lists.CLERIC[level]
    with pytest.raises(ValueError):
        SpellList(levels={level})


def test_up_to_starts_at_level_1():
    with pytest.raises(ValueError):
        lists.CLERIC.up_to(0)


def test_a_union_sets_nothing_else():
    with pytest.raises(ValueError, match="union"):
        SpellList(levels={1}, either=(lists.CLERIC,))
