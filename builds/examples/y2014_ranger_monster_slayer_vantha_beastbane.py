"""Example build: Ranger Monster Slayer (2014 rules). Demonstrates the subclass up through level 17."""

from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.ranger_base import (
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
from character_content.classes.subclasses_2014.ranger_monster_slayer import (
    RangerMonsterSlayerLevel3,
    RangerMonsterSlayerLevel5,
    RangerMonsterSlayerLevel7,
    RangerMonsterSlayerLevel9,
    RangerMonsterSlayerLevel11,
    RangerMonsterSlayerLevel13,
    RangerMonsterSlayerLevel15,
    RangerMonsterSlayerLevel17,
    RangerMonsterSlayerCustomStarterClassArgs,
)
from rules.abilities import Ability, Skill
from character_content.features.character_feats import (
    backgrounds,
    general_feats,
    origin_feats,
)
from character_content.features.combat_features import fighting_styles
from character_content.items import weapons
from character_content.species import human
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=RangerMonsterSlayerCustomStarterClassArgs(
            skills=[
                Skill.ATHLETICS,
                Skill.INSIGHT,
                Skill.PERCEPTION,
            ],
        ),
        base_class_level=17,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=13,
            dexterity=15,
            constitution=14,
            intelligence=8,
            wisdom=12,
            charisma=10,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.DEXTERITY, 1),
                (Ability.WISDOM, 2),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.SURVIVAL,
                Skill.NATURE,
            ]
        ),
        add_default_equipment=True,
        origin_feat=origin_feats.Alert(),
        armor=[],
        weapons=[
            weapons.Longbow(ability=Ability.DEXTERITY),
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: RangerLevel1(
                    weapon_mastery_1=weapons.Longbow(),
                    weapon_mastery_2=weapons.Shortsword(),
                    spell_1=Spells.EnsnaringStrike,
                    spell_2=Spells.Goodberry,
                ),
                2: RangerLevel2(
                    skill_expertise=Skill.PERCEPTION,
                    fighting_style=fighting_styles.Archery(),
                    spell=Spells.AnimalFriendship,
                ),
                3: RangerLevel3(
                    spell=Spells.ZephyrStrike,
                ),
                4: RangerLevel4(
                    general_feat=general_feats.AbilityScoreImprovement(
                        bonuses=[
                            (Ability.DEXTERITY, 2),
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
                    general_feat=general_feats.AbilityScoreImprovement(
                        bonuses=[
                            (Ability.WISDOM, 1),
                            (Ability.CONSTITUTION, 1),
                        ]
                    ),
                ),
                9: RangerLevel9(
                    skill_expertise_1=Skill.SURVIVAL,
                    skill_expertise_2=Skill.ATHLETICS,
                    spell_1=Spells.ConjureAnimals,
                    spell_2=Spells.EnhanceAbility,
                ),
                10: RangerLevel10(),
                11: RangerLevel11(
                    spell=Spells.LightningArrow,
                ),
                12: RangerLevel12(
                    general_feat=general_feats.AbilityScoreImprovement(
                        bonuses=[
                            (Ability.DEXTERITY, 2),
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
                    general_feat=general_feats.AbilityScoreImprovement(
                        bonuses=[
                            (Ability.WISDOM, 2),
                        ]
                    ),
                ),
                17: RangerLevel17(
                    spell_1=Spells.SwiftQuiver,
                    spell_2=Spells.ConjureVolley,
                ),
            },
            subclass_features_by_level={
                3: RangerMonsterSlayerLevel3(),
                5: RangerMonsterSlayerLevel5(),
                7: RangerMonsterSlayerLevel7(),
                9: RangerMonsterSlayerLevel9(),
                11: RangerMonsterSlayerLevel11(),
                13: RangerMonsterSlayerLevel13(),
                15: RangerMonsterSlayerLevel15(),
                17: RangerMonsterSlayerLevel17(),
            },
        ),
        replace_spells={},
    )


class Y2014RangerMonsterSlayerVanthaBeastbaneCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Vantha Beastbane",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.ACROBATICS,
                origin_feat=origin_feats.Skilled(
                    [Skill.SLEIGHT_OF_HAND, Skill.STEALTH, Skill.ANIMAL_HANDLING]
                ),
            ),
        )
