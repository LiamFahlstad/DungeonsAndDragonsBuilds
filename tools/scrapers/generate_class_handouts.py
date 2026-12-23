"""
Generates player-facing HTML handouts summarizing each 2024-rules class and its
subclasses: flavor text (from SourceTexts), a hand-written mechanical summary,
and every class/subclass feature. The classes and subclasses are the ones
content/classes/catalog.py lists, and their features are what their level
builders grant with the Character Creator's default choices
(content/classes/default_builds.py), so they never drift from the sheets.

Run: python -m tools.scrapers.generate_class_handouts
Output: Output/ClassHandouts/index.html + one file per class.
"""

import io
import re
import typing
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import attr

from character_creator.registry import CHOICES
from content.classes.catalog import CLASSES, subclasses_of
from content.classes.class_builder import ClassEntry, LevelFeatures, SubclassEntry
from content.classes.class_proficiencies import (
    CLASS_SKILL_CHOICES,
    MulticlassProficiencies,
)
from content.classes.default_builds import (
    CHOSEN,
    DefaultBuild,
    DefaultChoices,
    Pick,
    build_with_defaults,
)
from content.classes.druid import druid_features
from content.classes.fighter.maneuvers import Maneuver, ManeuverWithSavingThrow
from content.classes.fighter.subclasses.fighter_arcane_archer import ArcaneShotOption
from content.classes.spell_slots import SpellSlots
from content.feats.epic_boons import EpicBoon
from engine.character.ability_scores import AbilityScores
from engine.character.character import Character
from engine.character.character_sources import CharacterSources
from engine.character.class_levels import ClassLevels
from engine.character.grants import Grants
from engine.features.feature import Feature
from rules.abilities import Ability
from rules.classes import (
    ArtificerSubclass,
    BarbarianSubclass,
    BarbarianSubclass2014,
    BardSubclass,
    BardSubclass2014,
    CharacterClass,
    ClericSubclass,
    ClericSubclass2014,
    DruidSubclass,
    DruidSubclass2014,
    FighterSubclass,
    FighterSubclass2014,
    MonkSubclass,
    MonkSubclass2014,
    PaladinSubclass,
    PaladinSubclass2014,
    RangerSubclass,
    RangerSubclass2014,
    RogueSubclass,
    RogueSubclass2014,
    SorcererSubclass,
    SorcererSubclass2014,
    Subclass,
    WarlockSubclass,
    WarlockSubclass2014,
    WizardSubclass,
    WizardSubclass2014,
)
from sheets import html
from sheets.feature_cards import FEATURE_CARD_CSS, write_feature_card

REPO = Path(__file__).resolve().parents[2]

CLASS_TEXT_DIR = REPO / "SourceTexts" / "ClassTexts"
SUBCLASS_TEXT_DIR_2024 = REPO / "SourceTexts" / "SubclassTexts2024"
SUBCLASS_TEXT_DIR_2014 = REPO / "SourceTexts" / "SubclassTexts2014"
OUTPUT_DIR = REPO / "Output" / "ClassHandouts"


# ===========================================================================
# Hand-written mechanical summaries (not from source text) — what each class
# actually *does* at the table, mechanically, beyond its flavor.
# ===========================================================================

CLASS_SUMMARIES: dict[CharacterClass, str] = {
    CharacterClass.ARTIFICER: (
        "A construct-and-invention themed half-caster (Intelligence). Its signature resource is "
        "Infusions — a handful of semi-permanent magic items you build into your gear between "
        "long rests — layered on top of an unusually early spellcasting progression (it gets "
        "spells at level 1, a level ahead of every other half-caster). Magical Tinkering and Right "
        "Tool for the Job add small utility tricks. The subclass, chosen at level 3, mostly decides "
        "which infused item or construct becomes your signature combat tool: a suit of armor for the "
        "Armorer, a cannon for the Artillerist, a companion construct for the Battle Smith, and so on."
    ),
    CharacterClass.BARBARIAN: (
        "A melee tank whose entire kit revolves around Rage: a limited-use resource (recharges on a "
        "long rest) that grants resistance to bludgeoning/piercing/slashing damage and a flat bonus to "
        "weapon damage while active. Reckless Attack lets you trade away your own defense for guaranteed "
        "advantage on your attacks, and Unarmored Defense (Constitution-based AC) means you're built to "
        "fight without armor. Nearly every subclass feature only triggers or improves while you're "
        "raging, so the subclass mostly reshapes what Rage does rather than giving you a separate "
        "resource of its own."
    ),
    CharacterClass.BARD: (
        "A full spellcaster (Charisma) whose real signature is Bardic Inspiration — a pool of dice, "
        "refreshed on a rest, that you hand out to allies (or yourself) to boost a roll or reduce "
        "damage taken. Expertise and Jack of All Trades make it the best all-round skill class in the "
        "game, and it has one of the widest spell lists of any class. Subclasses mostly change what "
        "Bardic Inspiration dice can additionally be spent on, so the class plays as a flexible "
        "support/skill hybrid rather than a pure blaster or healer."
    ),
    CharacterClass.CLERIC: (
        "A full spellcaster (Wisdom) built around Channel Divinity — a small, short-rest-refreshing "
        "pool used for Turn Undead and one or two domain-specific effects. Divine Order lets you pick "
        "between Protector (extra weapon/armor proficiency, a fighting-adjacent kit) or Thaumaturge "
        "(more caster utility) at level 1, so even the 'base' Cleric can lean martial. The Domain "
        "subclass, chosen at level 1, front-loads extra always-prepared spells and defines what Channel "
        "Divinity does, so it shapes the Cleric's table role (healer, striker, support) more than any "
        "other single choice."
    ),
    CharacterClass.DRUID: (
        "A full spellcaster (Wisdom) running two resource tracks at once: normal spell slots, and a "
        "limited number of Wild Shape uses that let you transform into a beast with its own separate "
        "HP pool for a set duration. Primal Order (Magician vs. Warden) is a small level-1 choice about "
        "whether you lean more caster or more melee-capable. The Circle subclass, taken at level 2, "
        "mostly expands what Wild Shape can turn into and adds spells that don't count against what you "
        "have prepared — making Druid the class best able to flex between 'squishy caster' and "
        "'melee beast' turn to turn."
    ),
    CharacterClass.FIGHTER: (
        "A non-caster (except Eldritch Knight) whose whole identity is action economy: more weapon "
        "attacks per round than any other class (up to three extra attacks by level 20), plus Action "
        "Surge for a bonus full turn and Second Wind/Indomitable for self-sustain. Weapon Mastery adds "
        "free rider effects to certain weapons. Because the base class has no resource-management "
        "gimmick the way a caster does, essentially all of the Fighter's build variety comes from its "
        "level-3 subclass — maneuvers for Battle Master, spells for Eldritch Knight, psionics for "
        "Psi Warrior, and so on."
    ),
    CharacterClass.MONK: (
        "A non-caster built around a shared Focus Point pool (2024's replacement for Ki) spent on "
        "bonus-action techniques — Flurry of Blows, Step of the Wind, Patient Defense — layered "
        "on an Unarmored Defense (Dex+Wis) and a scaling Martial Arts damage die. Deflect Attacks and "
        "eventually a second reaction let it punch above its weight defensively despite light armor. The "
        "subclass, picked at level 3, adds new ways to spend Focus Points rather than replacing the "
        "core loop, so every Monk plays similarly turn-to-turn regardless of subclass."
    ),
    CharacterClass.PALADIN: (
        "A half-caster (Charisma) that's durable in melee and converts spell slots directly into burst "
        "damage via Divine Smite, rather than casting many spells in a fight. Lay on Hands is a separate "
        "flat HP pool usable for out-of-combat healing or curing conditions, and Channel Divinity plus "
        "(from level 7) an Aura give the party passive buffs just by standing near you. The Oath "
        "subclass, chosen at level 3, supplies its own Channel Divinity options and a short thematic "
        "spell list, but the smite-for-burst-damage engine is the same across every Oath."
    ),
    CharacterClass.RANGER: (
        "A half-caster (Wisdom) that attacks like a Fighter (full Extra Attack progression) with a "
        "smaller spell list layered on top, plus Deft Explorer for skill/utility bonuses instead of a "
        "big combat resource. The level-3 subclass is where the real variety comes in: Beast Master "
        "gives you a second combat unit (a companion with its own turn), while the others (Hunter, "
        "Gloom Stalker, Fey Wanderer, etc.) instead bolt spells or combat tricks onto your own turn."
    ),
    CharacterClass.ROGUE: (
        "A non-caster (except Arcane Trickster) whose damage is gated behind Sneak Attack — one "
        "extra damage roll per turn, only when you have advantage or an ally is adjacent to your target "
        "— rather than multiple attacks. It compensates with the best action-economy toolkit for "
        "skills and mobility in the game: Cunning Action (bonus-action Dash/Disengage/Hide), Expertise, "
        "and later Evasion/Uncanny Dodge for survivability. The level-3 subclass mostly adds a new way "
        "to guarantee that once-per-turn advantage, or a side utility track (illusion/enchantment "
        "spells for Arcane Trickster, poison for Assassin, psionics for Soul Knife)."
    ),
    CharacterClass.SORCERER: (
        "A full spellcaster (Charisma) with a shorter, fixed spells-known list compared to Wizard or "
        "Cleric, but with Sorcery Points — a resource pool that fuels Metamagic (modifying how a "
        "spell works: Twinned, Quickened, etc.) and can be converted to and from spell slots via Font of "
        "Magic. That slot/point flexibility, not spell-list size, is the Sorcerer's core mechanical "
        "identity. The subclass, chosen at level 1, mostly adds its own bonus spells and an extra "
        "Sorcery Point sink rather than changing the core Metamagic engine."
    ),
    CharacterClass.WARLOCK: (
        "A full-caster-shaped class that actually runs on very few spell slots — but those slots "
        "recharge on a Short Rest and are always cast at your highest available level, which plays very "
        "differently from every other caster's long-rest economy. Most of a Warlock's build identity "
        "comes from Eldritch Invocations, an always-growing a-la-carte list of always-on tricks and "
        "spell-like abilities, plus a Pact Boon (Blade/Chain/Tome/Talisman) chosen at level 3. The "
        "Patron subclass, chosen at level 1, mostly gates which Invocations and bonus spells you can "
        "pick, rather than granting a separate resource of its own."
    ),
    CharacterClass.WIZARD: (
        "A full spellcaster (Intelligence) whose power budget lives almost entirely in 'which spells do "
        "I have prepared today' — it has one of the largest spell lists of any class and can "
        "permanently expand it by copying spells into its spellbook from scrolls or other wizards' "
        "books. Arcane Recovery lets it regain some spent spell slots on a Short Rest once per day, "
        "softening the usual long-rest-only slot economy other full casters are stuck with. The Arcane "
        "Tradition subclass, chosen at level 3, grants one signature ability at 3rd level and minor "
        "perks after, but doesn't change this fundamental 'prepared spell selection is the whole game' "
        "identity."
    ),
}


