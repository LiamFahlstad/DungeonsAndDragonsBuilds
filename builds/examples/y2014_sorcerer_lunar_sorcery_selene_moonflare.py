"""Example build: Sorcerer Lunar Sorcery (2014 rules). Demonstrates a moon-touched sorcerer with cleric/wizard spell access."""

from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.sorcerer_base import (
    SorcererLevel1,
    SorcererLevel2,
    SorcererLevel3,
    SorcererLevel4,
    SorcererLevel5,
    SorcererLevel6,
    SorcererLevel7,
    SorcererLevel8,
    SorcererLevel9,
    SorcererLevel10,
    SorcererLevel11,
    SorcererLevel12,
    SorcererLevel13,
    SorcererLevel14,
    SorcererLevel15,
    SorcererLevel16,
    SorcererLevel17,
    SorcererLevel18,
)
from character_content.classes.subclasses_2014.sorcerer_lunar_sorcery import (
    SorcererLunarSorceryCustomStarterClassArgs,
    SorcererLunarSorceryLevel3,
    SorcererLunarSorceryLevel5,
    SorcererLunarSorceryLevel6,
    SorcererLunarSorceryLevel7,
    SorcererLunarSorceryLevel9,
    SorcererLunarSorceryLevel14,
    SorcererLunarSorceryLevel18,
)
from rules.abilities import Ability, Skill
from character_content.features.character_feats import (
    backgrounds,
    general_feats,
    origin_feats,
)
from character_content.items import weapons
from character_content.species import human
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=SorcererLunarSorceryCustomStarterClassArgs(
            skills=[
                Skill.RELIGION,
                Skill.INSIGHT,
            ],
        ),
        base_class_level=18,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=8,
            dexterity=13,
            constitution=14,
            intelligence=10,
            wisdom=12,
            charisma=15,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.CHARISMA, 2),
                (Ability.WISDOM, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.PERSUASION,
                Skill.DECEPTION,
            ]
        ),
        add_default_equipment=False,
        origin_feat=origin_feats.Lucky(),
        weapons=[
            weapons.Dagger(),
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: SorcererLevel1(
                    cantrip_1=Spells.FireBolt,
                    cantrip_2=Spells.Light,
                    cantrip_3=Spells.Prestidigitation,
                    cantrip_4=Spells.MageHand,
                    spell_1=Spells.MagicMissile,
                    spell_2=Spells.FalseLife,
                ),
                2: SorcererLevel2(
                    spell_1=Spells.FogCloud,
                    spell_2=Spells.ExpeditiousRetreat,
                ),
                3: SorcererLevel3(
                    spell_1=Spells.AganazzarsScorcher,
                    spell_2=Spells.Blur,
                ),
                4: SorcererLevel4(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [(Ability.CHARISMA, 2)]
                    ),
                    cantrip=Spells.ShockingGrasp,
                    spell=Spells.DustDevil,
                ),
                5: SorcererLevel5(
                    spell_1=Spells.Counterspell,
                    spell_2=Spells.LightningBolt,
                ),
                6: SorcererLevel6(
                    spell=Spells.Blink,
                ),
                7: SorcererLevel7(
                    spell=Spells.GreaterInvisibility,
                ),
                8: SorcererLevel8(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [(Ability.CHARISMA, 2)]
                    ),
                    spell=Spells.DimensionDoor,
                ),
                9: SorcererLevel9(
                    spell_1=Spells.ConeOfCold,
                    spell_2=Spells.ControlWinds,
                ),
                10: SorcererLevel10(
                    cantrip=Spells.Thunderclap,
                    spell=Spells.Cloudkill,
                ),
                11: SorcererLevel11(
                    spell=Spells.Telekinesis,
                ),
                12: SorcererLevel12(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [(Ability.WISDOM, 2)]
                    ),
                ),
                13: SorcererLevel13(
                    spell=Spells.AnimateObjects,
                ),
                14: SorcererLevel14(),
                15: SorcererLevel15(
                    spell=Spells.WallOfStone,
                ),
                16: SorcererLevel16(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [(Ability.CONSTITUTION, 2)]
                    ),
                ),
                17: SorcererLevel17(
                    spell=Spells.SummonDraconicSpirit,
                ),
                18: SorcererLevel18(
                    spell=Spells.TeleportationCircle,
                ),
            },
            subclass_features_by_level={
                3: SorcererLunarSorceryLevel3(),
                5: SorcererLunarSorceryLevel5(),
                6: SorcererLunarSorceryLevel6(),
                7: SorcererLunarSorceryLevel7(),
                9: SorcererLunarSorceryLevel9(),
                14: SorcererLunarSorceryLevel14(),
                18: SorcererLunarSorceryLevel18(),
            },
        ),
    )


class Y2014SorcererLunarSorcerySeleneMoonflareCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Selene Moonflare",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.INTIMIDATION,
                origin_feat=origin_feats.Skilled(
                    [Skill.PERFORMANCE, Skill.ANIMAL_HANDLING, Skill.MEDICINE]
                ),
            ),
        )
