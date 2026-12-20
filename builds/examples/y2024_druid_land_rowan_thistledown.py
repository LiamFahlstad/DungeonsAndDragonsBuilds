"""Example build: Druid Circle of the Land. A control/support caster starting in the
Tropical land (Web, Ray of Sickness) and switching to Arid at level 5+ (Fireball, Wall
of Stone) for offense and fire resistance."""

from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.druid_base import (
    PrimalStrikeChoice,
    DruidLevel1,
    DruidLevel2,
    DruidLevel3,
    DruidLevel4,
    DruidLevel5,
    DruidLevel6,
    DruidLevel7,
    DruidLevel8,
    DruidLevel9,
    DruidLevel10,
    DruidLevel11,
    DruidLevel12,
    DruidLevel13,
    DruidLevel14,
    DruidLevel15,
    DruidLevel16,
    DruidLevel17,
    DruidLevel18,
    DruidLevel19,
    DruidLevel20,
)
from character_content.classes.subclasses_2024.druid_land import (
    DruidLandCustomStarterClassArgs,
    DruidLandLevel3,
    DruidLandLevel5,
    DruidLandLevel6,
    DruidLandLevel7,
    DruidLandLevel9,
    DruidLandLevel10,
    DruidLandLevel14,
)
from combat.monsters.cr_0.monsters import (
    Deer,
    GiantBadger,
    GiantWolfSpider,
    Owl,
    Pteranodon,
    RidingHorse,
)
from combat.monsters.cr_1.monsters import GiantOctopus, GiantSpider
from rules.abilities import Ability, Skill
from rules.classes import DruidLandType
from character_content.features.character_feats import (
    backgrounds,
    epic_boon,
    general_feats,
    origin_feats,
)
from character_content.features.class_features.druid import druid_features
from character_content.items import armor
from character_content.items import items
from character_content.species import human
from engine.character.ability_scores import AbilityScores
from character_content.tool_proficiencies.proficiencies import HerbalismKit
from character_content.spells import spell_classes as Spells