# ===========================================================================
# Class / subclass tables
# ===========================================================================


@dataclass(frozen=True)
class SubclassText:
    """What a subclass's handout section needs that its catalog entry
    doesn't hold: the name it's shown under, where its flavor text is and
    which edition's layout that file has, and whether it's listed with the
    legacy 2014 subclasses."""

    display_name: str
    text_dir: Path
    text_stem: str
    flavor_edition: str  # "2024" or "2014" (2014 used as a flavor-only fallback)
    summary: str  # hand-written: how it plays, mechanically
    is_legacy_2014: bool = False


def _text_2024(display_name: str, text_stem: str, summary: str) -> SubclassText:
    return SubclassText(
        display_name, SUBCLASS_TEXT_DIR_2024, text_stem, "2024", summary
    )


def _text_2014_flavor(display_name: str, text_stem: str, summary: str) -> SubclassText:
    """A 2024 subclass with no 2024 write-up: its flavor is the 2014 text."""
    return SubclassText(
        display_name, SUBCLASS_TEXT_DIR_2014, text_stem, "2014", summary
    )


def _legacy_2014(display_name: str, text_stem: str, summary: str) -> SubclassText:
    return SubclassText(
        display_name, SUBCLASS_TEXT_DIR_2014, text_stem, "2014", summary, True
    )


# The flavor-text file of each class, in CLASS_TEXT_DIR.
CLASS_TEXT_FILES: dict[CharacterClass, str] = {
    CharacterClass.ARTIFICER: "artificer.txt",
    CharacterClass.BARBARIAN: "barbarian.txt",
    CharacterClass.BARD: "bard.txt",
    CharacterClass.CLERIC: "cleric.txt",
    CharacterClass.DRUID: "druid.txt",
    CharacterClass.FIGHTER: "fighter.txt",
    CharacterClass.MONK: "monk.txt",
    CharacterClass.PALADIN: "paladin.txt",
    CharacterClass.RANGER: "ranger.txt",
    CharacterClass.ROGUE: "rogue.txt",
    CharacterClass.SORCERER: "sorcerer.txt",
    CharacterClass.WARLOCK: "warlock.txt",
    CharacterClass.WIZARD: "wizard.txt",
}

