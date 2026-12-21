"""content/classes/catalog.py lists every class and subclass: each class
module's CLASS is in CLASSES, each module under content/classes/*/subclasses*/
declares a SUBCLASS that is in SUBCLASSES, every Subclass enum member has
exactly one entry, and each entry's args class and levels match what its
module defines."""

from collections.abc import Mapping
from types import ModuleType

import pytest

from content.classes import catalog
from content.classes import class_builder
from content.classes.class_builder import (
    ClassEntry,
    CustomStarterClassArgs,
    LevelFeatures,
    SubclassEntry,
)
from rules import classes as rules_classes
from rules.classes import CharacterClass, SorcererSubclass2014, Subclass
from tests._source_sweep import classes_defined_in, modules_under

# Subclass modules with no SUBCLASS yet, until the Psion class exists: Psion
# has no class module and no CharacterClass member, so these can't name one.
KNOWN_MISSING_MODULES = (
    "content.classes.psion.subclasses.psion_metamorph",
    "content.classes.psion.subclasses.psion_psykinetic",
    "content.classes.psion.subclasses.psion_telepath",
)

# Subclass enum members with no module. The 2024 Draconic Sorcery
# (SorcererSubclass.DRACONIC) reprints the 2014 Draconic, so the 2014 version
# is not added (CLAUDE.md, "2024 engine, 2014 content on top").
KNOWN_MISSING_MEMBERS: tuple[Subclass, ...] = (SorcererSubclass2014.DRACONIC,)

SUBCLASS_LEVEL_BASES: dict[int, type[LevelFeatures]] = {
    3: class_builder.SubclassLevel3,
    4: class_builder.SubclassLevel4,
    5: class_builder.SubclassLevel5,
    6: class_builder.SubclassLevel6,
    7: class_builder.SubclassLevel7,
    8: class_builder.SubclassLevel8,
    9: class_builder.SubclassLevel9,
    10: class_builder.SubclassLevel10,
    11: class_builder.SubclassLevel11,
    12: class_builder.SubclassLevel12,
    13: class_builder.SubclassLevel13,
    14: class_builder.SubclassLevel14,
    15: class_builder.SubclassLevel15,
    16: class_builder.SubclassLevel16,
    17: class_builder.SubclassLevel17,
    18: class_builder.SubclassLevel18,
    19: class_builder.SubclassLevel19,
    20: class_builder.SubclassLevel20,
}

BASE_CLASS_LEVEL_BASES: dict[int, type[LevelFeatures]] = {
    1: class_builder.BaseClassLevel1,
    2: class_builder.BaseClassLevel2,
    3: class_builder.BaseClassLevel3,
    4: class_builder.BaseClassLevel4,
    5: class_builder.BaseClassLevel5,
    6: class_builder.BaseClassLevel6,
    7: class_builder.BaseClassLevel7,
    8: class_builder.BaseClassLevel8,
    9: class_builder.BaseClassLevel9,
    10: class_builder.BaseClassLevel10,
    11: class_builder.BaseClassLevel11,
    12: class_builder.BaseClassLevel12,
    13: class_builder.BaseClassLevel13,
    14: class_builder.BaseClassLevel14,
    15: class_builder.BaseClassLevel15,
    16: class_builder.BaseClassLevel16,
    17: class_builder.BaseClassLevel17,
    18: class_builder.BaseClassLevel18,
    19: class_builder.BaseClassLevel19,
    20: class_builder.BaseClassLevel20,
}


def _subclass_modules() -> tuple[ModuleType, ...]:
    """Every module in a content/classes/<class>/subclasses*/ folder."""
    return tuple(
        module
        for module in modules_under("content.classes")
        if module.__name__.split(".")[-2].startswith("subclasses")
    )


def _class_modules() -> tuple[ModuleType, ...]:
    """Every module outside the subclass folders that defines a class level."""
    return tuple(
        module
        for module in modules_under("content.classes")
        if module not in SUBCLASS_MODULES
        and module is not class_builder
        and classes_defined_in(module, LevelFeatures)
    )


SUBCLASS_MODULES = _subclass_modules()
CLASS_MODULES = _class_modules()
LISTED_SUBCLASS_MODULES = tuple(
    module
    for module in SUBCLASS_MODULES
    if module.__name__ not in KNOWN_MISSING_MODULES
)


def _declared(module: ModuleType, name: str) -> object:
    """The module's own CLASS or SUBCLASS, or None (this test's one read of
    a declaration by name)."""
    return vars(module).get(name)


def _subclass_entry(module: ModuleType) -> SubclassEntry:
    entry = _declared(module, "SUBCLASS")
    assert isinstance(entry, SubclassEntry), (
        f"{module.__name__} must end with SUBCLASS = class_builder.SubclassEntry(...)"
        " and be listed in content/classes/catalog.py's SUBCLASSES"
    )
    return entry


def _class_entry(module: ModuleType) -> ClassEntry:
    entry = _declared(module, "CLASS")
    assert isinstance(entry, ClassEntry), (
        f"{module.__name__} must end with CLASS = class_builder.ClassEntry(...)"
        " and be listed in content/classes/catalog.py's CLASSES"
    )
    return entry


def _member_id(member: Subclass) -> str:
    # Subclass enums are str enums: ClericSubclass.SHADOW == MonkSubclass.SHADOW,
    # so members are told apart by enum and name, never by value.
    return f"{type(member).__name__}.{member.name}"


def _ids(module: ModuleType) -> str:
    return module.__name__


