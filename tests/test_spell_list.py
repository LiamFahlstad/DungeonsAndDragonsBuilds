"""SpellList and the named lists (Model/Content/SpellList.py,
CharacterContent/Spells/Lists.py), step 1 of
Notes/spell-identity-plan.md: the lists stand beside the generated enums of
SpellLists.py, and these tests prove they hold the same spells before any
caller depends on them.
"""

import importlib
import re
import typing
from enum import Enum, EnumType

import pytest

from Core.Definitions import CharacterClass
from CharacterContent.Spells import Lists, SpellLists
from CharacterContent.Spells import SpellClasses as Spells
from CharacterContent.Spells.SpellFactory import ClassSpell
from Model.Content.SpellEnums import School
from Model.Content.SpellList import SpellList

ENUM_NAME = re.compile(r"(?P<group>[A-Z][a-z]+)Level(?P<level>\d)Spells")

# The school enums miss the Dunamancy spells: their school reads
# "Evocation (Dunamancy:Graviturgy)" as text, which SpellGenerator.py files
# under a school it doesn't emit. The lists read rules.school, so they have
# them. Logged in Notes/discovered-issues.md; it goes away with the enums.
ENUMS_MISS = {
    "ConjurationLevel2Spells": {"Wristpocket"},
    "ConjurationLevel8Spells": {"Reality Break"},
    "DivinationLevel1Spells": {"Gift of Alacrity"},
    "DivinationLevel2Spells": {"Fortune's Favor"},
    "EvocationLevel3Spells": {"Pulse Wave"},
    "EvocationLevel4Spells": {"Gravity Sinkhole"},
    "EvocationLevel6Spells": {"Gravity Fissure"},
    "EvocationLevel8Spells": {"Dark Star"},
    "EvocationLevel9Spells": {"Ravenous Void"},
    "NecromancyLevel0Spells": {"Sapping Sting"},
    "NecromancyLevel7Spells": {"Tether Essence"},
    "NecromancyLevel9Spells": {"Time Ravage"},
    "TransmutationLevel1Spells": {"Magnify Gravity"},
    "TransmutationLevel2Spells": {"Immovable Object"},
    "TransmutationLevel5Spells": {"Temporal Shunt"},
}


def _group(name: str) -> SpellList:
    if name == "ArcaneTrickster":  # its aliases are the Wizard's spells
        return Lists.WIZARD
    for character_class, spell_list in Lists.BY_CLASS.items():
        if character_class.value == name:
            return spell_list
    return Lists.BY_SCHOOL[School(name)]


def _names(spells) -> set[str]:
    return {spell.rules.name for spell in spells}


def _enum_names(*enums: type[Enum]) -> set[str]:
    return {member.value for enum in enums for member in enum}


SPELL_ENUMS = [
    (name, obj)
    for name, obj in vars(SpellLists).items()
    if isinstance(obj, EnumType) and ENUM_NAME.fullmatch(name)
]


def test_every_generated_enum_is_compared():
    assert len(SPELL_ENUMS) == 156


@pytest.mark.parametrize("name, enum", SPELL_ENUMS, ids=[n for n, _ in SPELL_ENUMS])
def test_named_list_holds_its_enums_spells(name, enum):
    match = ENUM_NAME.fullmatch(name)
    assert match
    spell_list = _group(match["group"])[int(match["level"])]
    assert _names(spell_list) == _enum_names(enum) | ENUMS_MISS.get(name, set())


def test_known_enum_gaps_are_still_gaps():
    """An entry in ENUMS_MISS that the enum now has is stale: remove it."""
    for name, missing in ENUMS_MISS.items():
        assert not missing & _enum_names(getattr(SpellLists, name)), name


@pytest.mark.parametrize("level", range(10))
def test_any_level_is_the_level_union(level):
    union = getattr(SpellLists, f"Level{level}Spells")
    missed = set().union(
        *(
            spells
            for name, spells in ENUMS_MISS.items()
            if name.endswith(f"Level{level}Spells")
        )
    )
    assert _names(Lists.ANY[level]) == _enum_names(*typing.get_args(union)) | missed


def _up_to_aliases():
    alias = re.compile(r"(?P<group>[A-Za-z]+)SpellsUpTo(?P<level>\d)")
    for module_name in (
        "CharacterContent.Classes.BaseClasses.ArtificerBase",
        "CharacterContent.Classes.BaseClasses.BardBase",
        "CharacterContent.Classes.BaseClasses.ClericBase",
        "CharacterContent.Classes.BaseClasses.DruidBase",
        "CharacterContent.Classes.BaseClasses.SorcererBase",
        "CharacterContent.Classes.BaseClasses.WarlockBase",
        "CharacterContent.Classes.BaseClasses.WizardBase",
        "CharacterContent.Classes.SubClasses2024.RogueArcaneTrickster",
        "CharacterContent.Classes.SubClasses2024.WizardAbjurer",
        "CharacterContent.Classes.SubClasses2024.WizardConjurer",
        "CharacterContent.Classes.SubClasses2024.WizardDiviner",
        "CharacterContent.Classes.SubClasses2024.WizardEnchanter",
        "CharacterContent.Classes.SubClasses2024.WizardEvoker",
        "CharacterContent.Classes.SubClasses2024.WizardIllusionist",
        "CharacterContent.Classes.SubClasses2024.WizardNecromancer",
        "CharacterContent.Classes.SubClasses2024.WizardTransmuter",
    ):
        module = importlib.import_module(module_name)
        for name, value in vars(module).items():
            match = alias.fullmatch(name)
            if match:
                yield name, match["group"], int(match["level"]), value


