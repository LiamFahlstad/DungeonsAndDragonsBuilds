"""Example build: Ranger Swarmkeeper (2014 rules). Demonstrates the subclass up through level 17."""

from Builds.CharacterBuilder import CharacterBuilder
from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.ClassBuilder import StarterClassBuilder
from CharacterContent.Classes.BaseClasses.RangerBase import (
    RangerLevel1,
    RangerLevel2,
    RangerLevel3,
    RangerLevel4,
    RangerLevel5,
    RangerLevel6,
    RangerLevel7,
    RangerLevel8,
    RangerLevel9,
    RangerLevel10,
    RangerLevel11,
    RangerLevel12,
    RangerLevel13,
    RangerLevel14,
    RangerLevel15,
    RangerLevel16,
    RangerLevel17,
)
from CharacterContent.Classes.SubClasses2014.RangerSwarmkeeper import (
    RangerSwarmkeeperLevel3,
    RangerSwarmkeeperLevel5,
    RangerSwarmkeeperLevel7,
    RangerSwarmkeeperLevel9,
    RangerSwarmkeeperLevel11,
    RangerSwarmkeeperLevel13,
    RangerSwarmkeeperLevel15,
    RangerSwarmkeeperLevel17,
    RangerSwarmkeeperCustomStarterClassArgs,
)
from core.definitions import Ability, Skill
from CharacterContent.Features.CharacterFeats import (
    Backgrounds,
    GeneralFeats,
    OriginFeats,
)
from CharacterContent.Features.CombatFeatures import FightingStyles
from CharacterContent.Items import Weapons
from CharacterContent.Species import Human
from model.ability_scores import StandardArrayAbilityScores
from CharacterContent.Spells import SpellClasses as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=RangerSwarmkeeperCustomStarterClassArgs(
            skills=[
                Skill.NATURE,
                Skill.PERCEPTION,
                Skill.SURVIVAL,
            ],
        ),
        base_class_level=17,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=10,
            dexterity=14,
            constitution=13,
            intelligence=8,
            wisdom=15,
            charisma=12,
        ),
        background_ability_bonuses=Backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.DEXTERITY, 1),
                (Ability.WISDOM, 2),
            ]
        ),
        background_skill_proficiencies=Backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.MEDICINE,
                Skill.INSIGHT,
            ]
        ),
        add_default_equipment=True,
        origin_feat=OriginFeats.Alert(),
        armor=[],
        weapons=[],
        base_class_level_features=ClassBuilder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: RangerLevel1(
                    weapon_mastery_1=Weapons.Longbow(),
                    weapon_mastery_2=Weapons.Shortsword(),
                    spell_1=Spells.DetectMagic,
                    spell_2=Spells.Goodberry,
                ),
                2: RangerLevel2(
                    skill_expertise=Skill.PERCEPTION,
                    fighting_style=FightingStyles.Archery(),
                    spell=Spells.FogCloud,
                ),
                3: RangerLevel3(
                    spell=Spells.EnsnaringStrike,
                ),
                4: RangerLevel4(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        bonuses=[
                            (Ability.WISDOM, 1),
                            (Ability.DEXTERITY, 1),
                        ]
                    ),
                    spell=Spells.Longstrider,
                ),
                5: RangerLevel5(
                    spell=Spells.PassWithoutTrace,
                ),
                6: RangerLevel6(),
                7: RangerLevel7(
                    spell=Spells.SpikeGrowth,
                ),
                8: RangerLevel8(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        bonuses=[
                            (Ability.WISDOM, 1),
                            (Ability.CONSTITUTION, 1),
                        ]
                    ),
                ),
                9: RangerLevel9(
                    skill_expertise_1=Skill.SURVIVAL,
                    skill_expertise_2=Skill.NATURE,
                    spell_1=Spells.ConjureAnimals,
                    spell_2=Spells.EnhanceAbility,
                ),
                10: RangerLevel10(),
                11: RangerLevel11(
                    spell=Spells.LightningArrow,
                ),
                12: RangerLevel12(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        bonuses=[
                            (Ability.WISDOM, 1),
                            (Ability.DEXTERITY, 1),
                        ]
                    ),
                ),
                13: RangerLevel13(
                    spell=Spells.LocateCreature,
                ),
                14: RangerLevel14(),
                15: RangerLevel15(
                    spell=Spells.GuardianOfNature,
                ),
                16: RangerLevel16(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        bonuses=[
                            (Ability.WISDOM, 1),
                            (Ability.CONSTITUTION, 1),
                        ]
                    ),
                ),
                17: RangerLevel17(
                    spell_1=Spells.GustOfWind,
                    spell_2=Spells.WaterWalk,
                ),
            },
            subclass_features_by_level={
                3: RangerSwarmkeeperLevel3(),
                5: RangerSwarmkeeperLevel5(),
                7: RangerSwarmkeeperLevel7(),
                9: RangerSwarmkeeperLevel9(),
                11: RangerSwarmkeeperLevel11(),
                13: RangerSwarmkeeperLevel13(),
                15: RangerSwarmkeeperLevel15(),
                17: RangerSwarmkeeperLevel17(),
            },
        ),
        replace_spells={},
    )


class Y2014RangerSwarmkeeperWispThornwhistleCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Wisp Thornwhistle",
            starter_class_builder=get_starter_class_builder(),
            species_builder=Human.HumanSpeciesBuilder(
                skill_proficiency=Skill.ANIMAL_HANDLING,
                origin_feat=OriginFeats.Skilled(
                    [Skill.ACROBATICS, Skill.SLEIGHT_OF_HAND, Skill.STEALTH]
                ),
            ),
        )
