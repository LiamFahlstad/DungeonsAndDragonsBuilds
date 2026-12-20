"""Example build: Druid Circle of Wildfire (2014 rules). Demonstrates the subclass up through level 14."""

from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.druid_base import (
    PotentSpellcastingChoice,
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
)
from character_content.classes.subclasses_2014.druid_circle_of_wildfire import (
    DruidWildfireCustomStarterClassArgs,
    DruidWildfireLevel3,
    DruidWildfireLevel6,
    DruidWildfireLevel10,
    DruidWildfireLevel14,
)
from combat.monsters.cr_1.monsters import BrownBear, DireWolf, GiantSpider, Tiger
from rules.abilities import Ability, Skill
from character_content.features.character_feats import (
    backgrounds,
    general_feats,
    origin_feats,
)
from character_content.features.character_feats import (
    origin_feats as SpeciesOriginFeats,
)
from character_content.species import human
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.tool_proficiencies.proficiencies import HerbalismKit
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=DruidWildfireCustomStarterClassArgs(
            skills=[
                Skill.MEDICINE,
                Skill.NATURE,
            ],
        ),
        base_class_level=14,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=8,
            dexterity=13,
            constitution=14,
            intelligence=10,
            wisdom=15,
            charisma=12,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.WISDOM, 2),
                (Ability.CONSTITUTION, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.ARCANA,
                Skill.PERCEPTION,
            ]
        ),
        add_default_equipment=True,
        origin_feat=origin_feats.Tough(),
        armor=[],
        weapons=[],
        tool_proficiencies=[HerbalismKit()],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: DruidLevel1(
                    cantrip_1=Spells.Guidance,
                    cantrip_2=Spells.ProduceFlame,
                    spell_1=Spells.CureWounds,
                    spell_2=Spells.FaerieFire,
                    spell_3=Spells.Entangle,
                    spell_4=Spells.Goodberry,
                ),
                2: DruidLevel2(
                    spell=Spells.HealingWord,
                    known_forms=[BrownBear, DireWolf, GiantSpider, Tiger],
                ),
                3: DruidLevel3(
                    spell=Spells.FlamingSphere,
                ),
                4: DruidLevel4(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.WISDOM, 2),
                        ]
                    ),
                    cantrip=Spells.Shillelagh,
                    spell=Spells.HeatMetal,
                ),
                5: DruidLevel5(
                    spell_1=Spells.PlantGrowth,
                    spell_2=Spells.Revivify,
                ),
                6: DruidLevel6(
                    spell=Spells.CallLightning,
                ),
                7: DruidLevel7(
                    spell=Spells.LesserRestoration,
                    elemental_fury=PotentSpellcastingChoice(),
                ),
                8: DruidLevel8(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.CONSTITUTION, 2),
                        ]
                    ),
                    spell=Spells.FireShield,
                ),
                9: DruidLevel9(
                    spell_1=Spells.AuraOfVitality,
                    spell_2=Spells.ConjureAnimals,
                ),
                10: DruidLevel10(
                    cantrip=Spells.ControlFlames,
                    spell=Spells.Confusion,
                ),
                11: DruidLevel11(
                    spell=Spells.IceStorm,
                ),
                12: DruidLevel12(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.WISDOM, 1),
                            (Ability.DEXTERITY, 1),
                        ]
                    ),
                ),
                13: DruidLevel13(
                    spell=Spells.Divination,
                ),
                14: DruidLevel14(),
            },
            subclass_features_by_level={
                3: DruidWildfireLevel3(),
                6: DruidWildfireLevel6(),
                10: DruidWildfireLevel10(),
                14: DruidWildfireLevel14(),
            },
        ),
        replace_spells={},
    )


class Y2014DruidWildfireEmberAshgroveCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Ember Ashgrove",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                origin_feat=SpeciesOriginFeats.Skilled(
                    [Skill.ANIMAL_HANDLING, Skill.SURVIVAL, Skill.ACROBATICS]
                ),
                skill_proficiency=Skill.INSIGHT,
            ),
        )