# Every subclass in content/classes/catalog.py has its handout text here, or
# is in LEFT_OUT with the reason. Keyed by class first: a Subclass is a str
# enum, so two classes' subclasses of the same name (Cleric and Monk "Shadow")
# are equal keys.
SUBCLASS_TEXTS: dict[CharacterClass, dict[Subclass, SubclassText]] = {
    CharacterClass.ARTIFICER: {
        ArtificerSubclass.ALCHEMIST: _text_2024(
            "Alchemist",
            "alchemist",
            summary=(
                "Turns your Infusions into a mobile alchemy lab: Experimental Elixir gives you a pool of "
                "temporary random-effect potions, and Alchemical Savant adds your Intelligence modifier to "
                "the healing or damage of spells cast through your tools. A support/utility caster who "
                "patches up the party with on-demand elixirs."
            ),
        ),
        ArtificerSubclass.ARMORER: _text_2024(
            "Armorer",
            "armorer",
            summary=(
                "Turns your own armor into the subclass's resource: Arcane Armor becomes a wearable focus "
                "with two interchangeable models (Guardian for tanking/melee, Infiltrator for ranged/"
                "skirmishing), each granting its own attack and defensive rider. Plays like an integrated "
                "melee/ranged combatant who is also a full support caster underneath the armor."
            ),
        ),
        ArtificerSubclass.ARTILLERIST: _text_2024(
            "Artillerist",
            "artillerist",
            summary=(
                "Gets a portable turret (Eldritch Cannon) you can plant and command as a bonus action for "
                "ranged damage, healing, or a defensive barrier, plus Arcane Firearm to boost your own "
                "spell damage. A ranged-focused controller who fights through a semi-autonomous companion "
                "instead of melee."
            ),
        ),
        ArtificerSubclass.BATTLE_SMITH: _text_2024(
            "Battle Smith",
            "battle_smith",
            summary=(
                "Gets Steel Defender, a combat-capable construct companion that fights on your turn and "
                "shares your proficiency bonus on its attacks, plus Battle Ready to let you use "
                "Intelligence for weapon attacks. Plays like a pet class hybridized with a melee-competent "
                "caster."
            ),
        ),
        ArtificerSubclass.CARTOGRAPHER: _text_2024(
            "Cartographer",
            "cartographer",
            summary=(
                "Focuses on exploration and battlefield-control magic — extra-dimensional maps, "
                "terrain-shaping and teleportation-style tricks — trading direct damage for movement and "
                "information control for the party."
            ),
        ),
        ArtificerSubclass.REANIMATOR: _text_2024(
            "Reanimator",
            "reanimator",
            summary=(
                "A necromancy-flavored Artificer that builds and commands undead-construct minions, "
                "similar in spirit to Battle Smith's Steel Defender but built around a growing minion "
                "roster instead of one companion."
            ),
        ),
    },
    CharacterClass.BARBARIAN: {
        BarbarianSubclass.PATH_OF_THE_BERSERKER: _text_2024(
            "Path of the Berserker",
            "path_of_the_berserker",
            summary=(
                "The straightforward damage path: Frenzy lets you make a bonus-action attack every turn "
                "you rage (at the cost of Exhaustion afterward), and later features let you shrug off "
                "being frightened or charmed. Highest single-target damage path, lowest utility."
            ),
        ),
        BarbarianSubclass.PATH_OF_THE_ELEMENTS: _text_2024(
            "Path of the Elements",
            "path_of_the_elements",
            summary=(
                "An elemental-storm path: each Rage (and a Bonus Action after) unleashes a Raging "
                "Elements option of flame, frost or lightning, Echo of the Elements adds Elementalism and "
                "Rage-fueled Daylight, Water Walk and Wind Wall (Wisdom), and Primordial Bond gives Cold, "
                "Fire and Lightning resistance while raging. Elemental Overload later empowers every "
                "option."
            ),
        ),
        BarbarianSubclass.PATH_OF_THE_SPIRITUAL_GUARDIAN: _text_2024(
            "Path of the Spiritual Guardian",
            "path_of_the_spiritual_guardian",
            summary=(
                "A protector path: while raging, your hits call spirits that add an effect of your choice "
                "to the target, Spirit Shield spends your Reaction to reduce damage to an ally within 30 "
                "feet, and Consult the Spirits casts Augury or Clairvoyance for free. Spirits' Fury later "
                "grants an extra attack on a high roll."
            ),
        ),
        BarbarianSubclass.PATH_OF_THE_WILD_HEART: _text_2024(
            "Path of the Wild Heart",
            "path_of_the_wild_heart",
            summary=(
                "A totem-animal path that grants a menu of passive animal-spirit benefits (Bear for extra "
                "resistance, Eagle for mobility, Wolf for pack tactics, etc.) chosen and swapped as you "
                "rage, plus a late-game beast-companion-style feature. Flexible buff/utility path layered "
                "onto the base Rage kit."
            ),
        ),
        BarbarianSubclass.PATH_OF_THE_WORLD_TREE: _text_2024(
            "Path of the World Tree",
            "path_of_the_world_tree",
            summary=(
                "A support-leaning path: Vitality of the Tree gives temporary HP you can share with "
                "allies, and Branches of the Tree lets you teleport short distances during Rage. Turns the "
                "Barbarian into a mobile, ally-protecting anchor rather than a pure striker."
            ),
        ),
        BarbarianSubclass.PATH_OF_THE_ZEALOT: _text_2024(
            "Path of the Zealot",
            "path_of_the_zealot",
            summary=(
                "A divine-fury path built for surviving death and punishing enemies: Rage bonus damage "
                "becomes Necrotic or Radiant, Warrior of the Gods makes you hard to permanently kill, and "
                "later features let you ignore death saves and deal extra damage on crits. Best pick for a "
                "Barbarian that wants to be the party's unkillable front line."
            ),
        ),
        BarbarianSubclass2014.PATH_OF_THE_ANCESTRAL_GUARDIAN: _legacy_2014(
            "Path of the Ancestral Guardian",
            "ancestral_guardian",
            summary=(
                "Turns Rage into a protective aura: nearby enemies have disadvantage on attack rolls against "
                "allies, and you can use Reaction to protect an ally by interposing your Rage resistance. "
                "A guardian/tank-focused Path trading damage for party defense."
            ),
        ),
        BarbarianSubclass2014.PATH_OF_THE_BATTLERAGER: _legacy_2014(
            "Path of the Battlerager",
            "battlerager",
            summary=(
                "A dex-based Barbarian using light armor and spiked armor: Reckless Assault lets you make "
                "bonus-action unarmed strikes during Rage, and Spiked Retribution triggers automatic damage "
                "on enemies who damage you. Built for aggressive, close-quarters mobile combat."
            ),
        ),
        BarbarianSubclass2014.PATH_OF_THE_STORM_HERALD: _legacy_2014(
            "Path of the Storm Herald",
            "storm_herald",
            summary=(
                "Rage manifests as a tempestuous aura: you emit a damage aura while raging (thunder or "
                "lightning), and can spend bonus actions to move the aura or deal extra damage. A blaster-style "
                "Path combining Rage durability with AoE rider damage."
            ),
        ),
        BarbarianSubclass2014.PATH_OF_WILD_MAGIC: _legacy_2014(
            "Path of Wild Magic",
            "barbarian_wild_magic",
            summary=(
                "Casting spells near you during Rage triggers random Wild Magic Surge effects (damage, teleport, "
                "forced movement, etc.), and you can spend rage to trigger surges deliberately. A chaotic, "
                "high-variance Path for Barbarians who want magical unpredictability mid-combat."
            ),
        ),
    },
    CharacterClass.BARD: {
        BardSubclass.DANCE: _text_2024(
            "College of Dance",
            "college_of_dance",
            summary=(
                "Trades some spellcasting for a martial-adjacent bonus-action dance stance (Dazzling/Tempo "
                "Footwork) that grants mobility, extra unarmed-strike-style attacks, or defensive bonuses "
                "— the Bard subclass built to stay in melee."
            ),
        ),
        BardSubclass.GLAMOUR: _text_2024(
            "College of Glamour",
            "college_of_glamour",
            summary=(
                "A charm/control-focused caster: Mantle of Inspiration grants temporary HP and free "
                "movement to allies who get Bardic Inspiration, and later features add powerful charm and "
                "command effects. Plays as a battlefield-repositioning support/controller."
            ),
        ),
        BardSubclass.LORE: _text_2024(
            "College of Lore",
            "college_of_lore",
            summary=(
                "The generalist's generalist: Bonus Proficiencies and Cutting Words (spend a Bardic "
                "Inspiration die to weaken an enemy's roll after the fact) plus eventually a boost to your "
                "own checks. Best pick for a skill-monkey/utility Bard rather than a combat specialist."
            ),
        ),
        BardSubclass.MOON: _text_2024(
            "College of the Moon",
            "college_of_the_moon",
            summary=(
                "A druidic-flavored Bard who can also Wild Shape into a limited beast form by spending "
                "Bardic Inspiration, blending normal Bard support magic with light shapeshifting utility "
                "and mobility."
            ),
        ),
        BardSubclass.SPIRITS: _text_2014_flavor(
            "College of Spirits",
            "spirits",
            summary=(
                "A fortune-telling caster whose Bardic Inspiration dice trigger random buff/debuff effects "
                "off a 'Spirit Tales' table, adding a gambling/random-swing element on top of the normal "
                "support kit."
            ),
        ),
        BardSubclass.VALOR: _text_2024(
            "College of Valor",
            "college_of_valor",
            summary=(
                "The martial Bard: bonus armor/shield/weapon proficiency, Extra Attack, and the ability to "
                "grant allies extra attacks or damage via Bardic Inspiration. Plays as a support character "
                "who can also stand in the front line."
            ),
        ),
        BardSubclass2014.CREATION: _legacy_2014(
            "College of Creation",
            "creation",
            summary=(
                "Bardic Inspiration grants temporary HP in addition to the bonus action die, and Mote of "
                "Potential lets an inspired ally gain a bonus to ability checks, attack rolls, or damage. A "
                "support Path built around boosting allies' own rolls rather than controlling the battlefield."
            ),
        ),
        BardSubclass2014.ELOQUENCE: _legacy_2014(
            "College of Eloquence",
            "eloquence",
            summary=(
                "Unsettling Words lets you spend a Bardic Inspiration die after someone in range makes an "
                "ability check, ability save, or attack roll, immediately imposing disadvantage. A counter/denial "
                "Path for disrupting enemy actions and saving throws mid-turn."
            ),
        ),
        BardSubclass2014.SWORD: _legacy_2014(
            "College of Swords",
            "swords",
            summary=(
                "Bonus armor/weapon proficiency and a Blade Flourish rider (bonus damage or forced movement) "
                "on weapon attacks triggered by Bardic Inspiration. A melee-focused Bard subclass trading spells "
                "for combat maneuvers."
            ),
        ),
        BardSubclass2014.WHISPERS: _legacy_2014(
            "College of Whispers",
            "whispers",
            summary=(
                "Psychic Scream lets an inspired creature deal psychic damage to a nearby target when they gain "
                "inspiration, plus later you can use Inspiration to amplify a creature's damage or create a "
                "magic ally. A subtle control/damage Path emphasizing illicit whispers and obfuscation."
            ),
        ),
    },
    CharacterClass.CLERIC: {
        ClericSubclass.ARCANA: _text_2024(
            "Arcana Domain",
            "arcana_domain",
            summary=(
                "A spell-tinkering Domain: bonus Wizard cantrips and always-prepared Wizard spells, and "
                "Channel Divinity can modify a spell as you cast it (temporary HP or a weakened save). "
                "Later adds a free Dispel Magic after healing and four high-level Wizard spells."
            ),
        ),
        ClericSubclass.DISCIPLINE: _text_2024(
            "Discipline Domain",
            "discipline_domain",
            summary=(
                "A Light-and-Void Domain that heals by harming: Holy Bolt spends Channel Divinity on a "
                "ranged Radiant spell attack, Atonement blesses creatures you heal so your damaging "
                "spells also heal them, and Luminous Barrier turns that blessing into Temporary Hit "
                "Points. Ultimate Penitence later empowers Holy Bolt."
            ),
        ),
        ClericSubclass.GRAVE: _text_2014_flavor(
            "Grave Domain",
            "grave",
            summary=(
                "A death-and-undead-focused Domain: guarantees maximum healing to creatures at 0 HP, "
                "detects undead, and later punishes enemies who land killing blows near you. Plays as a "
                "battlefield-medic/anti-undead specialist."
            ),
        ),
        ClericSubclass.KNOWLEDGE: _text_2024(
            "Knowledge Domain",
            "knowledge_domain",
            summary=(
                "A skill/utility Domain: bonus skill proficiencies with automatic expertise, and Visions "
                "of the Past for free divination-style information gathering. The least combat-focused "
                "Domain, built for out-of-combat problem solving."
            ),
        ),
        ClericSubclass.LIFE: _text_2024(
            "Life Domain",
            "life_domain",
            summary=(
                "The dedicated healer Domain: Disciple of Life adds flat extra healing to every healing "
                "spell you cast, plus heavy armor proficiency and a Channel Divinity that heals the party "
                "in a burst. Best pick for a Cleric whose main job is keeping the party alive."
            ),
        ),
        ClericSubclass.LIGHT: _text_2024(
            "Light Domain",
            "light_domain",
            summary=(
                "A damage-Domain built around radiant/fire cantrip scaling (Warding Flare imposes "
                "disadvantage on an attacker; later features add AoE radiant bursts). Plays as the closest "
                "thing Cleric has to a blaster caster."
            ),
        ),
        ClericSubclass.SHADOW: _text_2024(
            "Shadow Domain",
            "shadow_domain",
            summary=(
                "A Void Domain of attrition: Shadowform spends Channel Divinity on a shadowy form, "
                "Devouring Plague drains 1d10 Necrotic from a creature that fails a save and heals you by "
                "as much, and Dispersion is a Reaction that grants Resistance to all damage. Vampiric "
                "Embrace later heals allies from Shadowform's extra damage."
            ),
        ),
        ClericSubclass.TRICKERY: _text_2024(
            "Trickery Domain",
            "trickery_domain",
            summary=(
                "A stealth/illusion Domain: Blessing of the Trickster grants advantage on Stealth, and "
                "Invoke Duplicity conjures an illusory duplicate of yourself for feints and ranged spell "
                "relay. Plays as a support caster who leans into misdirection rather than direct healing "
                "or damage."
            ),
        ),
        ClericSubclass.WAR: _text_2024(
            "War Domain",
            "war_domain",
            summary=(
                "A melee-Domain: War Priest lets you make a bonus-action weapon attack a few times per "
                "rest, and Channel Divinity grants a big attack-roll bonus. Best pick for a Cleric who "
                "wants to fight in melee with a weapon rather than lean on spells alone."
            ),
        ),
        ClericSubclass2014.DEATH: _legacy_2014(
            "Death Domain",
            "death",
            summary=(
                "Reaper of the Dead adds a second melee attack to your Toll the Dead cantrip against undead/fiends, "
                "and Channel Divinity forces undead/fiends to make a save or be turned. An anti-undead-focused Domain "
                "with heavy crowd control."
            ),
        ),
        ClericSubclass2014.FORGE: _legacy_2014(
            "Forge Domain",
            "forge",
            summary=(
                "Bonus heavy armor proficiency and advantage on saving throws against magical effects, plus "
                "Channel Divinity to temporarily boost AC or damage rolls for an ally. A protection-themed Domain "
                "emphasizing durability and ally defense."
            ),
        ),
        ClericSubclass2014.NATURE: _legacy_2014(
            "Nature Domain",
            "nature",
            summary=(
                "Bonus Druid cantrips and heavy nature spells, plus the ability to command beasts with Channel "
                "Divinity and eventually shapeshift into beasts like a Druid. An outdoors/druidic Domain for a "
                "Divine caster who wants Wild Shape access."
            ),
        ),
        ClericSubclass2014.ORDER: _legacy_2014(
            "Order Domain",
            "order",
            summary=(
                "Emboldening Bond lets you create a link between you and nearby creatures granting temp HP and "
                "advantage on saves, plus Channel Divinity to add extra damage to an ally's attack. A support Domain "
                "focused on empowering others in a coordinated formation."
            ),
        ),
        ClericSubclass2014.PEACE: _legacy_2014(
            "Peace Domain",
            "peace",
            summary=(
                "Embody the Peace is the signature feature: you and nearby allies gain temporary HP at the start "
                "of their turn, and Channel Divinity grants advantage on ability checks/saves. An exceptionally "
                "strong support/defensive Domain with consistent HP and advantage provisioning."
            ),
        ),
        ClericSubclass2014.TEMPEST: _legacy_2014(
            "Tempest Domain",
            "tempest",
            summary=(
                "Bonus martial weapon proficiency and the ability to add thunder/lightning damage to your weapon "
                "attacks, plus Channel Divinity for a devastating AoE knockdown. A martial/damage Domain trading "
                "support for burst damage and forced movement."
            ),
        ),
        ClericSubclass2014.TWILIGHT: _legacy_2014(
            "Twilight Domain",
            "twilight",
            summary=(
                "Channel Divinity grants 300 feet of dim light and allies in it gain temporary HP at the start "
                "of turns, plus you can spend uses to grant temp HP reactively. An exceptionally strong defensive/"
                "support Domain providing near-permanent party HP top-ups and darkvision."
            ),
        ),
    },
    CharacterClass.DRUID: {
        DruidSubclass.LAND: _text_2024(
            "Circle of the Land",
            "circle_of_the_land",
            summary=(
                "A pure-caster Circle: gains extra always-prepared spells tied to a chosen terrain (arid, "
                "polar, temperate, or tropical) plus Natural Recovery (regain spell slots on a short "
                "rest) and terrain-based resistance. The Circle for a Druid who wants to stay a "
                "spellcaster rather than lean on Wild Shape."
            ),
        ),
        DruidSubclass.MOON: _text_2024(
            "Circle of the Moon",
            "circle_of_the_moon",
            summary=(
                "The combat-shapeshifter Circle: Wild Shape becomes usable as a bonus action, can turn "
                "into higher-CR combat beasts, and lets you spend spell slots to heal while shape-shifted. "
                "The default pick for a Druid who wants to fight primarily in beast form."
            ),
        ),
        DruidSubclass.SEA: _text_2024(
            "Circle of the Sea",
            "circle_of_the_sea",
            summary=(
                "A Wild-Shape-boosted Circle themed around the ocean: while shape-shifted you gain a "
                "radiant/cold rider on your attacks and later a party-wide protective aura. Blends "
                "melee-beast play with a support buff for allies."
            ),
        ),
        DruidSubclass.STARS: _text_2024(
            "Circle of the Stars",
            "circle_of_the_stars",
            summary=(
                "A ranged/support Circle: Starry Form lets you assume a glowing constellation shape "
                "(Archer, Chalice, or Dragon) granting ranged spell attacks, healing, or a movement/reach "
                "buff instead of a physical Beast form. The Circle for a Druid who wants Wild-Shape-like "
                "resource spending without becoming a melee beast."
            ),
        ),
        DruidSubclass.VERMIN: _text_2024(
            "Circle of Vermin",
            "circle_of_vermin",
            summary=(
                "A summoner/controller Circle built on Wild Companion: your familiar can be a Swarm of "
                "Bats, Rats or Piranhas that bites whoever it shares a space with and turns the ground "
                "around it into Difficult Terrain for enemies. Later the swarm gets tougher, you climb "
                "walls, and a spirit swarm lets you Dash and Disengage while infecting targets you hit."
            ),
        ),
        DruidSubclass2014.DREAMS: _legacy_2014(
            "Circle of Dreams",
            "dreams",
            summary=(
                "Serenity allows you to cause fatigue and grant advantage on saves to creatures in your radius, "
                "plus Waking Suggestion lets you implant a compulsion in a sleeping creature. A subtle control Domain "
                "emphasizing sleep, dreams, and mind-affecting magic."
            ),
        ),
        DruidSubclass2014.SHEPHERD: _legacy_2014(
            "Circle of the Shepherd",
            "shepherd",
            summary=(
                "Unicorn Guide grants temp HP to nearby creatures when you Wild Shape or use healing magic, and "
                "later you can summon spectral animals as companions. A support-focused Circle providing consistent "
                "ally buffing through summons."
            ),
        ),
        DruidSubclass2014.SPORES: _legacy_2014(
            "Circle of Spores",
            "spores",
            summary=(
                "Symbiotic Entity gives you temporary HP and benefits when you anger spores or take damage, and "
                "Fungal Infestation lets you animate dead humanoids as zombies. A melee/necromancy-flavored Circle "
                "that plays like a hybrid melee combatant."
            ),
        ),
        DruidSubclass2014.WILDFIRE: _legacy_2014(
            "Circle of Wildfire",
            "wildfire",
            summary=(
                "Wildfire Spirit summons a fire elemental companion that acts on your turn and can teleport to "
                "spread damage AoE, plus you can teleport through the spirit. A pet-companion Circle built around "
                "commanding a semi-autonomous fire elemental."
            ),
        ),
    },
    CharacterClass.FIGHTER: {
        FighterSubclass.ARCANE_ARCHER: _text_2024(
            "Arcane Archer",
            "arcane_archer",
            summary=(
                "A magical archer: a pool of Arcane Shot uses (Intelligence-based) adds options like "
                "Banishing, Bursting, Grasping or Seeking Shot to ranged ammunition attacks, plus "
                "Curving Shot to redirect misses and utility Magical Ammunition. Intelligence matters "
                "more than for most Fighters."
            ),
        ),
        FighterSubclass.BANNERET: _text_2014_flavor(
            "Banneret",
            "banneret",
            summary=(
                "A leadership subclass: Rallying Cry lets your Second Wind heal nearby allies too, and "
                "later features boost your and your allies' social/leadership rolls. A support-flavored "
                "Fighter that buffs the party rather than adding more personal damage."
            ),
        ),
        FighterSubclass.BATTLE_MASTER: _text_2024(
            "Battle Master",
            "battle_master",
            summary=(
                "The tactics subclass: a pool of Superiority Dice spent on Maneuvers (Trip Attack, "
                "Riposte, Precision Attack, etc.) that add riders to your existing attacks. The most "
                "build-flexible Fighter subclass — same action economy as base Fighter, but every attack "
                "can do something extra."
            ),
        ),
        FighterSubclass.CHAMPION: _text_2024(
            "Champion",
            "champion",
            summary=(
                "The simplest subclass: wider crit range (19-20, later 18-20) and passive bonuses "
                "(advantage on Initiative/Athletics, free movement after a crit, better death saves). No "
                "new resource to manage — just raw, low-complexity power."
            ),
        ),
        FighterSubclass.ELDRITCH_KNIGHT: _text_2024(
            "Eldritch Knight",
            "eldritch_knight",
            summary=(
                "Fighter's caster hybrid: a limited Wizard-style spell list (mostly Abjuration/Evocation) "
                "cast with Intelligence, plus War Magic to combine a cantrip with a weapon attack in the "
                "same turn. Adds spellcasting utility on top of the normal Fighter attack routine."
            ),
        ),
        FighterSubclass.PSI_WARRIOR: _text_2024(
            "Psi Warrior",
            "psi_warrior",
            summary=(
                "A psionics-flavored subclass: a pool of Psionic Energy dice spent on telekinetic attacks, "
                "damage reduction, and a controlled-fall/shove effect, plus eventually short-range "
                "teleportation. Adds a scaling resource-based toolkit without needing spell slots."
            ),
        ),
        FighterSubclass.SORROW_KNIGHT: _text_2024(
            "Sorrow Knight",
            "sorrow_knight",
            summary=(
                "A Shadowfell-touched subclass: a small pool of Despairing Strike Dice (regained on a Short "
                "Rest) adds Psychic damage plus a debuff (Deafened, save Disadvantage, later Incapacitated, "
                "Blinded or Exhaustion) to weapon hits, keyed to Wisdom. Later turns Tactical Shift into a "
                "frightening teleport and Action Surge into a damage-negating shade form."
            ),
        ),
        FighterSubclass2014.CAVALIER: _legacy_2014(
            "Cavalier",
            "cavalier",
            summary=(
                "Bonus proficiency with mounted combat plus Unwavering Mark to force enemies who damage your allies "
                "to make a save against your retaliation. A tank/leadership Fighter focused on mounted charge damage "
                "and protecting others."
            ),
        ),
        FighterSubclass2014.ECHO_KNIGHT: _legacy_2014(
            "Echo Knight",
            "echo_knight",
            summary=(
                "Echo Avatar creates a spectral duplicate that acts as an extension of yourself, letting you make "
                "attacks from its location and teleport to it. A mobility/positioning subclass emphasizing flanking "
                "and tactical placement."
            ),
        ),
        FighterSubclass2014.RUNE_KNIGHT: _legacy_2014(
            "Rune Knight",
            "rune_knight",
            summary=(
                "Giant's Might lets you grow large and gain bonus damage, strength, and reach, with Rune features "
                "granting saves, advantage, or forced movement. A size-shifting, rune-magic subclass built for "
                "adaptable battlefield control."
            ),
        ),
        FighterSubclass2014.SAMURAI: _legacy_2014(
            "Samurai",
            "samurai",
            summary=(
                "Fighting Spirit grants advantage on your first attack each round and let you heal as a bonus action "
                "while active, plus Elegant Courtier boosts social rolls. A focus-fueled precision striker subclass "
                "emphasizing poise and self-healing."
            ),
        ),
    },
    CharacterClass.MONK: {
        MonkSubclass.ELEMENTS: _text_2024(
            "Warrior of the Elements",
            "warrior_of_the_elements",
            summary=(
                "Formerly Four Elements: spend Focus Points to cast elemental-themed effects (fire, "
                "water, air, earth) as if they were spells — the Monk subclass that behaves most like a "
                "caster, trading some martial-arts uptime for elemental blasts and utility."
            ),
        ),
        MonkSubclass.MERCY: _text_2024(
            "Warrior of Mercy",
            "warrior_of_mercy",
            summary=(
                "A healer/debuffer subclass: Hands of Harm and Hands of Healing let your unarmed strikes "
                "deal extra necrotic damage or heal on demand by spending Focus Points, plus later "
                "features let you resist death yourself. The support-focused Monk."
            ),
        ),
        MonkSubclass.MYSTIC_ARTS: _text_2024(
            "Warrior of the Mystic Arts",
            "warrior_of_the_mystic_arts",
            summary=(
                "Formerly Astral Self: manifests glowing spectral arms and visage that extend your "
                "unarmed strike reach and let you use Wisdom for attacks, plus later features add flight "
                "and radiant/necrotic damage riders. A Focus-Point-fueled boost to your own melee output."
            ),
        ),
        MonkSubclass.MYSTIC_BREWS: _text_2024(
            "Warrior of Mystic Brews",
            "warrior_of_mystic_brews",
            summary=(
                "A drunken-fighting Monk: Drunken Technique adds Speed and a free Unarmed Strike to "
                "Patient Defense, Tipsy Sway adds evasive tricks, and Mystic Brew uses Brewer's Supplies "
                "to make a magical beverage after each rest (Cinnamon Dragon's fire breath and others), "
                "with more and combined brews at levels 11 and 17."
            ),
        ),
        MonkSubclass.OPEN_HAND: _text_2024(
            "Warrior of the Open Hand",
            "warrior_of_the_open_hand",
            summary=(
                "The default combat subclass: Open Hand Technique adds a rider (knock prone, push, or "
                "deny reactions) to your Flurry of Blows hits, plus later defensive and mobility bonuses. "
                "Straightforward striker/control Monk with no extra resource beyond Focus Points."
            ),
        ),
        MonkSubclass.SHADOW: _text_2024(
            "Warrior of Shadow",
            "warrior_of_shadow",
            summary=(
                "A stealth/teleport subclass: spend Focus Points to cast darkness and "
                "teleport-between-shadows effects, plus a summonable shadow duplicate at higher levels. "
                "Plays as a mobile skirmisher/assassin-style Monk."
            ),
        ),
        MonkSubclass2014.DRUNKEN_MASTER: _legacy_2014(
            "Way of the Drunken Master",
            "drunken_master",
            summary=(
                "Intoxicated Frenzy lets your unarmed strikes knock creatures prone or push them away during "
                "Flurry of Blows, plus Drunkard's Luck adds evasion-like saves. A mobile, control-focused Monastery "
                "trading direct damage for forced movement and positioning."
            ),
        ),
        MonkSubclass2014.KENSEI: _legacy_2014(
            "Way of the Kensei",
            "kensei",
            summary=(
                "Kensei Weapons expands your martial arts to use a chosen weapon alongside unarmed strikes with "
                "the same damage die, plus ranged weapon attacks gain a bonus die. A versatile weapon-using Monastery "
                "for a Monk who wants to wield implements."
            ),
        ),
        MonkSubclass2014.LONG_DEATH: _legacy_2014(
            "Way of the Long Death",
            "long_death",
            summary=(
                "Mastery of Death lets you spend ki points to avoid falling unconscious when you would reach 0 HP, "
                "plus later you resist necrotic damage and can animate corpses. A survival/undeath-themed Monastery "
                "built for grim durability."
            ),
        ),
        MonkSubclass2014.SUN_SOUL: _legacy_2014(
            "Way of the Sun Soul",
            "sun_soul",
            summary=(
                "Radiant Sun Bolt is an unarmed strike alternative that deals radiant damage and scales with your "
                "martial arts die, plus you gain bonus radiant-damage spells. A radiant-damage Monastery combining "
                "unarmed strikes with radiant spell synergy."
            ),
        ),
    },
    CharacterClass.PALADIN: {
        PaladinSubclass.OATH_OF_THE_ANCIENTS: _text_2024(
            "Oath of the Ancients",
            "oath_of_the_ancients",
            summary=(
                "A nature-and-light Oath built for endurance: Channel Divinity gives a big temporary "
                "AC/resistance-to-spells buff and a fear effect, and Aura of Warding grants resistance to "
                "spell damage. Best pick for a Paladin standing against heavy magical threats."
            ),
        ),
        PaladinSubclass.OATH_OF_DEVOTION: _text_2024(
            "Oath of Devotion",
            "oath_of_devotion",
            summary=(
                "The classic Oath: Channel Divinity adds a big single-attack accuracy boost or a frighten "
                "effect, and Aura of Devotion grants charm/fear immunity to you and nearby allies. "
                "Straightforward, reliable melee/support Paladin with no unusual mechanics."
            ),
        ),
        PaladinSubclass.OATH_OF_THE_EBON_BLADE: _text_2024(
            "Oath of the Ebon Blade",
            "oath_of_the_ebon_blade",
            summary=(
                "A death-knight Oath that swaps the Paladin's healing kit for runes: Death Coil replaces "
                "Lay On Hands, Runic Smite replaces Paladin's Smite, Runeforging inscribes a rune on your "
                "weapon whose Runic Power rides on Rune Strike, and the aura grants Cold, Necrotic and "
                "Psychic resistance. Your oath spells depend on the chosen rune."
            ),
        ),
        PaladinSubclass.OATH_OF_GENIES: _text_2024(
            "Oath of the Noble Genie",
            "oath_of_the_noble_genies",
            summary=(
                "A wish-granting-patron Oath: Channel Divinity lets you banish a creature briefly or "
                "teleport yourself, and later features grant an elemental damage rider and a genie-themed "
                "vessel item. Adds battlefield removal/mobility on top of the standard Smite engine."
            ),
        ),
        PaladinSubclass.OATH_OF_GLORY: _text_2024(
            "Oath of Glory",
            "oath_of_glory",
            summary=(
                "A competitive/heroic Oath: Channel Divinity boosts your speed and jump distance, and "
                "later features let you grant Heroic Inspiration and reroll ability checks for the party. "
                "Leans into athletic/heroic utility alongside normal Smite damage."
            ),
        ),
        PaladinSubclass.OATH_OF_THE_HOLY: _text_2024(
            "Oath of the Holy",
            "oath_of_the_holy",
            summary=(
                "A healer Oath: Beacon of Light spends Channel Divinity so an ally also regains half of "
                "every heal you give others, Lightbringer's Aura adds 1d6 healing for Bloodied allies in "
                "your aura, and Infusion of Light refills Lay On Hands from your Radiant spell damage. "
                "Holy Deliverance later empowers the aura."
            ),
        ),
        PaladinSubclass.OATH_OF_VENGEANCE: _text_2024(
            "Oath of Vengeance",
            "oath_of_vengeance",
            summary=(
                "A single-target hunter Oath: Channel Divinity marks a foe with advantage-granting, "
                "movement-denying effects, and Relentless Avenger lets you move after an opportunity "
                "attack. Best pick for a Paladin focused on shutting down one priority target rather than "
                "supporting the group."
            ),
        ),
        PaladinSubclass2014.CONQUEST: _legacy_2014(
            "Oath of Conquest",
            "conquest",
            summary=(
                "Guided Strike adds advantage to a weapon attack, and Conquering Presence frightens enemies who "
                "fail a save, locking them down so they can't move. A conquest/control Oath emphasizing fear and "
                "forced immobility."
            ),
        ),
        PaladinSubclass2014.CROWN: _legacy_2014(
            "Oath of the Crown",
            "crown",
            summary=(
                "Champion of Order adds proficiency to initiative and persuasion, plus Divine Purpose lets you "
                "make a bonus attack when an ally scores a hit nearby. A leadership/order-themed Oath focused on "
                "bolstering allies."
            ),
        ),
        PaladinSubclass2014.OATHBREAKER: _legacy_2014(
            "Oathbreaker",
            "oathbreaker",
            summary=(
                "A dark-themed Oath that channels necrotic/dark power: Aura of Hate lets undead/fiends nearby gain "
                "bonus damage, and Spiteful Rebuke forces attackers to make a save or take necrotic damage. A "
                "necromancy-flavored subclass for evil Paladins."
            ),
        ),
        PaladinSubclass2014.REDEMPTION: _legacy_2014(
            "Oath of Redemption",
            "redemption",
            summary=(
                "Emissary of Peace adds proficiency to social checks and grants temp HP to nearby allies, while "
                "Protective Bond lets you redirect damage a nearby creature takes to yourself. A pacifist/"
                "redemption-themed Oath for a Paladin focused on protection and healing."
            ),
        ),
        PaladinSubclass2014.WATCHERS: _legacy_2014(
            "Oath of the Watchers",
            "watchers",
            summary=(
                "Bonus spells and language proficiencies, plus Aura of the Sentinels grants nearby allies advantage "
                "on initiative and reaction attacks. A planar-warden Oath for a Paladin who stands watch against "
                "extraplanar threats."
            ),
        ),
    },
    CharacterClass.RANGER: {
        RangerSubclass.BEAST_MASTER: _text_2024(
            "Beast Master",
            "beast_master",
            summary=(
                "Gets Primal Companion, a full second combat unit (a beast that acts on your turn) whose "
                "attacks scale with your proficiency bonus. Plays like a pet class — most of the "
                "subclass's power sits in the companion, not in extra features for you."
            ),
        ),
        RangerSubclass.DEMON_HUNTER: _text_2024(
            "Demon Hunter",
            "demon_hunter",
            summary=(
                "A fel-magic Ranger: Soul Fragments (Wisdom-based crystals regained each Long Rest) fuel "
                "special powers such as Soul Cleave, Spectral Sight grants Blindsight and later "
                "Truesight, and Torment makes your Hunter's Mark target attack only you. Picks one Demon "
                "Hunter spell column (Devourer, Havoc or Vengeance)."
            ),
        ),
        RangerSubclass.FEY_WANDERER: _text_2024(
            "Fey Wanderer",
            "fey_wanderer",
            summary=(
                "A charm/illusion-flavored half-caster: bonus Enchantment/Illusion spells, a "
                "fear-inducing Otherworldly Glamour, and Beguiling Twist to resist and punish charm/fear "
                "effects. Adds social/control magic on top of standard Ranger attacks."
            ),
        ),
        RangerSubclass.GLOOM_STALKER: _text_2024(
            "Gloom Stalker",
            "gloom_stalker",
            summary=(
                "The ambush subclass: bonus initiative and a free extra attack (with bonus damage) on "
                "your first turn, plus darkvision and see-in-magical-darkness utility. Built to front-load "
                "huge burst damage on the opening round of combat."
            ),
        ),
        RangerSubclass.HOLLOW_WARDEN: _text_2024(
            "Hollow Warden",
            "hollow_warden",
            summary=(
                "A necrotic/undead-hunting subclass built around withering, life-draining melee riders and "
                "resistance-granting party support against death magic. Plays as a Ranger who trades some "
                "mobility tricks for sustain and anti-undead utility."
            ),
        ),
        RangerSubclass.HUNTER: _text_2024(
            "Hunter",
            "hunter",
            summary=(
                "The build-your-own-toolkit subclass: pick from a menu of combat features at each tier "
                "(e.g. extra damage vs. a chosen target, an AoE reaction attack, or multi-target attacks) "
                "to shape the Ranger into an AoE farmer, a single-target duelist, or a defensive "
                "skirmisher."
            ),
        ),
        RangerSubclass.WINTER_WALKER: _text_2024(
            "Winter Walker",
            "winter_walker",
            summary=(
                "A cold-themed subclass: bonus cold-damage riders, resistance to cold, and "
                "battlefield-control effects like ice terrain or a cold aura. Plays as a control/damage "
                "hybrid suited to attrition fights."
            ),
        ),
        RangerSubclass2014.DRAKEWARDEN: _legacy_2014(
            "Drakewarden",
            "drakewarden",
            summary=(
                "Drake Companion summons a drake that acts on your turn and grows with you, dealing bonus fire/poison "
                "damage on its attacks. A pet-companion Conclave trading some martial prowess for a scaled familiar."
            ),
        ),
        RangerSubclass2014.HORIZON_WALKER: _legacy_2014(
            "Horizon Walker",
            "horizon_walker",
            summary=(
                "Horizon Walker grants advantage on initiative and lets you cast Teleportation Circle at will, plus "
                "you add extra damage to attacks against creatures from other planes. A planar-exploration Conclave "
                "built for mobility and otherworldly threats."
            ),
        ),
        RangerSubclass2014.MONSTER_SLAYER: _legacy_2014(
            "Monster Slayer",
            "monster_slayer",
            summary=(
                "Slayer's Prey marks a creature, and each turn you add extra damage against it plus advantage on "
                "saves against its spells and abilities. A single-target-hunter Conclave focusing on marked-prey bonuses."
            ),
        ),
        RangerSubclass2014.SWARMKEEPER: _legacy_2014(
            "Swarmkeeper",
            "swarmkeeper",
            summary=(
                "Gathered Swarm conjures visible insects that deal bonus damage on your attacks and let you move a "
                "creature or trigger an AoE reaction. A swarm-companion Conclave that functions like a semi-autonomous "
                "entity."
            ),
        ),
    },
    CharacterClass.ROGUE: {
        RogueSubclass.ARCANE_TRICKSTER: _text_2024(
            "Arcane Trickster",
            "arcane_trickster",
            summary=(
                "Rogue's caster hybrid: a limited Wizard-style spell list (mostly Enchantment/Illusion) "
                "cast with Intelligence, plus Mage Hand Legerdemain to use an invisible spectral hand for "
                "sleight-of-hand tricks mid-combat. Adds utility/control spellcasting on top of Sneak "
                "Attack."
            ),
        ),
        RogueSubclass.ASSASSIN: _text_2024(
            "Assassin",
            "assassin",
            summary=(
                "The burst-damage subclass: advantage against any creature that hasn't acted yet in "
                "combat (a near-guaranteed Sneak Attack on a surprised or slower target), and Assassinate "
                "later adds automatic-crit-style bonus damage. Built to end a fight in the first round."
            ),
        ),
        RogueSubclass.PHANTOM: _text_2014_flavor(
            "Phantom",
            "phantom",
            summary=(
                "A death-and-soul-themed subclass: gain a free skill/tool proficiency each rest, deal "
                "bonus necrotic damage alongside Sneak Attack to a second target, and collect 'soul "
                "trinkets' from nearby deaths for minor magical bonuses. Adds consistent extra damage and "
                "utility."
            ),
        ),
        RogueSubclass.SCION_OF_THE_THREE: _text_2024(
            "Scion of the Three",
            "scion_of_the_three",
            summary=(
                "A patron-bound subclass granting a small at-will spell-like boon and a scaling combat "
                "rider tied to your chosen patron (fiend, fey, etc.), functioning like a mini-Warlock "
                "bolted onto Sneak Attack."
            ),
        ),
        RogueSubclass.SOUL_KNIFE: _text_2024(
            "Soul Knife",
            "soulknife",
            summary=(
                "A psionics-flavored subclass: manifests psychic dice used for ranged 'psychic blade' "
                "attacks (no weapon needed) and telepathy, plus a short-range teleport at higher levels. "
                "Best for a Rogue who wants ranged, weapon-less Sneak Attack delivery."
            ),
        ),
        RogueSubclass.SWASHBUCKLER: _text_2024(
            "Swashbuckler",
            "swashbuckler",
            summary=(
                "The duelist Rogue (2024 version): Fancy Footwork stops opportunity attacks from "
                "creatures you attacked, Rakish Audacity adds Charisma to Initiative and Sneak Attack "
                "when alone with a foe, and Panache and Dashing Strikes add Goad, Awe, Invigorate and "
                "Parrying Stance to Cunning Strike. Master Duelist adds a follow-up attack."
            ),
        ),
        RogueSubclass.THIEF: _text_2024(
            "Thief",
            "thief",
            summary=(
                "The generalist subclass: Fast Hands lets you use Cunning Action for extra item "
                "interactions (like drinking a potion or using a scroll as a bonus action), and "
                "Second-Story Work adds climbing speed and better jumps. Utility/mobility focused rather "
                "than adding damage."
            ),
        ),
        RogueSubclass2014.MASTERMIND: _legacy_2014(
            "Mastermind",
            "mastermind",
            summary=(
                "Master of Intrigue adds bonus intelligence-gathering and language proficiencies, plus Soul of "
                "Deceit lets you disengage/hide as a bonus action reliably and lie convincingly. An espionage/"
                "intrigue Archetype for a cunning infiltrator."
            ),
        ),
        RogueSubclass2014.SCOUT: _legacy_2014(
            "Scout",
            "scout",
            summary=(
                "Skirmisher grants extra Cunning Action uses and lets you move half your speed when you take a "
                "reaction, plus Ambush lets you roll initiative with advantage in a surprise round. A mobile "
                "skirmisher Archetype excelling in tactical positioning."
            ),
        ),
    },
    CharacterClass.SORCERER: {
        SorcererSubclass.ABERRANT: _text_2024(
            "Aberrant Sorcery",
            "aberrant_sorcery",
            summary=(
                "A psionics-flavored Sorcery: bonus telepathy and psychic-damage spells, and Sorcery "
                "Points can fuel telekinetic and mind-altering effects instead of only Metamagic. Adds a "
                "control/utility layer on top of the normal Sorcerer nova engine."
            ),
        ),
        SorcererSubclass.CLOCKWORK: _text_2024(
            "Clockwork Sorcery",
            "clockwork_sorcery",
            summary=(
                "An order-and-protection themed Sorcery: can restore a creature's HP or undo a bad "
                "outcome (reroll or negate a triggered effect) by spending Sorcery Points, functioning as "
                "a reactive defensive/support tool for the party."
            ),
        ),
        SorcererSubclass.DRACONIC: _text_2024(
            "Draconic Sorcery",
            "draconic_sorcery",
            summary=(
                "The tanky Sorcery: bonus HP per level, natural armor (better AC without armor), and a "
                "damage-type-matched resistance plus a breath-weapon-style spell rider. Best pick for a "
                "Sorcerer that wants to survive being hit rather than avoid it."
            ),
        ),
        SorcererSubclass.SHADOW: _text_2024(
            "Shadow Sorcery",
            "shadow_sorcery",
            summary=(
                "A necrotic/darkvision themed Sorcery: can see in magical darkness, gains a fear effect, "
                "and later can briefly become incorporeal to avoid damage. Leans into stealth and "
                "resilience over raw blasting."
            ),
        ),
        SorcererSubclass.SPELLFIRE: _text_2024(
            "Spellfire Sorcery",
            "spellfire_sorcery",
            summary=(
                "A fire-and-healing themed Sorcery: converts Sorcery Points into bonus fire damage or "
                "healing on your spells, functioning as a flexible damage/support toggle depending on "
                "what the fight needs."
            ),
        ),
        SorcererSubclass.WILD_MAGIC: _text_2024(
            "Wild Magic Sorcery",
            "wild_magic_sorcery",
            summary=(
                "The chaos Sorcery: casting spells can trigger random Wild Magic Surge effects, and "
                "Sorcery Points can be spent to force advantage/disadvantage on a roll (Bend Luck) or "
                "deliberately trigger a surge for a chance at a big effect. Highest ceiling, least "
                "predictable Sorcerer."
            ),
        ),
        SorcererSubclass2014.DIVINE_SOUL: _legacy_2014(
            "Divine Soul",
            "divine_soul",
            summary=(
                "Bonus cleric-flavored spells and Channel Divinity options (healing burst, turning undead), plus "
                "Unerring Spell lets you reroll damage dice. A divine-flavored Sorcery that blends cleric and sorcerer "
                "mechanics."
            ),
        ),
        SorcererSubclass2014.LUNAR_SORCERY: _legacy_2014(
            "Lunar Sorcery",
            "lunar_sorcery",
            summary=(
                "Moon Forms grant variable bonuses based on lunar phase (Waxing for temp HP/advantage, Full for extra "
                "damage, Waning for rerolls), and Lunar Embodiment adds lunar-themed spell options. A phase-dependent "
                "Sorcery that changes abilities based on active moon."
            ),
        ),
        SorcererSubclass2014.STORM: _legacy_2014(
            "Storm Sorcery",
            "storm_sorcery",
            summary=(
                "Storm Guide lets you choose who thunderstorm benefits (wind, lightning damage) apply to, plus "
                "Thunderbolt Strike allows bonus movement after lightning-damage hits. A storm/air-themed Sorcery "
                "emphasizing thunderstorm manipulation."
            ),
        ),
    },
    CharacterClass.WARLOCK: {
        WarlockSubclass.THE_ARCHFEY: _text_2024(
            "The Archfey",
            "archfey_patron",
            summary=(
                "A charm/mobility Patron: Fey Presence forces a fear or charm effect on nearby enemies, "
                "and Misty Escape lets you teleport away and turn invisible when hit. Best for a Warlock "
                "who wants to control the battlefield and then vanish."
            ),
        ),
        WarlockSubclass.THE_CELESTIAL: _text_2024(
            "The Celestial",
            "celestial_patron",
            summary=(
                "The healer Patron: bonus Radiant/healing spells and a Channel Divinity-style HP "
                "restoration or bonus fire/radiant damage on your cantrips. The best Patron for a Warlock "
                "filling a support role."
            ),
        ),
        WarlockSubclass.THE_FIEND: _text_2024(
            "The Fiend",
            "fiend_patron",
            summary=(
                "The nova-damage Patron: Dark One's Blessing grants temporary HP whenever you drop a "
                "creature to 0 HP, keeping you topped up mid-fight, alongside bonus fire/dark-themed "
                "spells. Best for an aggressive, front-line-adjacent Warlock."
            ),
        ),
        WarlockSubclass.THE_GREAT_OLD_ONE: _text_2024(
            "The Great Old One",
            "great_old_one_patron",
            summary=(
                "A telepathy/mind-control Patron: bonus telepathy, an Awakened Mind for silent "
                "communication, and later a frighten-and-incapacitate reaction. Leans into psychic "
                "control effects over direct damage."
            ),
        ),
        WarlockSubclass.THE_UNDEAD: _text_2024(
            "The Undead",
            "undead_patron",
            summary=(
                "A resilience Patron: Form of Dread lets you take on a frightening undead-like form "
                "granting resistance and a fear aura, plus later features let you ignore Exhaustion and "
                "stabilize automatically. Best for a Warlock built to keep fighting through punishment."
            ),
        ),
        WarlockSubclass.THE_VESTIGE: _text_2024(
            "The Vestige",
            "vestige_patron",
            summary=(
                "A companion Patron: a dying god's vestige (Celestial, Fiend or Undead) fights beside "
                "you with its own strike and a once-per-rest Divine Power, and you borrow a Cleric "
                "domain's spell list. Later features protect it and let it take a summoned-spirit form."
            ),
        ),
        WarlockSubclass2014.THE_FATHOMLESS: _legacy_2014(
            "The Fathomless",
            "fathomless",
            summary=(
                "Tentacle of the Deep conjures an invisible tentacle you can command as a bonus action for attacks/"
                "movement, plus you gain swimming speed and water-breathing. A sea-tentacle Patron that functions "
                "like a semi-autonomous limb."
            ),
        ),
        WarlockSubclass2014.HEXBLADE: _legacy_2014(
            "The Hexblade",
            "hexblade",
            summary=(
                "Hexblade's Curse marks a creature, letting you add bonus damage and force rerolls, plus bonus "
                "melee-weapon spells and the ability to use Charisma for weapon attacks. A cursed-blade Patron "
                "for a Warlock who wants to fight in melee."
            ),
        ),
        WarlockSubclass2014.THE_GENIE: _legacy_2014(
            "The Genie",
            "the_genie",
            summary=(
                "Genie's Vessel is a magic item that grants proficiency bonuses and reaction-based AC boosts, plus "
                "you can cast spells from inside it and eventually plane-shift. A djinn-themed Patron centered around "
                "a magical vessel-sanctuary."
            ),
        ),
        WarlockSubclass2014.THE_UNDYING: _legacy_2014(
            "The Undying",
            "undying",
            summary=(
                "Form of Dread manifests a frightening aura granting you resistance and fear effects, plus Undying "
                "Nature prevents you from aging and lets you regain HP if you finish a short rest. A lichdom/immortality "
                "Patron that trades resources for extreme durability."
            ),
        ),
    },
    CharacterClass.WIZARD: {
        WizardSubclass.ABJURER: _text_2024(
            "Abjurer",
            "abjurer",
            summary=(
                "The defensive School: Arcane Ward is a temporary-HP-style shield that recharges whenever "
                "you cast an Abjuration spell, letting you tank hits by keeping your ward topped up. Best "
                "for a Wizard who wants to stand closer to the front line."
            ),
        ),
        WizardSubclass.BLADESINGER: _text_2024(
            "Bladesinger",
            "bladesinger",
            summary=(
                "A melee-caster School: Bladesong grants bonus AC, speed, and Acrobatics while lightly "
                "armed and armored, letting you cast spells and fight in melee at the same time without "
                "penalty. The Wizard subclass built to skip the 'stay at range' assumption entirely."
            ),
        ),
        WizardSubclass.CONJURER: _text_2024(
            "Conjurer",
            "conjurer",
            summary=(
                "The teleport-and-summon School: Benign Transposition is a bonus-action teleport or "
                "ally swap, summoned creatures get temporary HP and resistances, and later damage can't "
                "break Concentration on Conjuration spells. Built for summoners who reposition freely."
            ),
        ),
        WizardSubclass.DIVINER: _text_2024(
            "Diviner",
            "diviner",
            summary=(
                "The battlefield-prediction School: Portent lets you replace any attack roll, save, or "
                "check — yours or an enemy's — with a pre-rolled die a couple of times per rest, turning "
                "bad luck into good on demand."
            ),
        ),
        WizardSubclass.ENCHANTER: _text_2024(
            "Enchanter",
            "enchanter",
            summary=(
                "The charm School: a boosted social skill, Hypnotic Presence to stun-charm a nearby "
                "creature, extra targets for Enchantment spells, and a reaction that redirects an attack "
                "that hits you. Strong for control and face characters."
            ),
        ),
        WizardSubclass.EVOKER: _text_2024(
            "Evoker",
            "evoker",
            summary=(
                "The blaster School: Sculpt Spells lets you carve allies out of your own damaging spell's "
                "area, and Overchannel lets you cast an evocation spell at maximum damage (at a personal "
                "HP cost on repeated use). Built for a Wizard who wants to safely drop AoE damage into "
                "mixed fights."
            ),
        ),
        WizardSubclass.ILLUSIONIST: _text_2024(
            "Illusionist",
            "illusionist",
            summary=(
                "The trickery School: Improved Minor Illusion adds sound and image together, and later "
                "features let you alter illusions after casting or even make part of one briefly real. "
                "Built for control and misdirection rather than direct damage."
            ),
        ),
        WizardSubclass.NECROMANCER: _text_2024(
            "Necromancer",
            "necromancer",
            summary=(
                "The undead-master School: Necrotic resistance, an undead familiar, free Animate Dead "
                "with tougher, harder-hitting thralls, and later a reaction that drains a minion to heal "
                "you. Built for a Wizard who fights alongside a growing undead retinue."
            ),
        ),
        WizardSubclass.TRANSMUTER: _text_2024(
            "Transmuter",
            "transmuter",
            summary=(
                "The transformation School: a Transmuter's Stone grants its bearer Constitution save "
                "proficiency plus a chosen benefit (darkvision, speed, or resistance), Alter Self and "
                "later Polymorph are free once per rest with extra benefits, and buff-style Transmutation "
                "spells can be upcast for free. Broad support and utility."
            ),
        ),
        WizardSubclass2014.CHRONURGY: _legacy_2014(
            "Chronurgy Magic",
            "chronurgy",
            summary=(
                "Arcane Abeyance lets you store spells to cast later with Delayed spell effects, and Convergent "
                "Future grants advantage on a roll (once per short rest). A time-manipulation Tradition for a Wizard "
                "who bends causality."
            ),
        ),
        WizardSubclass2014.GRAVITURGY: _legacy_2014(
            "Graviturgy Magic",
            "graviturgy",
            summary=(
                "Gravity Well lets you pull/push creatures short distances after casting a spell, and you can "
                "calculate precise gravitational effects (damage, fall height). A gravity-manipulation Tradition "
                "for force-and-fall themed spellcasting."
            ),
        ),
        WizardSubclass2014.ORDER_OF_SCRIBES: _legacy_2014(
            "Order of Scribes",
            "order_of_scribes",
            summary=(
                "Awakened Spellbook is your spellbook familiar, giving it AC and HP, plus Manifest Mind lets the "
                "book scribe spells you learn and grant you temp HP. A scholarly Tradition that treats your spellbook "
                "as a semi-autonomous companion."
            ),
        ),
    },
}

