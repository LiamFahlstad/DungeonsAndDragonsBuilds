"""The monster catalog: every stat block module, tier by tier, and the
classes each one's MONSTERS tuple lists.

A cr_<tier> folder holds the official stat blocks generate_monsters.py writes
(monsters.py) and, in some tiers, hand-written homebrew ones
(monsters_homebrew.py). A new stat block class goes in its module's
MONSTERS; a new module goes in TIERS here. tests/content/monsters/
test_catalog.py checks both. Where a CR is filed is tiers.py's."""

from types import ModuleType

import attr

from content.monsters.cr_0 import monsters as cr_0_monsters
from content.monsters.cr_0 import monsters_homebrew as cr_0_homebrew
from content.monsters.cr_1 import monsters as cr_1_monsters
from content.monsters.cr_1 import monsters_homebrew as cr_1_homebrew
from content.monsters.cr_2 import monsters as cr_2_monsters
from content.monsters.cr_2 import monsters_homebrew as cr_2_homebrew
from content.monsters.cr_3 import monsters as cr_3_monsters
from content.monsters.cr_3 import monsters_homebrew as cr_3_homebrew
from content.monsters.cr_4 import monsters as cr_4_monsters
from content.monsters.cr_4 import monsters_homebrew as cr_4_homebrew
from content.monsters.cr_5 import monsters as cr_5_monsters
from content.monsters.cr_5 import monsters_homebrew as cr_5_homebrew
from content.monsters.cr_6 import monsters as cr_6_monsters
from content.monsters.cr_6 import monsters_homebrew as cr_6_homebrew
from content.monsters.cr_7 import monsters as cr_7_monsters
from content.monsters.cr_7 import monsters_homebrew as cr_7_homebrew
from content.monsters.cr_8 import monsters as cr_8_monsters
from content.monsters.cr_9 import monsters as cr_9_monsters
from content.monsters.cr_9 import monsters_homebrew as cr_9_homebrew
from content.monsters.cr_10 import monsters as cr_10_monsters
from content.monsters.cr_11 import monsters as cr_11_monsters
from content.monsters.cr_12 import monsters as cr_12_monsters
from content.monsters.cr_13 import monsters as cr_13_monsters
from content.monsters.cr_14 import monsters as cr_14_monsters
from content.monsters.cr_15 import monsters as cr_15_monsters
from content.monsters.cr_15 import monsters_homebrew as cr_15_homebrew
from content.monsters.cr_16 import monsters as cr_16_monsters
from content.monsters.cr_17 import monsters as cr_17_monsters
from content.monsters.cr_18 import monsters as cr_18_monsters
from content.monsters.cr_19 import monsters as cr_19_monsters
from content.monsters.cr_20 import monsters as cr_20_monsters
from content.monsters.cr_21 import monsters as cr_21_monsters
from content.monsters.cr_22 import monsters as cr_22_monsters
from content.monsters.cr_23 import monsters as cr_23_monsters
from content.monsters.cr_24 import monsters as cr_24_monsters
from content.monsters.cr_25 import monsters as cr_25_monsters
from content.monsters.cr_30 import monsters as cr_30_monsters
from engine.creatures.combatants import ExtendedCombatantData


@attr.frozen
class CatalogTier:
    """One cr_<tier> folder's stat block modules. `homebrew` is None in a
    tier with no homebrew monsters."""

    official: ModuleType
    homebrew: ModuleType | None = None


# Lowest CR first.
TIERS: tuple[CatalogTier, ...] = (
    CatalogTier(cr_0_monsters, cr_0_homebrew),
    CatalogTier(cr_1_monsters, cr_1_homebrew),
    CatalogTier(cr_2_monsters, cr_2_homebrew),
    CatalogTier(cr_3_monsters, cr_3_homebrew),
    CatalogTier(cr_4_monsters, cr_4_homebrew),
    CatalogTier(cr_5_monsters, cr_5_homebrew),
    CatalogTier(cr_6_monsters, cr_6_homebrew),
    CatalogTier(cr_7_monsters, cr_7_homebrew),
    CatalogTier(cr_8_monsters),
    CatalogTier(cr_9_monsters, cr_9_homebrew),
    CatalogTier(cr_10_monsters),
    CatalogTier(cr_11_monsters),
    CatalogTier(cr_12_monsters),
    CatalogTier(cr_13_monsters),
    CatalogTier(cr_14_monsters),
    CatalogTier(cr_15_monsters, cr_15_homebrew),
    CatalogTier(cr_16_monsters),
    CatalogTier(cr_17_monsters),
    CatalogTier(cr_18_monsters),
    CatalogTier(cr_19_monsters),
    CatalogTier(cr_20_monsters),
    CatalogTier(cr_21_monsters),
    CatalogTier(cr_22_monsters),
    CatalogTier(cr_23_monsters),
    CatalogTier(cr_24_monsters),
    CatalogTier(cr_25_monsters),
    CatalogTier(cr_30_monsters),
)

OFFICIAL_MODULES: tuple[ModuleType, ...] = tuple(tier.official for tier in TIERS)

HOMEBREW_MODULES: tuple[ModuleType, ...] = tuple(
    tier.homebrew for tier in TIERS if tier.homebrew is not None
)


def listed_monsters(module: ModuleType) -> tuple[type[ExtendedCombatantData], ...]:
    """The stat block classes a catalog module lists in its MONSTERS."""
    return module.MONSTERS


def catalog_monster_classes() -> tuple[type[ExtendedCombatantData], ...]:
    """Every stat block class in the catalog: tier by tier, official then
    homebrew within a tier, each module's in its MONSTERS order."""
    classes: list[type[ExtendedCombatantData]] = []
    for tier in TIERS:
        classes.extend(listed_monsters(tier.official))
        if tier.homebrew is not None:
            classes.extend(listed_monsters(tier.homebrew))
    return tuple(classes)


def catalog_monsters() -> list[ExtendedCombatantData]:
    """A stat block of every class in the catalog, in catalog_monster_classes()
    order."""
    monsters = []
    for stat_block in catalog_monster_classes():
        # Catalog monsters take no arguments: each class fills in its own stat block.
        monsters.append(stat_block())  # pyright: ignore[reportCallIssue]
    return monsters
