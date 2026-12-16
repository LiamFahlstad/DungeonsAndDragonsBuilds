"""The monster catalog as stat blocks: every class in each CR_<tier> folder's
generated monsters.py and hand-written monsters_homebrew.py. Hand-written,
not generated (generate_monsters.py writes only the CR_<tier> folders and
this package's __init__.py)."""

import importlib
import inspect
from pathlib import Path
from types import ModuleType

from Model.Creatures.Combatants import ExtendedCombatantData

MONSTERS_DIR = Path(__file__).resolve().parent

# The modules of a CR_<tier> folder that hold stat blocks, official first.
CATALOG_MODULES = ("monsters", "monsters_homebrew")


def stat_block_classes(module: ModuleType) -> list[type[ExtendedCombatantData]]:
    """The stat block classes a module defines (not the ones it imports), by
    class name."""
    return [
        cls
        for _, cls in inspect.getmembers(module, inspect.isclass)
        if cls.__module__ == module.__name__ and issubclass(cls, ExtendedCombatantData)
    ]


def cr_folders() -> list[Path]:
    """The CR_<tier> folders, lowest CR first."""
    folders = [path for path in MONSTERS_DIR.iterdir() if path.name.startswith("CR_")]
    return sorted(folders, key=lambda path: int(path.name.removeprefix("CR_")))


def catalog_monsters() -> list[ExtendedCombatantData]:
    """Every stat block in the catalog, official then homebrew, CR folder by
    CR folder."""
    monsters = []
    for folder in cr_folders():
        for module_stem in CATALOG_MODULES:
            if not (folder / f"{module_stem}.py").exists():
                continue
            module = importlib.import_module(
                f"Combat.Monsters.{folder.name}.{module_stem}"
            )
            for stat_block in stat_block_classes(module):
                # Catalog monsters take no arguments.
                monsters.append(stat_block())  # pyright: ignore[reportCallIssue]
    return monsters
