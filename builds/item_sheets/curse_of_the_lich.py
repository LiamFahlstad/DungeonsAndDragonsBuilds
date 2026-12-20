from character_content.items import (
    armor as armor_types,
    items as item_types,
    weapons as weapon_types,
)
from character_content.items.weapons.martial_melee import Scimitar
from character_content.items.weapons.ranged import HandCrossbow
from presentation.character_sheet_writers import HtmlCharacterSheetWriter
from character_content.spells import spell_classes as Spells


def generate_stonehill_armory_upgrade_item_sheet():
    """Generate item sheet for the party's Stonehill Armory Upgrade gear."""
    writer = HtmlCharacterSheetWriter()

    armors = [
        armor_types.BreastplateArmor(),  # Obmar
        armor_types.BreastplateArmor(),  # Clover
        armor_types.BreastplateArmor(),  # Gabriel
        armor_types.SplintArmor(),  # Edmund
        armor_types.StuddedLeatherArmor(),  # Thum
    ]

    weapons = [
        weapon_types.LightHammer(),  # Obmar
        weapon_types.Scimitar(),  # Clover
        weapon_types.Longbow(),  # Clover
        weapon_types.Quarterstaff(),  # Gabriel
        weapon_types.LightCrossbow(),  # Gabriel
        weapon_types.Handaxe(),  # Edmund
        weapon_types.Greatsword(),  # Edmund
        weapon_types.Longbow(),  # Edmund
        Scimitar(),  # Thum
        HandCrossbow(),  # Thum
        HandCrossbow(),  # Thum
    ]

    items = [
        (item_types.PotionOfHealing(), 2),  # Kivi
        (item_types.PotionOfInvisibility(), 1),  # Kivi
        (item_types.PotionOfSpeed(), 1),  # Kivi
        (item_types.PotionOfResistance(), 1),  # Kivi
        (item_types.Scroll(Spells.HealingWord), 1),  # Kivi
        (item_types.Scroll(Spells.MistyStep), 1),  # Kivi
    ]

    writer.write_item_sheet(
        title="Stonehill Armory Upgrade",
        output_path="Output/ItemSheets/CurseOfTheLich/StonehillArmoryUpgrade.html",
        armors=armors,
        weapons=weapons,
        items=items,
    )


def generate_adventure_to_ashelm_item_sheet():
    """Generate item sheet for the party's Adventure to Ashelm gear."""
    writer = HtmlCharacterSheetWriter()

    weapons = [
        weapon_types.SulvesburgsFolly(),  # Obmar
        weapon_types.ModarinsWrath(),  # Gabriel
        weapon_types.AHushedBell(),  # Edmund
        weapon_types.HalflingssTrick(),  # Thum
    ]

    items = [
        (item_types.MirinelsBootsOfElvenSpeed(), 1),  # Clover
        (item_types.CurseEnergyBandage(), 1),  # Kivi
    ]

    writer.write_item_sheet(
        title="Adventure to Ashelm",
        output_path="Output/ItemSheets/CurseOfTheLich/AdventureToAshelm.html",
        weapons=weapons,
        items=items,
    )


def generate_wrath_of_durmor_item_sheet():
    """Generate item sheet for the party's Wrath of Durmor loot."""
    writer = HtmlCharacterSheetWriter()

    weapons = [
        weapon_types.ObsidianEmberblade(),  # Clover
    ]

    items = [
        (item_types.DurmorsBrokenHeart(), 1),  # Kivi
        (item_types.TheBurningCape(), 1),  # Obmar
    ]

    writer.write_item_sheet(
        title="Wrath of Durmor",
        output_path="Output/ItemSheets/CurseOfTheLich/WrathOfDurmor.html",
        weapons=weapons,
        items=items,
    )


def generate_starting_equipment_item_sheet():
    """Generate item sheet for the party's starting equipment."""
    writer = HtmlCharacterSheetWriter()

    armors = [
        armor_types.StuddedLeatherArmor(),  # Obmar
        armor_types.ShieldArmor(),  # Obmar
        armor_types.LeatherArmor(),  # Clover
        armor_types.ShieldArmor(),  # Clover
        armor_types.ChainShirtArmor(),  # Gabriel
        armor_types.ShieldArmor(),  # Gabriel
        armor_types.ChainMailArmor(),  # Edmund
        armor_types.ShieldArmor(),  # Edmund
        armor_types.LeatherArmor(),  # Thum
    ]

    weapons = [
        weapon_types.Dagger(),  # Obmar
        weapon_types.Spear(),  # Obmar
        weapon_types.Shortsword(),  # Clover
        weapon_types.Mace(),  # Gabriel
        weapon_types.Dagger(),  # Kivi
        weapon_types.Longsword(),  # Edmund
        weapon_types.Dagger(),  # Edmund
        weapon_types.Dagger(),  # Thum
        weapon_types.Shortsword(),  # Thum
    ]

    items = [
        (item_types.Backpack(), 1),  # Clover
        (item_types.Bell(), 1),  # Clover
        (item_types.Costume(), 1),  # Clover
        (item_types.Mirror(), 1),  # Clover
        (item_types.FlasksOfOil(), 1),  # Clover
        (item_types.Rations(), 3),  # Clover
        (item_types.Tinderbox(), 1),  # Clover
        (item_types.Waterskin(), 1),  # Clover
        (item_types.Backpack(), 1),  # Kivi
        (item_types.Bedroll(), 1),  # Kivi
        (item_types.FlasksOfOil(), 2),  # Kivi
        (item_types.Rations(), 10),  # Kivi
        (item_types.Rope(), 1),  # Kivi
        (item_types.Tinderbox(), 1),  # Kivi
        (item_types.Torch(), 10),  # Kivi
        (item_types.Waterskin(), 1),  # Kivi
        (item_types.Drum(), 1),  # Kivi
        (item_types.HolySymbol(), 1),  # Edmund
        (item_types.Bedroll(), 1),  # Edmund
        (item_types.Tinderbox(), 1),  # Edmund
        (item_types.NavigatorsTools(), 1),  # Edmund
        (item_types.InkPen(), 1),  # Edmund
        (item_types.Paper(), 1),  # Edmund
        (item_types.Map(), 1),  # Edmund
        (item_types.Rations(), 3),  # Edmund
        (item_types.Backpack(), 1),  # Thum
        (item_types.Map(), 1),  # Thum
        (item_types.Rations(), 1),  # Thum
        (item_types.Gold(), 38),  # Thum
        (item_types.Silver(), 5),  # Thum
    ]

    writer.write_item_sheet(
        title="Starting Equipment",
        output_path="Output/ItemSheets/CurseOfTheLich/StartingEquipment.html",
        armors=armors,
        weapons=weapons,
        items=items,
    )
