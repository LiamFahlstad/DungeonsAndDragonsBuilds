from enum import Enum


def enum_text(value: object) -> str:
    """The text of a value that's an enum member where it's built and its
    plain string once a saved log gives it back (DamageType.FIRE or "Fire":
    "Fire"). Most of these enums are `(str, Enum)`, whose str() is
    "DamageType.FIRE", so they can't simply be formatted. Comparing needs
    no helper: a str enum already equals its text."""
    return value.value if isinstance(value, Enum) else str(value)


# Rules numbers (level range, proficiency bonus, ability score caps, ...) are
# in core/rules.py. The class tables below stay with CharacterClass.

###### HIT DICE ######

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


class Species(str, Enum):
    HUMAN = "Human"
    ELF = "Elf"
    DWARF = "Dwarf"
    HALFLING = "Halfling"
    ORC = "Orc"
    GNOME = "Gnome"
    TIEFLING = "Tiefling"
    DRAGONBORN = "Dragonborn"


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


###### ABILITIES AND SKILLS ######


class Ability(str, Enum):
    STRENGTH = "Strength"
    DEXTERITY = "Dexterity"
    CONSTITUTION = "Constitution"
    INTELLIGENCE = "Intelligence"
    WISDOM = "Wisdom"
    CHARISMA = "Charisma"

    @property
    def short_name(self) -> str:
        short_names = {
            Ability.STRENGTH: "STR",
            Ability.DEXTERITY: "DEX",
            Ability.CONSTITUTION: "CON",
            Ability.INTELLIGENCE: "INT",
            Ability.WISDOM: "WIS",
            Ability.CHARISMA: "CHA",
        }
        return short_names[self]

    @classmethod
    def from_short_name(cls, short_name: str) -> "Ability":
        """The ability whose short name ("WIS") `short_name` is; ValueError
        for any other text."""
        for ability in cls:
            if ability.short_name == short_name:
                return ability
        known = ", ".join(ability.short_name for ability in cls)
        raise ValueError(f"{short_name!r} is not an ability's short name ({known})")


class Skill(str, Enum):
    ACROBATICS = "Acrobatics"  # Dexterity
    ANIMAL_HANDLING = "Animal Handling"  # Wisdom
    ARCANA = "Arcana"  # Intelligence
    ATHLETICS = "Athletics"  # Strength
    DECEPTION = "Deception"  # Charisma
    HISTORY = "History"  # Intelligence
    INSIGHT = "Insight"  # Wisdom
    INTIMIDATION = "Intimidation"  # Charisma
    INVESTIGATION = "Investigation"  # Intelligence
    MEDICINE = "Medicine"  # Wisdom
    NATURE = "Nature"  # Intelligence
    PERCEPTION = "Perception"  # Wisdom
    PERFORMANCE = "Performance"  # Charisma
    PERSUASION = "Persuasion"  # Charisma
    RELIGION = "Religion"  # Intelligence
    SLEIGHT_OF_HAND = "Sleight of Hand"  # Dexterity
    STEALTH = "Stealth"  # Dexterity
    SURVIVAL = "Survival"  # Wisdom

    @staticmethod
    def list_sorted() -> list["Skill"]:
        return sorted(Skill, key=lambda skill: skill.value)


class HomeBrewSkill(str, Enum):
    ACROBATICS = "Acrobatics"  # Dexterity
    SPIRIT = "Spirit"  # Wisdom
    ARCANA = "Arcana"  # Intelligence
    ATHLETICS = "Athletics"  # Strength
    DECEPTION = "Deception"  # Charisma
    LORE = "Lore"  # Intelligence
    INSIGHT = "Insight"  # Wisdom
    INTIMIDATION = "Intimidation"  # Charisma
    INVESTIGATION = "Investigation"  # Intelligence
    MEDICINE = "Medicine"  # Wisdom
    NATURE = "Nature"  # Intelligence
    PERCEPTION = "Perception"  # Wisdom
    PERFORMANCE = "Performance"  # Charisma
    PERSUASION = "Persuasion"  # Charisma
    SLEIGHT_OF_HAND = "Sleight of Hand"  # Dexterity
    STEALTH = "Stealth"  # Dexterity

    @staticmethod
    def list_sorted() -> list["HomeBrewSkill"]:
        return sorted(HomeBrewSkill, key=lambda skill: skill.value)


class SkillConfig(str, Enum):
    DEFAULT = "Default"
    HOMEBREW = "Homebrew"

    @staticmethod
    def map_homebrew_to_default(skill: HomeBrewSkill) -> list[Skill]:
        default_mapping = {
            HomeBrewSkill.ACROBATICS: [Skill.ACROBATICS],
            HomeBrewSkill.SPIRIT: [Skill.ANIMAL_HANDLING],
            HomeBrewSkill.ARCANA: [Skill.ARCANA],
            HomeBrewSkill.ATHLETICS: [Skill.ATHLETICS],
            HomeBrewSkill.DECEPTION: [Skill.DECEPTION],
            HomeBrewSkill.LORE: [Skill.HISTORY, Skill.RELIGION],
            HomeBrewSkill.INSIGHT: [Skill.INSIGHT],
            HomeBrewSkill.INTIMIDATION: [Skill.INTIMIDATION],
            HomeBrewSkill.INVESTIGATION: [Skill.INVESTIGATION],
            HomeBrewSkill.MEDICINE: [Skill.MEDICINE],
            HomeBrewSkill.NATURE: [Skill.NATURE, Skill.SURVIVAL],
            HomeBrewSkill.PERCEPTION: [Skill.PERCEPTION],
            HomeBrewSkill.PERFORMANCE: [Skill.PERFORMANCE],
            HomeBrewSkill.PERSUASION: [Skill.PERSUASION],
            HomeBrewSkill.SLEIGHT_OF_HAND: [Skill.SLEIGHT_OF_HAND],
            HomeBrewSkill.STEALTH: [Skill.STEALTH],
        }
        return default_mapping[skill]


