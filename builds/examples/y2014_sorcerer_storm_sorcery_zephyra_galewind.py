"""Example build: Sorcerer Storm Sorcery (2014 rules). Demonstrates storm-themed elemental spellcasting."""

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
from character_content.classes.subclasses_2014.sorcerer_storm_sorcery import (
    SorcererStormSorceryCustomStarterClassArgs,
    SorcererStormSorceryLevel3,
    SorcererStormSorceryLevel6,
    SorcererStormSorceryLevel14,
    SorcererStormSorceryLevel18,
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
        non_generic_arguments=SorcererStormSorceryCustomStarterClassArgs(
            skills=[
                Skill.ARCANA,
                Skill.DECEPTION,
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
                (Ability.DEXTERITY, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.PERSUASION,
                Skill.INSIGHT,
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
                    cantrip_1=Spells.ShockingGrasp,
                    cantrip_2=Spells.FireBolt,
                    cantrip_3=Spells.Light,
                    cantrip_4=Spells.Prestidigitation,
                    spell_1=Spells.Shield,
                    spell_2=Spells.Thunderwave,
                ),
                2: SorcererLevel2(
                    spell_1=Spells.FogCloud,
                    spell_2=Spells.ExpeditiousRetreat,
                ),
                3: SorcererLevel3(
                    spell_1=Spells.GustOfWind,
                    spell_2=Spells.DustDevil,
                ),
                4: SorcererLevel4(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [(Ability.CHARISMA, 2)]
                    ),
                    cantrip=Spells.MageHand,
                    spell=Spells.Blur,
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
                    spell=Spells.HoldMonster,
                ),
                14: SorcererLevel14(),
                15: SorcererLevel15(
                    spell=Spells.AnimateObjects,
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
                3: SorcererStormSorceryLevel3(),
                6: SorcererStormSorceryLevel6(),
                14: SorcererStormSorceryLevel14(),
                18: SorcererStormSorceryLevel18(),
            },
        ),
    )


class Y2014SorcererStormSorceryZephyraGalewindCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Zephyra Galewind",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.INTIMIDATION,
                origin_feat=origin_feats.Skilled(
                    [Skill.PERFORMANCE, Skill.ACROBATICS, Skill.ANIMAL_HANDLING]
                ),
            ),
        )
