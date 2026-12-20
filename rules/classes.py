from enum import Enum

from rules.abilities import Ability
from rules.dice import Die
from rules.sourcebooks import Sourcebook

ARTIFICER_HIT_DIE = 8
BARBARIAN_HIT_DIE = 12
BARD_HIT_DIE = 8
CLERIC_HIT_DIE = 8
DRUID_HIT_DIE = 8
FIGHTER_HIT_DIE = 10
MONK_HIT_DIE = 8
PALADIN_HIT_DIE = 10
PSION_HIT_DIE = 6
RANGER_HIT_DIE = 10
ROGUE_HIT_DIE = 8
SORCERER_HIT_DIE = 6
WARLOCK_HIT_DIE = 8
WIZARD_HIT_DIE = 6


class CharacterClass(str, Enum):
    ARTIFICER = "Artificer"
    BARBARIAN = "Barbarian"
    BARD = "Bard"
    CLERIC = "Cleric"
    DRUID = "Druid"
    FIGHTER = "Fighter"
    MONK = "Monk"
    PALADIN = "Paladin"
    RANGER = "Ranger"
    ROGUE = "Rogue"
    SORCERER = "Sorcerer"
    WARLOCK = "Warlock"
    WIZARD = "Wizard"

    @property
    def hit_die(self) -> "Die":
        hit_dice_mapping = {
            CharacterClass.ARTIFICER: ARTIFICER_HIT_DIE,
            CharacterClass.BARBARIAN: BARBARIAN_HIT_DIE,
            CharacterClass.BARD: BARD_HIT_DIE,
            CharacterClass.CLERIC: CLERIC_HIT_DIE,
            CharacterClass.DRUID: DRUID_HIT_DIE,
            CharacterClass.FIGHTER: FIGHTER_HIT_DIE,
            CharacterClass.MONK: MONK_HIT_DIE,
            CharacterClass.PALADIN: PALADIN_HIT_DIE,
            CharacterClass.RANGER: RANGER_HIT_DIE,
            CharacterClass.ROGUE: ROGUE_HIT_DIE,
            CharacterClass.SORCERER: SORCERER_HIT_DIE,
            CharacterClass.WARLOCK: WARLOCK_HIT_DIE,
            CharacterClass.WIZARD: WIZARD_HIT_DIE,
        }
        return Die(hit_dice_mapping[self])

    @property
    def average_hit_die(self) -> int:
        return (self.hit_die // 2) + 1

    @property
    def starting_gold(self) -> int:
        """The class's flat starting gold: the last "Choose A/B/..."
        alternative of its Starting Equipment (e.g. Fighter's "... or (C)
        155 GP"), which is always gold with no items - see
        SourceTexts/ClassTexts/<class>.txt."""
        starting_gold_mapping = {
            CharacterClass.ARTIFICER: 150,
            CharacterClass.BARBARIAN: 75,
            CharacterClass.BARD: 90,
            CharacterClass.CLERIC: 110,
            CharacterClass.DRUID: 50,
            CharacterClass.FIGHTER: 155,
            CharacterClass.MONK: 50,
            CharacterClass.PALADIN: 150,
            CharacterClass.RANGER: 150,
            CharacterClass.ROGUE: 100,
            CharacterClass.SORCERER: 50,
            CharacterClass.WARLOCK: 100,
            CharacterClass.WIZARD: 55,
        }
        return starting_gold_mapping[self]

    @property
    def multiclass_prerequisites(self) -> list[tuple["Ability", ...]]:
        """2024 PHB multiclassing: a score of 13+ in every listed group (any
        one ability of a group suffices - Fighter needs STR *or* DEX)."""
        a = Ability
        return {
            CharacterClass.ARTIFICER: [(a.INTELLIGENCE,)],
            CharacterClass.BARBARIAN: [(a.STRENGTH,)],
            CharacterClass.BARD: [(a.CHARISMA,)],
            CharacterClass.CLERIC: [(a.WISDOM,)],
            CharacterClass.DRUID: [(a.WISDOM,)],
            CharacterClass.FIGHTER: [(a.STRENGTH, a.DEXTERITY)],
            CharacterClass.MONK: [(a.DEXTERITY,), (a.WISDOM,)],
            CharacterClass.PALADIN: [(a.STRENGTH,), (a.CHARISMA,)],
            CharacterClass.RANGER: [(a.DEXTERITY,), (a.WISDOM,)],
            CharacterClass.ROGUE: [(a.DEXTERITY,)],
            CharacterClass.SORCERER: [(a.CHARISMA,)],
            CharacterClass.WARLOCK: [(a.CHARISMA,)],
            CharacterClass.WIZARD: [(a.INTELLIGENCE,)],
        }[self]


class Subclass(str, Enum):
    """A subclass: its name is the member's value and `source` is the book
    it comes from. Each member is written `LORE = "College of Lore",
    Sourcebook.PLAYERS_HANDBOOK`; the value is still the name alone."""

    source: Sourcebook

    def __new__(cls, name: str, source: Sourcebook) -> "Subclass":
        member = str.__new__(cls, name)
        member._value_ = name
        member.source = source
        return member


class ArtificerSubclass(Subclass):
    ALCHEMIST = "Alchemist", Sourcebook.FORGE_OF_THE_ARTIFICER
    ARMORER = "Armorer", Sourcebook.FORGE_OF_THE_ARTIFICER
    ARTILLERIST = "Artillerist", Sourcebook.FORGE_OF_THE_ARTIFICER
    BATTLE_SMITH = "Battle Smith", Sourcebook.FORGE_OF_THE_ARTIFICER
    CARTOGRAPHER = "Cartographer", Sourcebook.FORGE_OF_THE_ARTIFICER
    REANIMATOR = "Reanimator", Sourcebook.THE_HORRORS_WITHIN


class PaladinSubclass(Subclass):
    OATH_OF_DEVOTION = "Oath of Devotion", Sourcebook.PLAYERS_HANDBOOK
    OATH_OF_THE_ANCIENTS = "Oath of the Ancients", Sourcebook.PLAYERS_HANDBOOK
    OATH_OF_GLORY = "Oath of Glory", Sourcebook.PLAYERS_HANDBOOK
    OATH_OF_VENGEANCE = "Oath of Vengeance", Sourcebook.PLAYERS_HANDBOOK
    OATH_OF_GENIES = "Oath of Genies", Sourcebook.HEROES_OF_FAERUN
    OATH_OF_THE_EBON_BLADE = "Oath of the Ebon Blade", Sourcebook.WORLD_OF_WARCRAFT
    OATH_OF_THE_HOLY = "Oath of the Holy", Sourcebook.WORLD_OF_WARCRAFT


class PaladinSubclass2014(Subclass):
    OATHBREAKER = "Oathbreaker", Sourcebook.DUNGEON_MASTERS_GUIDE_2014
    REDEMPTION = "Oath of Redemption", Sourcebook.XANATHARS_GUIDE_TO_EVERYTHING
    CONQUEST = "Oath of Conquest", Sourcebook.XANATHARS_GUIDE_TO_EVERYTHING
    CROWN = "Oath of the Crown", Sourcebook.SWORD_COAST_ADVENTURERS_GUIDE
    WATCHERS = "Oath of the Watchers", Sourcebook.TASHAS_CAULDRON_OF_EVERYTHING


class PaladinEbonBladeRune(str, Enum):
    """The rune inscribed with Runeforging (Oath of the Ebon Blade)."""

    BLOOD = "Blood"
    FROST = "Frost"
    UNHOLY = "Unholy"


class ClericSubclass(Subclass):
    LIGHT = "Light", Sourcebook.PLAYERS_HANDBOOK
    LIFE = "Life", Sourcebook.PLAYERS_HANDBOOK
    WAR = "War", Sourcebook.PLAYERS_HANDBOOK
    KNOWLEDGE = "Knowledge", Sourcebook.HEROES_OF_FAERUN
    TRICKERY = "Trickery", Sourcebook.PLAYERS_HANDBOOK
    GRAVE = "Grave", Sourcebook.XANATHARS_GUIDE_TO_EVERYTHING
    ARCANA = "Arcana", Sourcebook.ARCANA_UNLEASHED
    DISCIPLINE = "Discipline", Sourcebook.WORLD_OF_WARCRAFT
    SHADOW = "Shadow", Sourcebook.WORLD_OF_WARCRAFT


class ClericSubclass2014(Subclass):
    FORGE = "Forge", Sourcebook.XANATHARS_GUIDE_TO_EVERYTHING
    DEATH = "Death", Sourcebook.DUNGEON_MASTERS_GUIDE_2014
    NATURE = "Nature", Sourcebook.PLAYERS_HANDBOOK_2014
    ORDER = "Order", Sourcebook.TASHAS_CAULDRON_OF_EVERYTHING
    PEACE = "Peace", Sourcebook.TASHAS_CAULDRON_OF_EVERYTHING
    TEMPEST = "Tempest", Sourcebook.PLAYERS_HANDBOOK_2014
    TWILIGHT = "Twilight", Sourcebook.TASHAS_CAULDRON_OF_EVERYTHING


class RogueSubclass(Subclass):
    THIEF = "Thief", Sourcebook.PLAYERS_HANDBOOK
    ASSASSIN = "Assassin", Sourcebook.PLAYERS_HANDBOOK
    ARCANE_TRICKSTER = "Arcane Trickster", Sourcebook.PLAYERS_HANDBOOK
    SOUL_KNIFE = "Soul Knife", Sourcebook.PLAYERS_HANDBOOK
    SCION_OF_THE_THREE = "Scion of the Three", Sourcebook.HEROES_OF_FAERUN
    PHANTOM = "Phantom", Sourcebook.TASHAS_CAULDRON_OF_EVERYTHING
    SWASHBUCKLER = "Swashbuckler", Sourcebook.WORLD_OF_WARCRAFT


class RogueSubclass2014(Subclass):
    SWASHBUCKLER = "Swashbuckler", Sourcebook.XANATHARS_GUIDE_TO_EVERYTHING
    MASTERMIND = "Mastermind", Sourcebook.XANATHARS_GUIDE_TO_EVERYTHING
    SCOUT = "Scout", Sourcebook.XANATHARS_GUIDE_TO_EVERYTHING


class BardSubclass(Subclass):
    LORE = "College of Lore", Sourcebook.PLAYERS_HANDBOOK
    VALOR = "College of Valor", Sourcebook.PLAYERS_HANDBOOK
    GLAMOUR = "College of Glamour", Sourcebook.PLAYERS_HANDBOOK
    MOON = "College of the Moon", Sourcebook.HEROES_OF_FAERUN
    DANCE = "College of Dance", Sourcebook.PLAYERS_HANDBOOK
    SPIRITS = "College of Spirits", Sourcebook.VAN_RICHTENS_GUIDE_TO_RAVENLOFT


class BardSubclass2014(Subclass):
    ELOQUENCE = "College of Eloquence", Sourcebook.TASHAS_CAULDRON_OF_EVERYTHING
    WHISPERS = "College of Whispers", Sourcebook.XANATHARS_GUIDE_TO_EVERYTHING
    SWORD = "College of Swords", Sourcebook.XANATHARS_GUIDE_TO_EVERYTHING
    CREATION = "College of Creation", Sourcebook.TASHAS_CAULDRON_OF_EVERYTHING


class DruidSubclass(Subclass):
    MOON = "Circle of the Moon", Sourcebook.PLAYERS_HANDBOOK
    LAND = "Circle of the Land", Sourcebook.PLAYERS_HANDBOOK
    SEA = "Circle of the Sea", Sourcebook.PLAYERS_HANDBOOK
    STARS = "Circle of the Stars", Sourcebook.PLAYERS_HANDBOOK
    VERMIN = "Circle of Vermin", Sourcebook.DDB_DROPS_DECEMBER_2026


class DruidSubclass2014(Subclass):
    SPORES = "Circle of Spores", Sourcebook.TASHAS_CAULDRON_OF_EVERYTHING
    DREAMS = "Circle of Dreams", Sourcebook.XANATHARS_GUIDE_TO_EVERYTHING
    SHEPHERD = "Circle of the Shepherd", Sourcebook.XANATHARS_GUIDE_TO_EVERYTHING
    WILDFIRE = "Circle of Wildfire", Sourcebook.TASHAS_CAULDRON_OF_EVERYTHING


class DruidLandType(str, Enum):
    ARID = "Arid"
    POLAR = "Polar"
    TEMPERATE = "Temperate"
    TROPICAL = "Tropical"


class WizardSubclass(Subclass):
    ABJURER = "Abjurer", Sourcebook.PLAYERS_HANDBOOK
    DIVINER = "Diviner", Sourcebook.PLAYERS_HANDBOOK
    EVOKER = "Evoker", Sourcebook.PLAYERS_HANDBOOK
    ILLUSIONIST = "Illusionist", Sourcebook.PLAYERS_HANDBOOK
    BLADESINGER = "Bladesinger", Sourcebook.HEROES_OF_FAERUN
    TRANSMUTER = "Transmuter", Sourcebook.ARCANA_UNLEASHED
    CONJURER = "Conjurer", Sourcebook.ARCANA_UNLEASHED
    ENCHANTER = "Enchanter", Sourcebook.ARCANA_UNLEASHED
    NECROMANCER = "Necromancer", Sourcebook.ARCANA_UNLEASHED


class WizardSubclass2014(Subclass):
    ORDER_OF_SCRIBES = "Order of Scribes", Sourcebook.TASHAS_CAULDRON_OF_EVERYTHING
    CHRONURGY = "Chronurgy", Sourcebook.EXPLORERS_GUIDE_TO_WILDEMOUNT
    GRAVITURGY = "Graviturgy", Sourcebook.EXPLORERS_GUIDE_TO_WILDEMOUNT


class SorcererSubclass(Subclass):
    ABERRANT = "Aberrant Sorcery", Sourcebook.PLAYERS_HANDBOOK
    CLOCKWORK = "Clockwork Sorcery", Sourcebook.PLAYERS_HANDBOOK
    DRACONIC = "Draconic Sorcery", Sourcebook.PLAYERS_HANDBOOK
    SHADOW = "Shadow Sorcery", Sourcebook.THE_HORRORS_WITHIN
    SPELLFIRE = "Spellfire Sorcery", Sourcebook.HEROES_OF_FAERUN
    WILD_MAGIC = "Wild Magic Sorcery", Sourcebook.PLAYERS_HANDBOOK


class SorcererSubclass2014(Subclass):
    STORM = "Storm", Sourcebook.XANATHARS_GUIDE_TO_EVERYTHING
    DRACONIC = "Draconic", Sourcebook.PLAYERS_HANDBOOK_2014
    DIVINE_SOUL = "Divine Soul", Sourcebook.XANATHARS_GUIDE_TO_EVERYTHING
    LUNAR_SORCERY = "Lunar Sorcery", Sourcebook.DRAGONLANCE_SHADOW_OF_THE_DRAGON_QUEEN


class WarlockSubclass(Subclass):
    THE_FIEND = "The Fiend", Sourcebook.PLAYERS_HANDBOOK
    THE_ARCHFEY = "The Archfey", Sourcebook.PLAYERS_HANDBOOK
    THE_GREAT_OLD_ONE = "The Great Old One", Sourcebook.PLAYERS_HANDBOOK
    THE_UNDEAD = "The Undead", Sourcebook.THE_HORRORS_WITHIN
    THE_CELESTIAL = "The Celestial", Sourcebook.PLAYERS_HANDBOOK
    THE_VESTIGE = "The Vestige", Sourcebook.ARCANA_UNLEASHED


class WarlockSubclass2014(Subclass):
    HEXBLADE = "Hexblade", Sourcebook.XANATHARS_GUIDE_TO_EVERYTHING
    THE_FATHOMLESS = "The Fathomless", Sourcebook.TASHAS_CAULDRON_OF_EVERYTHING
    THE_GENIE = "The Genie", Sourcebook.TASHAS_CAULDRON_OF_EVERYTHING
    THE_UNDYING = "The Undying", Sourcebook.SWORD_COAST_ADVENTURERS_GUIDE


class WarlockGenieKind(str, Enum):
    DAO = "Dao"
    DJINNI = "Djinni"
    EFREETI = "Efreeti"
    MARID = "Marid"


class WarlockVestigeType(str, Enum):
    CELESTIAL = "Celestial"
    FIEND = "Fiend"
    UNDEAD = "Undead"


class WarlockVestigeDomain(str, Enum):
    LIFE = "Life"
    LIGHT = "Light"
    TRICKERY = "Trickery"
    WAR = "War"


class FighterSubclass(Subclass):
    BANNERET = "Banneret", Sourcebook.SWORD_COAST_ADVENTURERS_GUIDE
    BATTLE_MASTER = "Battle Master", Sourcebook.PLAYERS_HANDBOOK
    CHAMPION = "Champion", Sourcebook.PLAYERS_HANDBOOK
    ELDRITCH_KNIGHT = "Eldritch Knight", Sourcebook.PLAYERS_HANDBOOK
    PSI_WARRIOR = "Psi Warrior", Sourcebook.PLAYERS_HANDBOOK
    ARCANE_ARCHER = "Arcane Archer", Sourcebook.ARCANA_UNLEASHED
    SORROW_KNIGHT = "Sorrow Knight", Sourcebook.DDB_DROPS_OCTOBER_2026


class FighterSubclass2014(Subclass):
    RUNE_KNIGHT = "Rune Knight", Sourcebook.TASHAS_CAULDRON_OF_EVERYTHING
    CAVALIER = "Cavalier", Sourcebook.XANATHARS_GUIDE_TO_EVERYTHING
    ECHO_KNIGHT = "Echo Knight", Sourcebook.EXPLORERS_GUIDE_TO_WILDEMOUNT
    SAMURAI = "Samurai", Sourcebook.XANATHARS_GUIDE_TO_EVERYTHING


class RangerSubclass(Subclass):
    BEAST_MASTER = "Beast Master", Sourcebook.PLAYERS_HANDBOOK
    HUNTER = "Hunter", Sourcebook.PLAYERS_HANDBOOK
    FEY_WANDERER = "Fey Wanderer", Sourcebook.PLAYERS_HANDBOOK
    GLOOM_STALKER = "Gloom Stalker", Sourcebook.PLAYERS_HANDBOOK
    HOLLOW_WARDEN = "Hollow Warden", Sourcebook.THE_HORRORS_WITHIN
    WINTER_WALKER = "Winter Walker", Sourcebook.HEROES_OF_FAERUN
    DEMON_HUNTER = "Demon Hunter", Sourcebook.WORLD_OF_WARCRAFT


class RangerSubclass2014(Subclass):
    HORIZON_WALKER = "Horizon Walker", Sourcebook.XANATHARS_GUIDE_TO_EVERYTHING
    SWARMKEEPER = "Swarmkeeper", Sourcebook.TASHAS_CAULDRON_OF_EVERYTHING
    MONSTER_SLAYER = "Monster Slayer", Sourcebook.XANATHARS_GUIDE_TO_EVERYTHING
    DRAKEWARDEN = "Drakewarden", Sourcebook.FIZBANS_TREASURY_OF_DRAGONS


class MonkSubclass(Subclass):
    SHADOW = "Shadow", Sourcebook.PLAYERS_HANDBOOK
    MYSTIC_ARTS = "Mystic Arts", Sourcebook.ARCANA_UNLEASHED
    MERCY = "Mercy", Sourcebook.PLAYERS_HANDBOOK
    ELEMENTS = "the Elements", Sourcebook.PLAYERS_HANDBOOK
    OPEN_HAND = "Open Hand", Sourcebook.PLAYERS_HANDBOOK
    MYSTIC_BREWS = "Mystic Brews", Sourcebook.WORLD_OF_WARCRAFT


class MonkSubclass2014(Subclass):
    KENSEI = "Kensei", Sourcebook.XANATHARS_GUIDE_TO_EVERYTHING
    SUN_SOUL = "Sun Soul", Sourcebook.XANATHARS_GUIDE_TO_EVERYTHING
    ASTRAL_SELF = "Astral Self", Sourcebook.TASHAS_CAULDRON_OF_EVERYTHING
    DRUNKEN_MASTER = "Drunken Master", Sourcebook.XANATHARS_GUIDE_TO_EVERYTHING
    LONG_DEATH = "Long Death", Sourcebook.SWORD_COAST_ADVENTURERS_GUIDE


class BarbarianSubclass(Subclass):
    PATH_OF_THE_BERSERKER = "Path of the Berserker", Sourcebook.PLAYERS_HANDBOOK
    PATH_OF_THE_ZEALOT = "Path of the Zealot", Sourcebook.PLAYERS_HANDBOOK
    PATH_OF_THE_WORLD_TREE = "Path of the World Tree", Sourcebook.PLAYERS_HANDBOOK
    PATH_OF_THE_WILD_HEART = "Path of the Wild Heart", Sourcebook.PLAYERS_HANDBOOK
    PATH_OF_THE_ELEMENTS = "Path of the Elements", Sourcebook.WORLD_OF_WARCRAFT
    PATH_OF_THE_SPIRITUAL_GUARDIAN = (
        "Path of the Spiritual Guardian",
        Sourcebook.WORLD_OF_WARCRAFT,
    )


class BarbarianSubclass2014(Subclass):
    PATH_OF_THE_STORM_HERALD = (
        "Path of the Storm Herald",
        Sourcebook.XANATHARS_GUIDE_TO_EVERYTHING,
    )
    PATH_OF_THE_ANCESTRAL_GUARDIAN = (
        "Path of the Ancestral Guardian",
        Sourcebook.XANATHARS_GUIDE_TO_EVERYTHING,
    )
    PATH_OF_THE_BATTLERAGER = (
        "Path of the Battlerager",
        Sourcebook.SWORD_COAST_ADVENTURERS_GUIDE,
    )
    PATH_OF_WILD_MAGIC = "Path of Wild Magic", Sourcebook.TASHAS_CAULDRON_OF_EVERYTHING


class BarbarianStormEnvironment(str, Enum):
    DESERT = "Desert"
    SEA = "Sea"
    TUNDRA = "Tundra"