class DiceRollCondition(str, Enum):
    ADVANTAGE = "Advantage"
    DISADVANTAGE = "Disadvantage"
    NEUTRAL = "Neutral"


def combine_roll_conditions(conditions) -> DiceRollCondition:
    """The roll to make given every Advantage/Disadvantage source: having both
    cancels out to a straight roll, however many of each there are."""
    advantage = DiceRollCondition.ADVANTAGE in conditions
    disadvantage = DiceRollCondition.DISADVANTAGE in conditions
    if advantage == disadvantage:
        return DiceRollCondition.NEUTRAL
    return DiceRollCondition.ADVANTAGE if advantage else DiceRollCondition.DISADVANTAGE


###### SUBCLASSES ######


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


class CreatureSize(str, Enum):
    TINY = "Tiny"
    SMALL = "Small"
    MEDIUM = "Medium"
    LARGE = "Large"
    HUGE = "Huge"
    GARGANTUAN = "Gargantuan"


class DamageType(str, Enum):
    ACID = "Acid"
    BLUDGEONING = "Bludgeoning"
    COLD = "Cold"
    FIRE = "Fire"
    FORCE = "Force"
    LIGHTNING = "Lightning"
    NECROTIC = "Necrotic"
    PIERCING = "Piercing"
    POISON = "Poison"
    PSYCHIC = "Psychic"
    RADIANT = "Radiant"
    SLASHING = "Slashing"
    THUNDER = "Thunder"


# Damage type color mapping (mirrors Spell.SCHOOL_COLORS)
DAMAGE_TYPE_COLORS: dict[str, str] = {
    "Acid": "#7CB342",
    "Bludgeoning": "#795548",
    "Cold": "#4FC3F7",
    "Fire": "#FF5722",
    "Force": "#BA68C8",
    "Lightning": "#FFC107",
    "Necrotic": "#4A148C",
    "Piercing": "#9E9E9E",
    "Poison": "#43A047",
    "Psychic": "#EC407A",
    "Radiant": "#FFD54F",
    "Slashing": "#B71C1C",
    "Thunder": "#3F51B5",
}


def get_damage_type_color(damage_type: str) -> str:
    """Return the color hex code for a damage type, or a default gray if unknown."""
    return DAMAGE_TYPE_COLORS.get(damage_type, "#999999")


class ArmorType(str, Enum):
    LIGHT = "Light"
    MEDIUM = "Medium"
    HEAVY = "Heavy"
    SHIELD = "Shield"


###### RESISTANCES, SENSES, AND LANGUAGES ######


class Language(str, Enum):
    COMMON = "Common"
    COMMON_SIGN_LANGUAGE = "Common Sign Language"
    DRACONIC = "Draconic"
    DWARVISH = "Dwarvish"
    ELVISH = "Elvish"
    GIANT = "Giant"
    GNOMISH = "Gnomish"
    GOBLIN = "Goblin"
    HALFLING = "Halfling"
    ORC = "Orc"
    ABYSSAL = "Abyssal"
    CELESTIAL = "Celestial"
    DEEP_SPEECH = "Deep Speech"
    INFERNAL = "Infernal"
    PRIMORDIAL = "Primordial"
    SYLVAN = "Sylvan"
    UNDERCOMMON = "Undercommon"
    DRUIDIC = "Druidic"
    THIEVES_CANT = "Thieves' Cant"

    @staticmethod
    def list_sorted() -> list["Language"]:
        return sorted(Language, key=lambda language: language.value)


class Sense(str, Enum):
    DARKVISION = "Darkvision"
    BLINDSIGHT = "Blindsight"
    TREMORSENSE = "Tremorsense"
    TRUESIGHT = "Truesight"


class Condition(str, Enum):
    BLINDED = "Blinded"
    CHARMED = "Charmed"
    DEAFENED = "Deafened"
    EXHAUSTION = "Exhaustion"
    FRIGHTENED = "Frightened"
    GRAPPLED = "Grappled"
    INCAPACITATED = "Incapacitated"
    INVISIBLE = "Invisible"
    PARALYZED = "Paralyzed"
    PETRIFIED = "Petrified"
    POISONED = "Poisoned"
    PRONE = "Prone"
    RESTRAINED = "Restrained"
    STUNNED = "Stunned"
    UNCONSCIOUS = "Unconscious"

    @staticmethod
    def list_sorted() -> list["Condition"]:
        return sorted(Condition, key=lambda condition: condition.value)


class Die(int, Enum):
    D1 = 1
    D4 = 4
    D6 = 6
    D8 = 8
    D10 = 10
    D12 = 12
    D20 = 20

    @property
    def average(self) -> float:
        return (self.value + 1) / 2

    @property
    def notation(self) -> str:
        """The die as dice text writes it: "d6"."""
        return f"d{self.value}"

    @classmethod
    def die_from_value(cls, value: int) -> "Die":
        for die in Die:
            if die.value == value:
                return die
        raise ValueError(f"No Die found with value {value}")

    def average_with_advantage(self) -> float:
        sides = self.value
        return sum(
            k * ((k / sides) ** 2 - ((k - 1) / sides) ** 2) for k in range(1, sides + 1)
        )

    def average_with_disadvantage(self) -> float:
        sides = self.value
        return sum(
            k * (((sides - k + 1) / sides) ** 2 - ((sides - k) / sides) ** 2)
            for k in range(1, sides + 1)
        )