UP_TO_ALIASES = list(_up_to_aliases())


def test_every_up_to_alias_is_compared():
    assert len(UP_TO_ALIASES) == 120


@pytest.mark.parametrize(
    "name, group, level, alias", UP_TO_ALIASES, ids=[a[0] for a in UP_TO_ALIASES]
)
def test_up_to_matches_its_alias(name, group, level, alias):
    enums = typing.get_args(alias) or (alias,)
    missed = set().union(
        *(spells for enum in enums for spells in [ENUMS_MISS.get(enum.__name__, set())])
    )
    assert _names(_group(group).up_to(level)) == _enum_names(*enums) | missed


# -- Behaviour -------------------------------------------------------------


def test_one_spell_is_one_object_on_every_list():
    """The enums hold Detect Magic as two members; the lists hold its class."""
    assert Spells.DetectMagic in Lists.WIZARD[1]
    assert Spells.DetectMagic in Lists.DIVINATION[1]
    assert Spells.DetectMagic in (Lists.DIVINATION[1] | Lists.ENCHANTMENT[1])
    assert Spells.DetectMagic not in Lists.WIZARD[2]


def test_membership_reads_the_rules_not_the_catalog(monkeypatch):
    def no_catalog():
        raise AssertionError("membership read the catalog")

    monkeypatch.setattr(ClassSpell, "all_classes", staticmethod(no_catalog))
    assert Spells.Bless in Lists.CLERIC[1]
    assert Spells.Fireball not in Lists.CLERIC.up_to(9)
    assert Spells.Fireball in Lists.EVOCATION[3] | Lists.CLERIC[1]


def test_membership_refuses_text_and_enum_members():
    with pytest.raises(TypeError, match="ClassSpell.named"):
        Lists.CLERIC[1].__contains__("Bless")  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        Lists.CLERIC[1].__contains__(SpellLists.ClericLevel1Spells.BLESS)  # type: ignore[arg-type]


def test_narrowing_to_nothing_is_empty_not_everything():
    nothing = Lists.CLERIC[1][2]
    assert list(nothing) == []
    assert Spells.Bless not in nothing
    assert list(Lists.CLERIC.up_to(2)[3]) == []
    assert _names(Lists.CLERIC.up_to(3)[2]) == _names(Lists.CLERIC[2])


def test_iteration_is_by_level_then_name():
    spells = list(Lists.DRUID.up_to(2))
    assert spells == sorted(spells, key=lambda s: (s.rules.level, s.rules.name))
    assert {s.rules.level for s in spells} == {1, 2}


def test_a_union_narrows_each_part():
    fey_touched = Lists.DIVINATION | Lists.ENCHANTMENT
    assert _names(fey_touched[1]) == _names(Lists.DIVINATION[1]) | _names(
        Lists.ENCHANTMENT[1]
    )
    assert (fey_touched[1]).either == (Lists.DIVINATION[1], Lists.ENCHANTMENT[1])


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
    assert Lists.CLERIC[1] == SpellList(classes={CharacterClass.CLERIC}, levels={1})
    assert hash(Lists.CLERIC[1]) == hash(Lists.CLERIC[1])


@pytest.mark.parametrize(
    "spell_list, text",
    [
        (Lists.CLERIC[1], "level 1 Cleric spell"),
        (Lists.WIZARD[0], "Wizard cantrip"),
        (Lists.DRUID.up_to(3), "level 1-3 Druid spell"),
        (Lists.CONJURATION[2], "level 2 Conjuration spell"),
        (Lists.ANY, "spell"),
        (Lists.ANY[3], "level 3 spell"),
        (
            Lists.DIVINATION[1] | Lists.ENCHANTMENT[1],
            "level 1 Divination spell or level 1 Enchantment spell",
        ),
        (SpellList(levels={1, 3, 5}), "level 1, 3 or 5 spell"),
    ],
)
def test_describe(spell_list, text):
    assert spell_list.describe() == text


def test_check_names_the_spell_and_the_list():
    fey_touched = Lists.DIVINATION[1] | Lists.ENCHANTMENT[1]
    fey_touched.check(Spells.DetectMagic, "Fey Touched")
    with pytest.raises(
        ValueError,
        match="^Fey Touched: Wish isn't a level 1 Divination spell or level 1 "
        "Enchantment spell$",
    ):
        fey_touched.check(Spells.Wish, "Fey Touched")
    with pytest.raises(ValueError, match="isn't an Abjuration cantrip$"):
        Lists.ABJURATION[0].check(Spells.Wish, "Test")


@pytest.mark.parametrize("level", [-1, 10])
def test_levels_are_0_to_9(level):
    with pytest.raises(ValueError):
        Lists.CLERIC[level]
    with pytest.raises(ValueError):
        SpellList(levels={level})


def test_up_to_starts_at_level_1():
    with pytest.raises(ValueError):
        Lists.CLERIC.up_to(0)


def test_a_union_sets_nothing_else():
    with pytest.raises(ValueError, match="union"):
        SpellList(levels={1}, either=(Lists.CLERIC,))
