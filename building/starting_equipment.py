"""A character's Starting Equipment (and the gold left over after buying it),
worked out from the starting class's default gear and the build's choices.
Lives in the builder layer, not in engine/character/inventory.py, because it has to
tell weapons from armor and make an Unarmed Strike - the model package never
imports content at runtime."""

from typing import Optional, Sequence

from content.items import (
    armor as armor_types,
    gear as item_types,
    packs,
    weapons as weapon_types,
)
from rules.classes import CharacterClass
from engine.character.inventory import EquipmentEntry, Inventory
from engine.items.weapon import AbstractWeapon
from engine.items.armor import AbstractArmor
from engine.items.item import Item


def _entry_value(entry: EquipmentEntry) -> float:
    """Total GP value of everything in an entry."""
    total = sum(armor.value or 0 for armor in entry.armors)
    total += sum(weapon.value or 0 for weapon in entry.weapons)
    total += sum((item.value or 0) * quantity for item, quantity in entry.items)
    return total


def set_starting_equipment(
    inventory: Inventory,
    base_class: CharacterClass,
    default_equipment: Sequence[
        weapon_types.AbstractWeapon | armor_types.AbstractArmor
    ],
    add_default_equipment: bool,
    default_pack: Optional[packs.Pack] = None,
    armor: Optional[Sequence[armor_types.AbstractArmor]] = None,
    weapons: Optional[Sequence[weapon_types.AbstractWeapon]] = None,
    items: Optional[Sequence[tuple[item_types.Item, int]]] = None,
) -> EquipmentEntry:
    """Give `inventory` its Starting Equipment and starting gold. Call once
    per inventory - a second call raises."""
    unarmed_strike = None
    if not any(isinstance(w, weapon_types.UnarmedStrike) for w in default_equipment):
        unarmed_strike = weapon_types.UnarmedStrike(player_is_proficient=True)

    starting_armor: list[AbstractArmor] = []
    starting_weapons: list[AbstractWeapon] = []
    starting_items: list[tuple[Item, int]] = []

    # Explicit body armor replaces the default one (a character can only
    # wear one armor at a time); default shields still apply.
    has_explicit_body_armor = any(not a.is_shield for a in (armor or []))
    # Every creature can make an Unarmed Strike, so the class's own one (a
    # Monk's carries its Martial Arts die) is kept without the rest too.
    if not add_default_equipment and not any(
        isinstance(w, weapon_types.UnarmedStrike) for w in weapons or []
    ):
        starting_weapons.extend(
            w for w in default_equipment if isinstance(w, weapon_types.UnarmedStrike)
        )
    if add_default_equipment:
        for equipment_item in default_equipment:
            if isinstance(equipment_item, weapon_types.AbstractWeapon):
                starting_weapons.append(equipment_item)
            elif isinstance(equipment_item, armor_types.AbstractArmor):
                if equipment_item.is_shield or not has_explicit_body_armor:
                    starting_armor.append(equipment_item)

    # The starting pack (Dungeoneer's, Explorer's, ...) is part of default
    # equipment and is only granted when add_default_equipment is True.
    if add_default_equipment and default_pack is not None:
        starting_items.extend(default_pack.get_items())

    starting_armor.extend(armor or [])
    starting_weapons.extend(weapons or [])
    starting_items.extend(items or [])

    entry = EquipmentEntry(
        label="Starting Equipment",
        armors=starting_armor,
        weapons=starting_weapons,
        items=starting_items,
    )
    inventory.set_starting_equipment(
        entry,
        starting_gold=base_class.starting_gold - _entry_value(entry),
        unarmed_strike=unarmed_strike,
    )
    return entry
