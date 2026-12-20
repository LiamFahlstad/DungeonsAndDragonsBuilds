"""Example build: Druid Circle of the Shepherd (2014 rules). Demonstrates the subclass up through level 14."""

from Builds.CharacterBuilder import CharacterBuilder
from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.ClassBuilder import StarterClassBuilder
from CharacterContent.Classes.BaseClasses.DruidBase import (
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
from CharacterContent.Classes.SubClasses2014.DruidCircleOfTheShepherd import (
    DruidShepherdCustomStarterClassArgs,
    DruidShepherdLevel3,
    DruidShepherdLevel6,
    DruidShepherdLevel10,
    DruidShepherdLevel14,
)
from Combat.Monsters.CR_1.monsters import BrownBear, DireWolf, GiantSpider, Tiger
from core.definitions import Ability, Skill
from CharacterContent.Features.CharacterFeats import (
    Backgrounds,
    GeneralFeats,
    OriginFeats,
)
from CharacterContent.Features.CharacterFeats import OriginFeats as SpeciesOriginFeats
from CharacterContent.Species import Human
from model.ability_scores import StandardArrayAbilityScores
from CharacterContent.ToolProficiencies.Proficiencies import HerbalismKit
from CharacterContent.Spells import SpellClasses as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=DruidShepherdCustomStarterClassArgs(
            skills=[
                Skill.ANIMAL_HANDLING,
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
        background_ability_bonuses=Backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.WISDOM, 2),
                (Ability.CONSTITUTION, 1),
            ]
        ),
        background_skill_proficiencies=Backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.SURVIVAL,
                Skill.PERCEPTION,
            ]
        ),
        add_default_equipment=True,
        origin_feat=OriginFeats.Tough(),
        armor=[],
        weapons=[],
        tool_proficiencies=[HerbalismKit()],
        base_class_level_features=ClassBuilder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: DruidLevel1(
                    cantrip_1=Spells.Guidance,
                    cantrip_2=Spells.Druidcraft,
                    spell_1=Spells.AnimalFriendship,
                    spell_2=Spells.CureWounds,
                    spell_3=Spells.Entangle,
                    spell_4=Spells.Goodberry,
                ),
                2: DruidLevel2(
                    spell=Spells.HealingWord,
                    known_forms=[BrownBear, DireWolf, GiantSpider, Tiger],
                ),
                3: DruidLevel3(
                    spell=Spells.AnimalMessenger,
                ),
                4: DruidLevel4(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        [
                            (Ability.WISDOM, 2),
                        ]
                    ),
                    cantrip=Spells.Shillelagh,
                    spell=Spells.Barkskin,
                ),
                5: DruidLevel5(
                    spell_1=Spells.ConjureAnimals,
                    spell_2=Spells.PlantGrowth,
                ),
                6: DruidLevel6(
                    spell=Spells.SpeakWithPlants,
                ),
                7: DruidLevel7(
                    spell=Spells.LesserRestoration,
                    elemental_fury=PotentSpellcastingChoice(),
                ),
                8: DruidLevel8(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        [
                            (Ability.CONSTITUTION, 2),
                        ]
                    ),
                    spell=Spells.FreedomOfMovement,
                ),
                9: DruidLevel9(
                    spell_1=Spells.CallLightning,
                    spell_2=Spells.DispelMagic,
                ),
                10: DruidLevel10(
                    cantrip=Spells.ProduceFlame,
                    spell=Spells.ConjureWoodlandBeings,
                ),
                11: DruidLevel11(
                    spell=Spells.CharmMonster,
                ),
                12: DruidLevel12(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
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
                3: DruidShepherdLevel3(),
                6: DruidShepherdLevel6(),
                10: DruidShepherdLevel10(),
                14: DruidShepherdLevel14(),
            },
        ),
        replace_spells={},
    )


class Y2014DruidShepherdMeridianFlockwardCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Meridian Flockward",
            starter_class_builder=get_starter_class_builder(),
            species_builder=Human.HumanSpeciesBuilder(
                origin_feat=SpeciesOriginFeats.Skilled(
                    [Skill.MEDICINE, Skill.ACROBATICS, Skill.SLEIGHT_OF_HAND]
                ),
                skill_proficiency=Skill.INSIGHT,
            ),
        )