def test_the_sweep_finds_the_modules():
    assert len(CLASS_MODULES) == len(CharacterClass), [
        m.__name__ for m in CLASS_MODULES
    ]
    assert SUBCLASS_MODULES, "No module found in content/classes/*/subclasses*/"


@pytest.mark.parametrize("module", CLASS_MODULES, ids=_ids)
def test_every_class_module_is_in_classes(module):
    entry = _class_entry(module)
    found = sum(listed is entry for listed in catalog.CLASSES)
    assert found == 1, (
        f"{module.__name__}.CLASS is in content/classes/catalog.py's CLASSES"
        f" {found} times: list it once"
    )


@pytest.mark.parametrize("module", LISTED_SUBCLASS_MODULES, ids=_ids)
def test_every_subclass_module_is_in_subclasses(module):
    entry = _subclass_entry(module)
    found = sum(listed is entry for listed in catalog.SUBCLASSES)
    assert found == 1, (
        f"{module.__name__}.SUBCLASS is in content/classes/catalog.py's SUBCLASSES"
        f" {found} times: list it once"
    )


@pytest.mark.parametrize("name", KNOWN_MISSING_MODULES)
def test_known_missing_modules_still_have_no_entry(name):
    (module,) = [m for m in SUBCLASS_MODULES if m.__name__ == name]
    assert (
        _declared(module, "SUBCLASS") is None
    ), f"{name} declares SUBCLASS now: remove it from KNOWN_MISSING_MODULES"


def test_every_character_class_has_one_entry():
    for character_class in CharacterClass:
        found = [e for e in catalog.CLASSES if e.character_class is character_class]
        assert len(found) == 1, (
            f"{character_class} has {len(found)} entries in CLASSES: its class"
            " module's CLASS belongs there once"
        )


def test_every_subclass_member_has_one_entry():
    known_missing = {_member_id(member) for member in KNOWN_MISSING_MEMBERS}
    problems = []
    for enum in classes_defined_in(rules_classes, Subclass):
        assert issubclass(enum, Subclass)  # narrows the swept type for iteration
        for member in enum:
            found = sum(entry.subclass is member for entry in catalog.SUBCLASSES)
            if _member_id(member) in known_missing:
                if found:
                    problems.append(
                        f"{_member_id(member)} has an entry now: remove it from"
                        " KNOWN_MISSING_MEMBERS"
                    )
            elif found != 1:
                problems.append(
                    f"{_member_id(member)} has {found} entries in SUBCLASSES:"
                    " its subclass module's SUBCLASS belongs there once"
                )
    assert not problems, "\n".join(problems)


@pytest.mark.parametrize("module", CLASS_MODULES, ids=_ids)
def test_class_entry_matches_its_module(module):
    entry = _class_entry(module)
    assert entry.args_class in classes_defined_in(module, CustomStarterClassArgs), (
        f"{module.__name__}.CLASS names {entry.args_class.__name__}, which"
        " the module doesn't define"
    )
    _check_levels(module, entry.levels, BASE_CLASS_LEVEL_BASES, "CLASS")


@pytest.mark.parametrize("module", LISTED_SUBCLASS_MODULES, ids=_ids)
def test_subclass_entry_matches_its_module(module):
    entry = _subclass_entry(module)
    assert entry.args_class in classes_defined_in(module, CustomStarterClassArgs), (
        f"{module.__name__}.SUBCLASS names {entry.args_class.__name__}, which"
        " the module doesn't define"
    )
    class_args = catalog.class_entry(entry.character_class).args_class
    assert issubclass(entry.args_class, class_args), (
        f"{module.__name__}: {entry.args_class.__name__} must extend"
        f" {class_args.__name__}, its class's args class"
    )
    _check_levels(module, entry.levels, SUBCLASS_LEVEL_BASES, "SUBCLASS")


def _check_levels(
    module: ModuleType,
    levels: Mapping[int, type[LevelFeatures]],
    bases: dict[int, type[LevelFeatures]],
    declaration: str,
) -> None:
    for level, cls in levels.items():
        assert level in bases, f"{module.__name__}.{declaration}: no level {level}"
        assert issubclass(cls, bases[level]), (
            f"{module.__name__}.{declaration}: levels[{level}] is {cls.__name__},"
            f" which doesn't extend {bases[level].__name__}"
        )
    missing = [
        cls.__name__
        for cls in classes_defined_in(module, LevelFeatures)
        if cls not in levels.values()
    ]
    assert not missing, f"Add {missing} to {module.__name__}.{declaration}'s levels"


def test_no_two_subclasses_of_one_class_have_equal_members():
    """The Creator keys a class's subclasses by their Subclass member. The
    members are str enums (ClericSubclass.SHADOW == MonkSubclass.SHADOW), so
    two equal members of one class would merge into one key."""
    for character_class in CharacterClass:
        members = [
            entry.subclass
            for entry in catalog.SUBCLASSES
            if entry.character_class is character_class
        ]
        merged = [m for i, m in enumerate(members) if m in members[:i]]
        assert not merged, f"{character_class.value}: equal subclass members {merged}"


def test_args_class_names_are_unique():
    """The Creator's loader finds a build file's entry by the name of its
    args class, so no two entries' args classes may share a name."""
    names = [entry.args_class.__name__ for entry in catalog.CLASSES]
    names += [entry.args_class.__name__ for entry in catalog.SUBCLASSES]
    repeated = sorted({name for name in names if names.count(name) > 1})
    assert not repeated, f"Args class names used by two entries: {repeated}"
