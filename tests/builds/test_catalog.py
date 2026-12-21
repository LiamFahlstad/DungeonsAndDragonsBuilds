"""builds/catalog.py lists every build and item sheet: each CharacterBuilder
subclass written under builds/characters/, builds/examples/ and
builds/test_characters/ is in exactly one of CHARACTERS, TEST_CHARACTERS and
EXAMPLES, and each public function under builds/item_sheets/ is in
ITEM_SHEETS. builds/generated/ is the Character Creator's output, which it
loads by path, so it is not listed."""

import pytest

from building.character_builder import CharacterBuilder
from builds import catalog
from builds.characters.y2024_fighter_bard_valor_clover import (
    Y2024FighterBardValorCloverCharacterBuilder,
)
from builds.test_characters.multiclass_test import MulticlassTestCharacterBuilder
from tests._source_sweep import classes_defined_under, functions_defined_under

# Each build folder and the catalog list its classes belong in.
BUILD_FOLDERS = {
    "builds.characters": ("CHARACTERS", catalog.CHARACTERS),
    "builds.test_characters": ("TEST_CHARACTERS", catalog.TEST_CHARACTERS),
    "builds.examples": ("EXAMPLES", catalog.EXAMPLES),
}

# The copy-me template in builds/examples/: its placeholder class is not a
# build to render.
TEMPLATE_MODULE = "builds.examples._template"

# Build classes no list held before the catalog existed, kept out so its 159
# builds and the snapshots stayed the same (DI-175: list them or delete them).
NOT_IN_CATALOG = {
    MulticlassTestCharacterBuilder,
    Y2024FighterBardValorCloverCharacterBuilder,
}

BUILD_LISTS = {name: builds for name, builds in BUILD_FOLDERS.values()}


def _defined_builds(package: str) -> list[type]:
    return [
        cls
        for cls in classes_defined_under(package, CharacterBuilder)
        if cls.__module__ != TEMPLATE_MODULE and cls not in NOT_IN_CATALOG
    ]


@pytest.mark.parametrize("package", list(BUILD_FOLDERS))
def test_every_build_class_is_in_its_list(package: str):
    list_name, listed = BUILD_FOLDERS[package]
    listed_classes = set(listed.values())
    missing = [
        f"{cls.__module__}.{cls.__qualname__}"
        for cls in _defined_builds(package)
        if cls not in listed_classes
    ]
    assert not missing, f"Add to builds/catalog.py {list_name}: {missing}"


def test_every_build_is_in_exactly_one_list():
    lists_of: dict[object, list[str]] = {}
    for list_name, builds in BUILD_LISTS.items():
        for build_class in builds.values():
            lists_of.setdefault(build_class, []).append(list_name)
    twice = {
        f"{cls.__module__}.{cls.__qualname__}": names
        for cls, names in lists_of.items()
        if len(names) > 1
    }
    assert not twice, f"In more than one list of builds/catalog.py: {twice}"


def test_not_in_catalog_is_still_unlisted():
    listed = set(catalog.ALL_BUILDS.values())
    now_listed = [cls.__name__ for cls in NOT_IN_CATALOG if cls in listed]
    assert not now_listed, f"Listed now; remove from NOT_IN_CATALOG: {now_listed}"


def test_all_builds_is_the_three_lists():
    assert catalog.ALL_BUILDS == (
        catalog.CHARACTERS | catalog.TEST_CHARACTERS | catalog.EXAMPLES
    )
    assert len(catalog.ALL_BUILDS) == sum(len(b) for b in BUILD_LISTS.values())


def test_every_item_sheet_is_listed():
    listed = set(catalog.ITEM_SHEETS)
    missing = [
        f"{function.__module__}.{function.__name__}"
        for function in functions_defined_under("builds.item_sheets")
        if function not in listed
    ]
    assert not missing, f"Add to builds/catalog.py ITEM_SHEETS: {missing}"
