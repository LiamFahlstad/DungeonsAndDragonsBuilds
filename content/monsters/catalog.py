"""The monster catalog as stat blocks: every class in each cr_<tier> folder's
generated monsters.py and hand-written monsters_homebrew.py. Hand-written,
not generated (generate_monsters.py writes only the cr_<tier> folders and
this package's __init__.py)."""

import importlib
import inspect
from pathlib import Path
from types import ModuleType

from rules.numbers import CR_TO_XP
from engine.creatures.combatants import ExtendedCombatantData

MONSTERS_DIR = Path(__file__).resolve().parent

# The package the cr_<tier> folders are in, as imports name it.
PACKAGE = __name__.rpartition(".")[0]

# The modules of a cr_<tier> folder that hold stat blocks, official first.
CATALOG_MODULES = ("monsters", "monsters_homebrew")


def stat_block_classes(module: ModuleType) -> list[type[ExtendedCombatantData]]:
    """The stat block classes a module defines (not the ones it imports), by
    class name."""
    return [
        cls
        for _, cls in inspect.getmembers(module, inspect.isclass)
        if cls.__module__ == module.__name__ and issubclass(cls, ExtendedCombatantData)
    ]


def cr_to_tier(cr: str) -> int:
    """The tier a CR's monsters are filed under: a fraction (1/8, 1/4, 1/2)
    is 0, an integer is itself. Raises ValueError for a CR not in CR_TO_XP."""
    cr = cr.strip()
    if cr not in CR_TO_XP:
        raise ValueError(f"Unrecognized challenge rating: {cr!r}")
    return 0 if "/" in cr else int(cr)


def tier_folder_name(tier: int) -> str:
    """The folder a tier's monsters are in: tier 5 is cr_5."""
    return f"cr_{tier}"


def tier_module_name(folder: Path, module_stem: str) -> str:
    """The import name of `module_stem` in the tier folder `folder`."""
    return f"{PACKAGE}.{folder.name}.{module_stem}"


def cr_folders() -> list[Path]:
    """The tier folders that exist, lowest CR first."""
    tiers = sorted({cr_to_tier(cr) for cr in CR_TO_XP})
    folders = [MONSTERS_DIR / tier_folder_name(tier) for tier in tiers]
    return [folder for folder in folders if folder.is_dir()]


def catalog_monsters() -> list[ExtendedCombatantData]:
    """Every stat block in the catalog, official then homebrew, CR folder by
    CR folder."""
    monsters = []
    for folder in cr_folders():
        for module_stem in CATALOG_MODULES:
            if not (folder / f"{module_stem}.py").exists():
                continue
            module = importlib.import_module(tier_module_name(folder, module_stem))
            for stat_block in stat_block_classes(module):
                # Catalog monsters take no arguments.
                monsters.append(stat_block())  # pyright: ignore[reportCallIssue]
    return monsters