# Subclasses in the catalog that get no handout section, with the reason.
LEFT_OUT: dict[CharacterClass, dict[Subclass, str]] = {
    CharacterClass.MONK: {
        MonkSubclass2014.ASTRAL_SELF: "reprinted as Warrior of the Mystic Arts (2024)",
    },
}


# ===========================================================================
# Flavor-text parsing
# ===========================================================================


def _nonempty_paragraphs(lines: list[str]) -> list[str]:
    return [line.strip() for line in lines if line.strip()]


def parse_class_flavor(text_file: str) -> list[str]:
    path = CLASS_TEXT_DIR / text_file
    lines = path.read_text(encoding="utf-8").splitlines()

    source_idx = next((i for i, l in enumerate(lines) if l.startswith("Source:")), -1)
    start = source_idx + 1 if source_idx >= 0 else 0

    end = len(lines)
    for i in range(start, len(lines)):
        if re.match(r"^Core\s+.+\s+Traits\s*$", lines[i].strip()):
            end = i
            break

    return _nonempty_paragraphs(lines[start:end])


def parse_subclass_flavor(info: SubclassText) -> list[str]:
    path = info.text_dir / f"{info.text_stem}.txt"
    lines = path.read_text(encoding="utf-8").splitlines()

    if info.flavor_edition == "2024":
        source_idx = next(
            (i for i, l in enumerate(lines) if l.startswith("Source")), -1
        )
        start = source_idx + 1 if source_idx >= 0 else 0
        end = len(lines)
        for i in range(start, len(lines)):
            if re.match(r"^Level\s+\d+:", lines[i].strip()):
                end = i
                break
        return _nonempty_paragraphs(lines[start:end])
    else:
        end = len(lines)
        for i, l in enumerate(lines):
            if re.match(r"^Sources?:", l.strip()):
                end = i
                break
        return _nonempty_paragraphs(lines[:end])


