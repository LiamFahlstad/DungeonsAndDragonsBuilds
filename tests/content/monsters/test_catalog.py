"""The monster catalog (content/monsters/catalog.py) lists every stat block:
each cr_<tier> module's MONSTERS names every stat block class the module
defines, and catalog.py's TIERS names every cr_<tier> module once."""

from types import ModuleType

import pytest

from content.monsters.catalog import (
    HOMEBREW_MODULES,
    OFFICIAL_MODULES,
    catalog_monster_classes,
    listed_monsters,
)
from engine.creatures.combatants import ExtendedCombatantData
from tests._source_sweep import classes_defined_in, modules_under

# content.monsters.cr_<tier>.<module>: a module inside a tier folder.
_TIER_MODULE_DEPTH = 4


def _tier_modules() -> tuple[ModuleType, ...]:
    """Every module in a cr_<tier> folder, from the source."""
    tier_modules = []
    for module in modules_under("content.monsters"):
        parts = module.__name__.split(".")
        if len(parts) == _TIER_MODULE_DEPTH and parts[2].startswith("cr_"):
            tier_modules.append(module)
    return tuple(tier_modules)


TIER_MODULES = _tier_modules()


def _ids(module: ModuleType) -> str:
    return module.__name__


def test_the_catalog_lists_the_tier_modules_and_nothing_else():
    listed = {*OFFICIAL_MODULES, *HOMEBREW_MODULES}
    extra = sorted(module.__name__ for module in listed - set(TIER_MODULES))
    assert not extra, f"The catalog lists modules outside the tier folders: {extra}"
    assert TIER_MODULES, "No module found in content/monsters/cr_*/"


@pytest.mark.parametrize("module", TIER_MODULES, ids=_ids)
def test_every_stat_block_class_is_in_its_modules_monsters(module):
    listed = listed_monsters(module)
    missing = [
        cls.__name__
        for cls in classes_defined_in(module, ExtendedCombatantData)
        if cls not in listed
    ]
    assert not missing, f"Add {missing} to {module.__name__}.MONSTERS"


@pytest.mark.parametrize("module", TIER_MODULES, ids=_ids)
def test_monsters_lists_only_the_modules_own_classes_once(module):
    listed = listed_monsters(module)
    defined = classes_defined_in(module, ExtendedCombatantData)
    foreign = [cls.__name__ for cls in listed if cls not in defined]
    assert not foreign, f"{module.__name__}.MONSTERS lists {foreign}, defined elsewhere"
    twice = sorted({cls.__name__ for cls in listed if listed.count(cls) > 1})
    assert not twice, f"{module.__name__}.MONSTERS lists {twice} more than once"


@pytest.mark.parametrize("module", TIER_MODULES, ids=_ids)
def test_every_tier_module_is_in_one_catalog_list(module):
    homebrew = module.__name__.endswith(".monsters_homebrew")
    belongs_in = "HOMEBREW_MODULES" if homebrew else "OFFICIAL_MODULES"
    found = OFFICIAL_MODULES.count(module) + HOMEBREW_MODULES.count(module)
    assert found == 1, (
        f"{module.__name__} is in the catalog's lists {found} times: it belongs"
        f" in {belongs_in} once, through its tier's CatalogTier in"
        " content/monsters/catalog.py's TIERS"
    )
    listed_in = HOMEBREW_MODULES if homebrew else OFFICIAL_MODULES
    assert module in listed_in, f"{module.__name__} belongs in {belongs_in}"


def test_the_catalog_names_each_class_once():
    classes = catalog_monster_classes()
    assert len(set(classes)) == len(classes)