# Circle land type is chosen independently at each subclass level (3, 5, 7, 9, 10).
# Tropical early for Web/battlefield control, then Arid from level 5 on for Fireball,
# Wall of Stone, and fire resistance (Nature's Ward).
_EARLY_LAND = DruidLandType.TROPICAL
_LATE_LAND = DruidLandType.ARID


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=DruidLandCustomStarterClassArgs(
            skills=[
                Skill.ARCANA,
                Skill.PERCEPTION,
            ],
        ),
        base_class_level=20,
        # Custom array (not standard array, since it repeats 8 three times):
        # base 8/15/15/8/15/8, background bonus below pushes WIS to 17 and CON to 16.
        abilities=AbilityScores(
            strength=8,
            dexterity=15,
            constitution=15,
            intelligence=8,
            wisdom=15,
            charisma=8,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.WISDOM, 2),
                (Ability.CONSTITUTION, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.INSIGHT,
                Skill.SURVIVAL,
            ]
        ),
        add_default_equipment=False,
        # Second origin feat slot: Magic Initiate (Wizard), tuned to Wisdom so it scales
        # with the Druid's primary casting stat, per the build's "Magic Initiate: Wizard
        # (Wisdom)" pick.
        origin_feat=origin_feats.MagicInitiateWizard(
            cantrip_1=Spells.BladeWard,
            cantrip_2=Spells.RayOfFrost,
            spell=Spells.Shield,
            spell_casting_ability=Ability.WISDOM,
        ),
        # Warden Primal Order (below) grants Medium armor proficiency; Chain Shirt is
        # the closest available Medium armor to Scale Mail/Half Plate in this codebase.
        armor=[
            armor.ChainShirtArmor(),
            armor.ShieldArmor(),
        ],
        weapons=[],
        items=[
            (items.BullseyeLantern(), 1),
            (items.FlasksOfOil(), 10),
            (items.Backpack(), 1),
            (items.Rope(), 1),
            (items.Caltrops(), 1),
            (items.BallBearings(), 1),
            (items.HealersKit(), 1),
        ],
        # Only one tool proficiency slot is modeled; Herbalism Kit is picked over
        # Tinker's Tools since it isn't implemented in this codebase and fits the
        # "craft healing potions" downtime priority.
        tool_proficiencies=[HerbalismKit()],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: DruidLevel1(
                    cantrip_1=Spells.Guidance,
                    cantrip_2=Spells.ThornWhip,
                    spell_1=Spells.Goodberry,
                    spell_2=Spells.HealingWord,
                    spell_3=Spells.Entangle,
                    spell_4=Spells.FogCloud,
                    primal_order=druid_features.PrimalOrderType.WARDEN,
                ),
                2: DruidLevel2(
                    spell=Spells.DetectMagic,
                    known_forms=[
                        Deer,
                        RidingHorse,
                        GiantWolfSpider,
                        GiantBadger,
                        GiantSpider,
                        Owl,
                        Pteranodon,
                        GiantOctopus,
                    ],
                ),
                3: DruidLevel3(
                    spell=Spells.SpikeGrowth,
                ),
                4: DruidLevel4(
                    general_feat=general_feats.WarCaster(
                        character_level=4,
                        ability=Ability.WISDOM,
                    ),
                    cantrip=Spells.ProduceFlame,
                    spell=Spells.Moonbeam,
                ),
                5: DruidLevel5(
                    spell_1=Spells.PlantGrowth,
                    spell_2=Spells.ConjureAnimals,
                ),
                6: DruidLevel6(
                    spell=Spells.Revivify,
                ),
                7: DruidLevel7(
                    spell=Spells.WallOfFire,
                    elemental_fury=PrimalStrikeChoice(),
                ),
                8: DruidLevel8(
                    general_feat=general_feats.MageSlayer(
                        character_level=8,
                        ability=Ability.DEXTERITY,
                    ),
                    spell=Spells.GiantInsect,
                ),
                9: DruidLevel9(
                    spell_1=Spells.DispelMagic,
                    spell_2=Spells.ConjureWoodlandBeings,
                ),
                10: DruidLevel10(
                    cantrip=Spells.StarryWisp,
                    spell=Spells.Polymorph,
                ),
                11: DruidLevel11(
                    spell=Spells.WaterBreathing,
                ),
                12: DruidLevel12(
                    # Resilient (CON): +1 CON (16 -> 17).
                    general_feat=general_feats.Resilient(
                        character_level=12,
                        ability=Ability.CONSTITUTION,
                    ),
                ),
                13: DruidLevel13(
                    spell=Spells.MirageArcane,
                ),
                14: DruidLevel14(),
                15: DruidLevel15(
                    spell=Spells.AntipathySympathy,
                ),
                16: DruidLevel16(
                    # +2 WIS (18 -> 20).
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.WISDOM, 2),
                        ]
                    ),
                ),
                17: DruidLevel17(
                    spell=Spells.Shapechange,
                ),
                18: DruidLevel18(
                    spell=Spells.Foresight,
                ),
                19: DruidLevel19(
                    # NOTE: "Boon of Recovery" isn't implemented in this codebase (only
                    # DummyEpicBoon exists as a placeholder), so the +1 CON at level 19
                    # from the source build isn't mechanically represented here.
                    epic_boon=epic_boon.DummyEpicBoon(),
                    spell=Spells.PassWithoutTrace,
                ),
                20: DruidLevel20(
                    spell=Spells.Scrying,
                ),
            },
            subclass_features_by_level={
                3: DruidLandLevel3(land_type=_EARLY_LAND),
                5: DruidLandLevel5(land_type=_LATE_LAND),
                6: DruidLandLevel6(),
                7: DruidLandLevel7(land_type=_LATE_LAND),
                9: DruidLandLevel9(land_type=_LATE_LAND),
                10: DruidLandLevel10(land_type=_LATE_LAND),
                14: DruidLandLevel14(),
            },
        ),
        replace_spells={},
    )


class Y2024DruidLandRowanThistledownCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Rowan Thistledown",
            starter_class_builder=get_starter_class_builder(),
            # NOTE: Human is hardcoded as Medium size in this codebase, so the source
            # build's "Human (Small)" pick isn't available; using standard Medium Human.
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.ACROBATICS,
                origin_feat=origin_feats.Alert(),
            ),
        )