# ===========================================================================
# Feature extraction (imports the real Feature classes so text never drifts
# from the actual character-sheet code)
# ===========================================================================


def make_dummy_stat_block(
    character_class: CharacterClass,
    spell_ability: Optional[Ability],
    level: int = 20,
) -> Character:
    """A level-`level` character of `character_class` to render feature cards
    against (their numbers: save DCs, uses)."""
    sources = CharacterSources(
        class_levels=ClassLevels(
            base_class=character_class,
            level_per_class={character_class: level},
            class_by_character_level={
                lvl: character_class for lvl in range(1, level + 1)
            },
        ),
        base_abilities=AbilityScores(16, 14, 14, 14, 14, 12),
        base_speed=30,
        spell_casting_ability=spell_ability,
        fixed_spell_slots={1: 4, 2: 3, 3: 3, 4: 3, 5: 3, 6: 2, 7: 2, 8: 1, 9: 1},
    )
    return Character(sources)


# Features whose card would show the default build's picks rather than the
# rule (Wild Shape's known forms are the player's Beasts) get a hand-written
# card.
MANUAL_FEATURE_HTML: dict[type[Feature], str] = {
    druid_features.WildShape: (
        "<div class='feature-card'><div class='feature-header'>"
        "<span class='feature-name'>Wild Shape</span>"
        "<span class='feature-origin'>Druid Level 2</span></div><div class='feature-body'>"
        "<p>As a Bonus Action, you can magically assume the shape of a Beast you know (your Druid "
        "level caps the Beast's Challenge Rating and whether it can fly or swim — see the Wild Shape "
        "table in the rulebook). While shape-shifted you use the Beast's game statistics except mental "
        "ability scores, personality, and Intelligence/Wisdom/Charisma-based skills, which stay your "
        "own; the transformation lasts until you choose to end it, drop to 0 Hit Points in Beast form, "
        "or use this feature again.</p>"
        "<p>You can use this feature twice, gaining a third use at level 6 and a fourth at level 17. "
        "You regain one expended use per Short Rest and all uses on a Long Rest.</p>"
        "</div></div>\n"
    ),
}


