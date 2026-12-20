from character_content.items import (
    armor as armor_types,
    items as item_types,
    weapons as weapon_types,
)
from builds.item_sheet import ItemSheet


def magical_vault_item_sheet() -> ItemSheet:
    """An example item sheet: a collection of magical items."""
    armors = [
        armor_types.PlateArmor(),
        armor_types.ShieldArmor(),
    ]

    weapons = [
        weapon_types.Greatsword(),
        weapon_types.Rapier(),
    ]

    items = [
        (item_types.PotionOfHealing(), 3),
        (item_types.PotionOfInvisibility(), 1),
    ]

    return ItemSheet(
        title="Magical Vault",
        output_path="Output/ItemSheets/MagicalVault.html",
        armors=armors,
        weapons=weapons,
        items=items,
    )
