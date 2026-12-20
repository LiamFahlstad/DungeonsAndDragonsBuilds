"""Example build: Fighter Psi Warrior. Adapted from an optimized reference build to demonstrate this subclass."""

from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.fighter_base import (
    FighterLevel1,
    FighterLevel2,
    FighterLevel3,
    FighterLevel4,
    FighterLevel5,
    FighterLevel6,
    FighterLevel7,
    FighterLevel8,
    FighterLevel9,
    FighterLevel10,
    FighterLevel11,
    FighterLevel12,
    FighterLevel13,
    FighterLevel14,
    FighterLevel15,
    FighterLevel16,
    FighterLevel17,
    FighterLevel18,
)
from character_content.classes.subclasses_2024.fighter_psi_warrior import (
    FighterPsiWarriorCustomStarterClassArgs,
    FighterPsiWarriorLevel3,
    FighterPsiWarriorLevel7,
    FighterPsiWarriorLevel10,
    FighterPsiWarriorLevel15,
    FighterPsiWarriorLevel18,
)
from rules.abilities import Ability, Skill
from character_content.features.character_feats import (
    backgrounds,
    general_feats,
    origin_feats,
)
from character_content.features.combat_features import fighting_styles
from character_content.items import armor, weapons
from character_content.species import human
from engine.character.ability_scores import StandardArrayAbilityScores


def get_starter_class_builder():
    fighter_level = 18
    return StarterClassBuilder(
        non_generic_arguments=FighterPsiWarriorCustomStarterClassArgs(
            skills=[
                Skill.ATHLETICS,
                Skill.INSIGHT,
            ],
        ),
        base_class_level=fighter_level,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=15,
            dexterity=12,
            constitution=14,
            intelligence=13,
            wisdom=10,
            charisma=8,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.STRENGTH, 1),
                (Ability.INTELLIGENCE, 2),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.ARCANA,
                Skill.PERCEPTION,
            ]
        ),
        add_default_equipment=False,
        origin_feat=origin_feats.Tough(),
        armor=[
            armor.ChainMailArmor(),
        ],
        weapons=[
            weapons.Longsword(),
            weapons.Greatsword(),
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: FighterLevel1(
                    weapon_mastery_1=weapons.Longsword(),
                    weapon_mastery_2=weapons.Flail(),
                    weapon_mastery_3=weapons.Greatsword(),
                    fighting_style=fighting_styles.Defense(),
                ),
                2: FighterLevel2(),
                3: FighterLevel3(),
                4: FighterLevel4(
                    weapon_mastery=weapons.Handaxe(),
                    general_feat=general_feats.AbilityScoreImprovement(
                        bonuses=[(Ability.INTELLIGENCE, 2)]
                    ),
                ),
                5: FighterLevel5(),
                6: FighterLevel6(
                    general_feat=general_feats.AbilityScoreImprovement(
                        bonuses=[(Ability.STRENGTH, 2)]
                    ),
                ),
                7: FighterLevel7(),
                8: FighterLevel8(
                    general_feat=general_feats.AbilityScoreImprovement(
                        bonuses=[(Ability.INTELLIGENCE, 2)]
                    ),
                ),
                9: FighterLevel9(),
                10: FighterLevel10(
                    weapon_mastery=weapons.Rapier(),
                ),
                11: FighterLevel11(),
                12: FighterLevel12(
                    general_feat=general_feats.AbilityScoreImprovement(
                        bonuses=[(Ability.STRENGTH, 2)]
                    ),
                ),
                13: FighterLevel13(),
                14: FighterLevel14(
                    general_feat=general_feats.AbilityScoreImprovement(
                        bonuses=[(Ability.CONSTITUTION, 2)]
                    ),
                ),
                15: FighterLevel15(),
                16: FighterLevel16(
                    weapon_mastery=weapons.Warhammer(),
                    general_feat=general_feats.AbilityScoreImprovement(
                        bonuses=[(Ability.INTELLIGENCE, 2)]
                    ),
                ),
                17: FighterLevel17(),
                18: FighterLevel18(),
            },
            subclass_features_by_level={
                3: FighterPsiWarriorLevel3(),
                7: FighterPsiWarriorLevel7(),
                10: FighterPsiWarriorLevel10(),
                15: FighterPsiWarriorLevel15(),
                18: FighterPsiWarriorLevel18(),
            },
        ),
    )


class Y2024FighterPsiWarriorKestrelMindshardCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Kestrel Mindshard",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.SURVIVAL,
                origin_feat=origin_feats.Skilled(
                    skills=[
                        Skill.PERSUASION,
                        Skill.INVESTIGATION,
                        Skill.HISTORY,
                    ]
                ),
            ),
        )
