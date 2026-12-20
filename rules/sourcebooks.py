from enum import Enum


class Sourcebook(str, Enum):
    """The published book a piece of content comes from, written as the
    wiki's "Source:" line gives it (character_content/species/species.txt,
    SourceTexts/SubclassTexts*/). The 2014 Player's Handbook and Dungeon
    Master's Guide, which the 2014 wiki also calls plain "Player's Handbook"
    and "Dungeon Master's Guide", say "(2014)"."""

    PLAYERS_HANDBOOK = "Player's Handbook"
    PLAYERS_HANDBOOK_2014 = "Player's Handbook (2014)"
    DUNGEON_MASTERS_GUIDE_2014 = "Dungeon Master's Guide (2014)"
    ARCANA_UNLEASHED = "Arcana Unleashed"
    DDB_DROPS_OCTOBER_2026 = "D&D Beyond Drops - October 2026"
    DDB_DROPS_DECEMBER_2026 = "D&D Beyond Drops - December 2026"
    DRAGONLANCE_SHADOW_OF_THE_DRAGON_QUEEN = "Dragonlance: Shadow of the Dragon Queen"
    EXPLORERS_GUIDE_TO_WILDEMOUNT = "Explorer's Guide to Wildemount"
    FIZBANS_TREASURY_OF_DRAGONS = "Fizban's Treasury of Dragons"
    FORGE_OF_THE_ARTIFICER = "Eberron - Forge of the Artificer"
    HEROES_OF_EBERRON = "Eberron - Heroes of Eberron"
    HEROES_OF_FAERUN = "Forgotten Realms - Heroes of Faerun"
    SWORD_COAST_ADVENTURERS_GUIDE = "Sword Coast Adventurer's Guide"
    TASHAS_CAULDRON_OF_EVERYTHING = "Tasha's Cauldron of Everything"
    THE_HORRORS_WITHIN = "Ravenloft - The Horrors Within"
    VAN_RICHTENS_GUIDE_TO_RAVENLOFT = "Van Richten's Guide to Ravenloft"
    WORLD_OF_WARCRAFT = "World of Warcraft"
    XANATHARS_GUIDE_TO_EVERYTHING = "Xanathar's Guide to Everything"