# Granted features a handout doesn't show: the two every class's builder
# grants at level 1 besides its levels, and the epic boon level 19 picks (a
# feat, which the level grants as a class feature: DI-198).
_NOT_SHOWN: tuple[type[Feature], ...] = (
    SpellSlots,
    MulticlassProficiencies,
    EpicBoon,
)

# The class picks from a list whose every option a handout shows, with the
# class or subclass that offers them. Feats, weapons and fighting styles are
# picked from lists that aren't the class's own.
_OPTION_LISTS: tuple[type[Feature], ...] = (Maneuver, ArcaneShotOption)

# A base class CHOICES offers as an option of its own (DI-196).
_NOT_OPTIONS: tuple[type[Feature], ...] = (ManeuverWithSavingThrow,)


@dataclass(frozen=True)
class HandoutFeature:
    """A feature shown on a handout, and the class level it comes at."""

    level: int
    feature: Feature


def handout_features(
    entry: ClassEntry | SubclassEntry, build: DefaultBuild
) -> list[HandoutFeature]:
    """What `entry` grants in `build` (its default build), each feature once
    at the level it's first granted, plus what its picks grant when made
    another way: every option of a list in _OPTION_LISTS and the other
    member of each pick in CHOSEN. Sorted by level."""
    features: dict[type[Feature], HandoutFeature] = {}
    for grant in build.feature_grants():
        if not isinstance(grant.feature, _NOT_SHOWN):
            features.setdefault(
                type(grant.feature), HandoutFeature(grant.stamp.level, grant.feature)
            )

    defaults = DefaultChoices(
        CHOICES,
        preferred_skills=CLASS_SKILL_CHOICES[entry.character_class][0],
    )
    for level, level_class in sorted(entry.levels.items()):
        for option in _list_options(level_class):
            features.setdefault(
                option, HandoutFeature(level, defaults.make(option, level))
            )
        for chosen, pick in CHOSEN.items():
            if pick.level_class is level_class:
                feature = _granted_by_other_pick(
                    chosen, pick, level, defaults, build.sources.spell_casting_ability
                )
                features.setdefault(chosen, HandoutFeature(level, feature))
    return sorted(features.values(), key=lambda handout: handout.level)


