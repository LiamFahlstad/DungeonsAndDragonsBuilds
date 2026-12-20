"""ItemSheet: a standalone page of gear (a shop's stock, a treasure hoard)
with no character attached. The files in builds/item_sheets/ return these and
run_item_sheets.py writes them."""

from collections.abc import Sequence
from dataclasses import dataclass

from model.content.armor import AbstractArmor
from model.content.item import Item
from model.content.weapon import AbstractWeapon


@dataclass(frozen=True)
class ItemSheet:
    """One item sheet: its title, the file it's written to, and its gear
    (items with how many of each)."""

    title: str
    output_path: str
    armors: Sequence[AbstractArmor] = ()
    weapons: Sequence[AbstractWeapon] = ()
    items: Sequence[tuple[Item, int]] = ()
