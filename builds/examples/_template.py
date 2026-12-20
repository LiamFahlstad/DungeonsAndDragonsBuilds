"""
D&D 5e Character Build Template

This template demonstrates how to create a new character build. To create your own:
1. Copy this file to a new build file (e.g., "MyCustomBard.py")
2. Replace the placeholder sections (marked with TODO) with your choices
3. Update the class name at the bottom
4. Add your build to run_character_creator.py's BuildSelector.builds() dict
5. Run: python run_character_creator.py  (or test just your build with the command in the README)

Key sections:
- Imports: Find valid options in the paths noted below
- get_starter_class_builder(): Configure your main class, abilities, skills, spells/features, equipment
- CharacterBuilder subclass: Name your character and set the species
"""

# ============================================================================
# STEP 1: IMPORTS - Find valid options in the paths below, then import them
# ============================================================================

from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder

# TODO: Replace 'Fighter' with your class name. Available classes:
#   - character_content/classes/base_classes/fighter_base.py → FighterLevel1, FighterLevel2, ...
#   - character_content/classes/base_classes/cleric_base.py → ClericLevel1, ClericLevel2, ...
#   - character_content/classes/base_classes/wizard_base.py → WizardLevel1, WizardLevel2, ...
#   - character_content/classes/base_classes/ has files for all 13 classes: Artificer, Barbarian,
#     Bard, Cleric, Druid, Fighter, Monk, Paladin, Ranger, Rogue, Sorcerer, Warlock, Wizard
# Import the level classes for YOUR starter class:
from character_content.classes.base_classes.fighter_base import (
    FighterLevel1,
    FighterLevel2,
    FighterLevel3,
    FighterLevel4,
)

# TODO: Replace 'FighterChampion' with your subclass. Available subclasses per class:
#   Fighter: character_content/classes/subclasses_2024/fighter_champion.py, fighter_battle_master.py
#   Cleric: character_content/classes/subclasses_2024/cleric_knowledge.py, cleric_light.py, etc.
#   Wizard: character_content/classes/subclasses_2024/wizard_bladesinger.py, wizard_diviner.py, etc.
#   See character_content/classes/subclasses_2024/ (or SubClasses2014/) for all available subclasses
# Import your subclass:
from character_content.classes.subclasses_2024.fighter_champion import (
    FighterChampionCustomStarterClassArgs,
    FighterChampionLevel3,
)
from core.definitions import Ability, Skill
from character_content.features.character_feats import (
    backgrounds,
    general_feats,
    origin_feats,
)
from character_content.features.combat_features import fighting_styles
from character_content.items import armor, weapons

# TODO: Replace 'Dwarf' with your desired species. Available species:
#   character_content/species/ has: Human, Elf, Dwarf, Halfling, Tiefling, Dragonborn,
#   Gnome, Orc, Aasimar, Changeling, Dhampir, Goliath, Hexblood, Kalashtar, Khoravar,
#   Lupin, Reborn, Shifter, Warforged, and from World of Warcraft: Dracthyr, Draenei,
#   DwarfWarcraft, Earthen, ElfWarcraft, Forsaken, GnomeWarcraft (also Mechagnome),
#   Goblin, Haranir, HumanWarcraft, OrcWarcraft, Pandaren, Tauren, Troll, Vulpera, Worgen
from character_content.species import dwarf
from model.ability_scores import StandardArrayAbilityScores

# Your class's skill choices are a plain list of Skill members (see `skills=`
# below) - character_content/features/class_features/class_proficiencies.py's
# CLASS_SKILL_CHOICES table has the allowed pool and how many you pick for
# each class.

# TODO: If your class uses spells (Cleric, Wizard, Bard, Druid, etc.), import the
# spell classes and pass each pick as its class (cantrip_1=Spells.FireBolt):
#   from character_content.spells import spell_classes as Spells
# Each spell field says which list its pick must come from (spell_1 on
# WizardLevel1 is a level 1 Wizard spell); a wrong pick fails as the build is made.
# For Fighter, Monk, Barbarian, Rogue (non-spellcasters), you don't need this


# ============================================================================
# STEP 2: FUNCTION get_starter_class_builder()
# This function builds your main (starter) class configuration.
# ============================================================================