def _list_options(level_class: type[LevelFeatures]) -> list[type]:
    """The options of each list in _OPTION_LISTS that `level_class` picks
    from, but _NOT_OPTIONS."""
    options: list[type] = []
    for annotation in typing.get_type_hints(level_class).values():
        if annotation in _OPTION_LISTS:
            options.extend(
                option for option in CHOICES[annotation] if option not in _NOT_OPTIONS
            )
    return options


def _granted_by_other_pick(
    chosen: type[Feature],
    pick: Pick,
    level: int,
    defaults: DefaultChoices,
    spell_ability: Optional[Ability],
) -> Feature:
    """The `chosen` feature, as `pick`'s level grants it when the pick is
    made the other way."""
    level_features = attr.evolve(
        defaults.make(pick.level_class, level),
        **{pick.field: defaults.make(pick.choice, level)},
    )
    sources = CharacterSources(spell_casting_ability=spell_ability)
    level_features.add_features(Grants(sources, level, pick.level_class.__name__))
    return next(
        grant.feature
        for grant in sources.feature_grants
        if type(grant.feature) is chosen
    )


def feature_cards(entry: ClassEntry | SubclassEntry) -> str:
    """The feature cards of `entry`'s handout section, by level."""
    build = build_with_defaults(entry, CHOICES)
    stat_block = make_dummy_stat_block(
        entry.character_class, build.sources.spell_casting_ability
    )
    cards = []
    for handout in handout_features(entry, build):
        manual_html = MANUAL_FEATURE_HTML.get(type(handout.feature))
        if manual_html is None:
            cards.append(render_feature_card(handout.feature, stat_block))
        else:
            cards.append(manual_html)
    return "\n".join(cards)


