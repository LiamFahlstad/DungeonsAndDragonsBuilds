from character_content.items import (
    armor as armor_types,
    items as item_types,
    weapons as weapon_types,
)
from presentation.character_sheet_writers import HtmlCharacterSheetWriter


def generate_magical_vault_item_sheet():
    """Generate an example item sheet showing a collection of magical items."""
    writer = HtmlCharacterSheetWriter()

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

    writer.write_item_sheet(
        title="Magical Vault",
        output_path="Output/ItemSheets/MagicalVault.html",
        armors=armors,
        weapons=weapons,
        items=items,
    )
