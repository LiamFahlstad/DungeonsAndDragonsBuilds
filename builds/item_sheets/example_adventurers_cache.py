from character_content.items import (
    armor as armor_types,
    items as item_types,
    weapons as weapon_types,
)
from presentation.character_sheet_writers import HtmlCharacterSheetWriter


def generate_adventurers_cache_item_sheet():
    """Generate an example item sheet showing a typical adventurer's collection."""
    writer = HtmlCharacterSheetWriter()

    armors = [
        armor_types.LeatherArmor(),
        armor_types.ChainMailArmor(),
    ]

    weapons = [
        weapon_types.Longsword(),
        weapon_types.Longbow(),
        weapon_types.Dagger(),
    ]

    items = [
        (item_types.Bedroll(), 1),
        (item_types.Rope(), 1),
        (item_types.Torch(), 5),
        (item_types.Waterskin(), 2),
        (item_types.Backpack(), 1),
    ]

    writer.write_item_sheet(
        title="Adventurer's Cache",
        output_path="Output/ItemSheets/AdventurersCache.html",
        armors=armors,
        weapons=weapons,
        items=items,
    )