def render_feature_card(feature: Feature, stat_block: Character) -> str:
    try:
        buf = io.StringIO()
        write_feature_card(feature, stat_block, buf)
        card_html = buf.getvalue()
        if card_html:
            return card_html
    except Exception as exc:
        print(f"    [render-fail] {feature.name}: {exc}")

    return (
        "<div class='feature-card'><div class='feature-header'>"
        f"<span class='feature-name'>{feature.name}</span>"
        f"<span class='feature-origin'>{feature.origin or ''}</span>"
        "</div><div class='feature-body'><p><em>Could not render automatically — "
        "see the full rulebook entry.</em></p></div></div>\n"
    )


# ===========================================================================
# HTML page assembly
# ===========================================================================

PAGE_CSS = """
        .page-nav { margin-bottom: 1rem; }
        .page-nav a { color: #6a4a20; text-decoration: none; font-size: 0.9rem; }
        .page-nav a:hover { text-decoration: underline; }

        .class-flavor p { font-style: italic; color: var(--muted-color); }

        .mechanical-summary {
            background: #f4ede0;
            border-left: 4px solid #9a7040;
            border-radius: 0 4px 4px 0;
            padding: 0.7rem 1rem;
            margin: 0.8rem 0 1.2rem 0;
        }
        .mechanical-summary-label {
            display: block;
            font-size: 0.75rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #6a4a20;
            margin-bottom: 0.3rem;
        }
        .subclass-mechanical-summary {
            font-size: 0.92rem;
            padding: 0.5rem 0.8rem;
            margin: 0.5rem 0 1rem 0;
        }

        .subclass-section {
            border-top: 3px double #9a7040;
            margin-top: 2rem;
            padding-top: 1rem;
        }
        .subclass-flavor-note {
            font-size: 0.78rem;
            color: var(--muted-color);
            font-style: italic;
        }

        .toc { columns: 2; margin: 1rem 0; }
        .toc a { color: #4a3020; }

        .edition-badge {
            display: inline-block;
            font-size: 0.65rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            padding: 0.2rem 0.4rem;
            border-radius: 3px;
            margin-left: 0.5rem;
            vertical-align: middle;
        }
        .edition-2024 {
            background: #e8d4b8;
            color: #6a4a20;
            border: 1px solid #9a7040;
        }
        .edition-2014 {
            background: #d4c5b9;
            color: #5a3a10;
            border: 1px solid #8a6030;
        }

        h1, h2, h3 { color: #4a3020; }
        h2 { border-bottom: 1px solid #b89060; padding-bottom: 0.2rem; }
"""


def _page_shell(title: str, body: str) -> str:
    style = html.render_style_block(
        html.BASE_CHARACTER_SHEET_CSS, FEATURE_CARD_CSS, PAGE_CSS
    )
    return (
        "<!doctype html>\n<html lang='en'>\n<head>\n<meta charset='utf-8'/>\n"
        f"<title>{title}</title>\n{style}\n</head>\n<body>\n<div>\n{body}\n</div>\n</body>\n</html>\n"
    )


def _flavor_html(paragraphs: list[str]) -> str:
    return (
        "\n".join(f"<p>{p}</p>" for p in paragraphs)
        or "<p><em>No flavor text on file.</em></p>"
    )


def _anchor(display_name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", display_name.lower()).strip("-")


def _edition_badge(text: SubclassText) -> str:
    edition = "2014" if text.is_legacy_2014 else "2024"
    return f"<span class='edition-badge edition-{edition}'>{edition}</span>"


def handout_subclasses(
    character_class: CharacterClass,
) -> list[tuple[SubclassEntry, SubclassText]]:
    """`character_class`'s subclasses in catalog order, each with its handout
    text; those in LEFT_OUT are skipped."""
    texts = SUBCLASS_TEXTS.get(character_class, {})
    left_out = LEFT_OUT.get(character_class, {})
    subclasses = []
    for entry in subclasses_of(character_class):
        if entry.subclass in left_out:
            continue
        if entry.subclass not in texts:
            raise LookupError(
                f"{entry.subclass!r} has no handout text: add it to "
                "SUBCLASS_TEXTS, or to LEFT_OUT with the reason"
            )
        subclasses.append((entry, texts[entry.subclass]))
    return subclasses


def _toc_item(text: SubclassText) -> str:
    return (
        f"<li><a href='#{_anchor(text.display_name)}'>{text.display_name} "
        f"{_edition_badge(text)}</a></li>"
    )


def subclass_section(entry: SubclassEntry, text: SubclassText) -> str:
    """A subclass's section of its class's handout: flavor, summary and
    feature cards."""
    edition_note = ""
    if text.flavor_edition == "2014" and not text.is_legacy_2014:
        edition_note = (
            "<p class='subclass-flavor-note'>(Flavor text from the 2014 sourcebook — "
            "no 2024-specific write-up exists yet; the features below are the 2024-rules "
            "mechanics.)</p>\n"
        )

    summary_html = (
        "<div class='mechanical-summary subclass-mechanical-summary'>"
        "<span class='mechanical-summary-label'>How it plays, mechanically</span>"
        f"{text.summary}</div>\n"
    )

    return (
        f"<div class='subclass-section' id='{_anchor(text.display_name)}'>\n"
        f"<h3>{text.display_name} {_edition_badge(text)}</h3>\n"
        f"{edition_note}"
        f"<div class='class-flavor'>{_flavor_html(parse_subclass_flavor(text))}</div>\n"
        f"{summary_html}"
        f"{feature_cards(entry)}\n"
        "</div>\n"
    )


def build_class_page(entry: ClassEntry) -> str:
    name = entry.character_class.value
    print(f"  building {name}...")
    flavor = parse_class_flavor(CLASS_TEXT_FILES[entry.character_class])
    summary = CLASS_SUMMARIES[entry.character_class]

    subclasses = handout_subclasses(entry.character_class)
    current = [(sub, text) for sub, text in subclasses if not text.is_legacy_2014]
    legacy = [(sub, text) for sub, text in subclasses if text.is_legacy_2014]

    legacy_section = ""
    if legacy:
        legacy_section = (
            f"\n<h2>Legacy Subclasses (2014 Rules)</h2>\n"
            f"<p>These come from the original 2014 ruleset and were not carried forward into the 2024 "
            f"rulebook's subclass lineup above.</p>\n"
            f"<ul class='toc'>{''.join(_toc_item(text) for _, text in legacy)}</ul>\n"
            f"{''.join(subclass_section(sub, text) for sub, text in legacy)}\n"
        )

    body = (
        f"<div class='page-nav'><a href='index.html'>← All Classes</a></div>\n"
        f"<h1>{name}</h1>\n"
        f"<div class='class-flavor'>{_flavor_html(flavor)}</div>\n"
        "<div class='mechanical-summary'>"
        "<span class='mechanical-summary-label'>How it plays, mechanically</span>"
        f"{summary}</div>\n"
        f"<h2>{name} Class Features</h2>\n"
        f"{feature_cards(entry)}\n"
        f"<h2>Subclasses</h2>\n"
        f"<ul class='toc'>{''.join(_toc_item(text) for _, text in current)}</ul>\n"
        f"{''.join(subclass_section(sub, text) for sub, text in current)}\n"
        f"{legacy_section}"
    )
    return _page_shell(f"{name} — Class Handout", body)


def build_index_page() -> str:
    items = []
    for entry in CLASSES:
        name = entry.character_class.value
        subclass_names = ", ".join(
            text.display_name
            for _, text in handout_subclasses(entry.character_class)
            if not text.is_legacy_2014
        )
        items.append(
            f"<li><a href='{name.lower()}.html'><strong>{name}</strong></a>"
            f"<br/><span class='subclass-flavor-note'>{subclass_names}</span></li>"
        )
    body = (
        "<h1>Class Handouts</h1>\n"
        "<p>Flavor text, full feature text, and a mechanical summary for every class and its "
        "2024-rules subclasses. Click a class to read more.</p>\n"
        f"<ul class='toc'>{''.join(items)}</ul>\n"
    )
    return _page_shell("Class Handouts", body)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    print("Generating class handouts...")
    for entry in CLASSES:
        page_html = build_class_page(entry)
        out_path = OUTPUT_DIR / f"{entry.character_class.value.lower()}.html"
        out_path.write_text(page_html, encoding="utf-8")

    (OUTPUT_DIR / "index.html").write_text(build_index_page(), encoding="utf-8")
    print(f"Done. Open {OUTPUT_DIR / 'index.html'}")


if __name__ == "__main__":
    main()