def get_starter_class_builder():
    """
    Configure your character's main class.

    StarterClassBuilder parameters:
    - non_generic_arguments: Class-specific setup (subclass choice, mandatory parameters)
    - base_class_level: Your character level (1-20)
    - abilities: Ability scores using standard array (15,14,13,12,10,8)
    - background_ability_bonuses: Ability score increases from background (+2 to one, +1 to another)
    - background_skill_proficiencies: Two bonus skill proficiencies from background
    - add_default_equipment: True = get default class gear, False = customize with armor/weapons
    - origin_feat: One feat at level 1 from OriginFeats.* (found in character_content/features/character_feats/origin_feats.py)
    - armor: List of armor pieces (character_content/items/armor/)
    - weapons: List of weapons (character_content/items/weapons/)
    - base_class_level_features: Per-level features and spells (see below)
    """

    return StarterClassBuilder(
        # =====================================================================
        # non_generic_arguments: Subclass-specific configuration
        # =====================================================================
        # This varies by subclass. Check character_content/classes/subclasses_2024/YourSubclass.py
        # for a "CustomStarterClassArgs" class to see what's required.
        # Example: FighterChampion requires skills, Fighter BattleMaster would need maneuvers, etc.
        non_generic_arguments=FighterChampionCustomStarterClassArgs(
            skills=[
                Skill.ACROBATICS,
                Skill.ANIMAL_HANDLING,
            ],
        ),
        # =====================================================================
        # base_class_level: Character level (1-20)
        # =====================================================================
        # This determines how many level features you need to define below
        # TODO: Set your desired level (1-20)
        base_class_level=4,
        # =====================================================================
        # abilities: Standard array (15, 14, 13, 12, 10, 8) distributed
        # =====================================================================
        # TODO: Distribute these 6 values among your 6 abilities based on your build
        # Example strategy for Fighter: STR=15 (primary), CON=13+ (survivability),
        # DEX/WIS for AC/initiative, CHA/INT lower priority
        abilities=StandardArrayAbilityScores(
            strength=15,  # TODO: Change to fit your character
            dexterity=14,
            constitution=13,
            intelligence=8,
            wisdom=12,
            charisma=10,
        ),
        # =====================================================================
        # background_ability_bonuses: +2 to one ability, +1 to another
        # =====================================================================
        # TODO: Choose which abilities to boost (see Backgrounds.FreeBackgroundAbilityBonus)
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.DEXTERITY, 1),
                (Ability.STRENGTH, 2),
            ]
        ),
        # =====================================================================
        # background_skill_proficiencies: Two additional skill proficiencies
        # =====================================================================
        # TODO: Choose 2 skills not already proficient from Skill enum
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.INTIMIDATION,
                Skill.ATHLETICS,
            ]
        ),
        # =====================================================================
        # add_default_equipment: True = auto-equip class defaults, False = manually set below
        # =====================================================================
        # Set to True for quick builds, False to customize armor/weapons
        add_default_equipment=False,
        # =====================================================================
        # origin_feat: One feat from background/origin
        # =====================================================================
        # TODO: Choose from character_content/features/character_feats/origin_feats.py
        # Examples: Tough(), Alert(), GiftedLeaner(), etc.
        origin_feat=origin_feats.SavageAttacker(),
        # =====================================================================
        # armor: Your equipped armor pieces
        # =====================================================================
        # TODO: Choose armor from character_content/items/armor/
        # Examples: LeatherArmor(), ChainMailArmor(), PlateArmor(), etc.
        armor=[
            armor.LeatherArmor(),
        ],
        # =====================================================================
        # weapons: Weapons you carry
        # =====================================================================
        # TODO: Choose weapons from character_content/items/weapons/
        # Proficiency is worked out automatically from your class/subclass/feats
        # Set player_has_mastery=True if you have weapon mastery (Fighter-specific)
        weapons=[
            weapons.Shortsword(),
            weapons.Scimitar(),
            weapons.Longbow(),
        ],
        # =====================================================================
        # base_class_level_features: Per-level class and subclass features
        # =====================================================================
        # This is the core of your character: spells, maneuvers, abilities per level
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            # ----- base_class_features_by_level: Main class features -----
            # Define features for levels 1 through base_class_level
            # TODO: Add a level entry for each level from 1 to base_class_level
            # For each level, construct YourClassLevel#(parameters as required by that level)
            # Check character_content/classes/base_classes/YourClassBase.py to see what parameters
            # each level class requires.
            base_class_features_by_level={
                1: FighterLevel1(
                    # Level 1 Fighter requires: weapon_mastery_1, _2, _3, fighting_style
                    # See character_content/classes/base_classes/fighter_base.py for details
                    weapon_mastery_1=weapons.Shortsword(),
                    weapon_mastery_2=weapons.Scimitar(),
                    weapon_mastery_3=weapons.Longbow(),
                    fighting_style=fighting_styles.Archery(),
                ),
                2: FighterLevel2(),
                # Level 3 is usually where you pick a subclass (see subclass_features_by_level below)
                3: FighterLevel3(),
                4: FighterLevel4(
                    # Level 4 often has feat selection. If your class/level has GeneralFeats,
                    # import from character_content/features/character_feats/general_feats.py
                    weapon_mastery=weapons.Handaxe(),
                    general_feat=general_feats.MountedCombatant(
                        character_level=4,
                        ability=Ability.STRENGTH,
                    ),
                ),
                # TODO: Add levels 5-20 following the same pattern
                # If base_class_level=4, you only need levels 1-4 above
            },
            # ----- subclass_features_by_level: Subclass-specific features -----
            # These typically start at level 3 and continue at intervals (7, 10, 14, 17, 20)
            # TODO: For your subclass, check character_content/classes/subclasses_2024/YourSubclass.py
            # to see which levels have subclass features and what parameters they take
            subclass_features_by_level={
                3: FighterChampionLevel3(),
                # If you were at level 7+, you might add:
                # 7: FighterChampionLevel7(maneuver_1=..., maneuver_2=...),
            },
        ),
    )


# ============================================================================
# STEP 3: CHARACTER BUILDER SUBCLASS
# This creates your final character and sets name + species
# ============================================================================


class YourCharacterNameCharacterBuilder(CharacterBuilder):
    """
    Your character builder. Replace 'YourCharacterName' with a unique class name
    following the pattern: [BuildName]CharacterBuilder

    Example: Y2024FighterChampionOsricIronheartCharacterBuilder, MyCustomBardLoreCharacterBuilder, etc.
    """

    def __init__(self):
        super().__init__(
            # TODO: Set your character's name (appears in character sheet)
            name="My Custom Fighter",
            # Your main class builder (configured above)
            starter_class_builder=get_starter_class_builder(),
            # TODO: Replace Dwarf with your desired species
            # Import from character_content.species/[SpeciesName].py
            # Some species have parameters (e.g., Elf has elven_lineage and skill_proficiency)
            # Check the species file to see what's required
            species_builder=dwarf.DwarfSpeciesBuilder(),
            # OPTIONAL: multiclass_builders for multiclassing
            # If you want to multiclass, create additional class builders with
            # the MulticlassBuilder subclass for your secondary class.
            # Example: multiclass_builders=[get_wizard_multiclass_builder()]
            # See builds/test_characters/multiclass_test.py for a full multiclass example
        )


# ============================================================================
# HOW TO RUN YOUR BUILD
# ============================================================================
# Option 1: Add to run_character_creator.py
#   1. Import your builder in run_character_creator.py:
#      from builds.characters.MyBuild import YourCharacterNameCharacterBuilder
#   2. Add the class (not an instance) to the BuildSelector.builds() dict:
#      "MyBuild": YourCharacterNameCharacterBuilder,
#   3. Run: python run_character_creator.py
#
# Option 2: Test just your build
#   Run: python -c "
#   import core.definitions as Definitions
#   from builds.examples._template import YourCharacterNameCharacterBuilder
#   from presentation.character_sheet_writers import HtmlCharacterSheetWriter
#   HtmlCharacterSheetWriter().write_character_sheet(
#       YourCharacterNameCharacterBuilder().build(),
#       skill_config=Definitions.SkillConfig.DEFAULT
#   )
#   "
#
# ============================================================================
# HELPFUL REFERENCES
# ============================================================================
# Definitions: definitions.py - CharacterClass, Ability, Skill, and class enums
# Classes: character_content/classes/base_classes/
# Subclasses: character_content/classes/subclasses_2024/
# Species: character_content/species/
# Spells: character_content/spells/spell_classes/ (one class per spell), lists.py (the lists)
# Feats: character_content/features/character_feats/origin_feats.py, general_feats.py
# Equipment: character_content/items/armor/, character_content/items/weapons/
# Skills: character_content/features/class_features/class_proficiencies.py's
#   CLASS_SKILL_CHOICES table for each class's skill pool and pick count
# ============================================================================
