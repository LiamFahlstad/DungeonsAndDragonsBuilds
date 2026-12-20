"""Example build: Fighter Banneret. Adapted from an optimized reference build to demonstrate this subclass."""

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
from character_content.classes.subclasses_2024.fighter_banneret import (
    FighterBanneretCustomStarterClassArgs,
    FighterBanneretLevel3,
    FighterBanneretLevel7,
    FighterBanneretLevel10,
    FighterBanneretLevel15,
    FighterBanneretLevel18,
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
        non_generic_arguments=FighterBanneretCustomStarterClassArgs(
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
            intelligence=8,
            wisdom=10,
            charisma=13,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.STRENGTH, 1),
                (Ability.CHARISMA, 2),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.PERSUASION,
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
                        bonuses=[(Ability.CHARISMA, 2)]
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
                        bonuses=[(Ability.CHARISMA, 2)]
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
                        bonuses=[(Ability.CHARISMA, 2)]
                    ),
                ),
                17: FighterLevel17(),
                18: FighterLevel18(),
            },
            subclass_features_by_level={
                3: FighterBanneretLevel3(),
                7: FighterBanneretLevel7(),
                10: FighterBanneretLevel10(),
                15: FighterBanneretLevel15(),
                18: FighterBanneretLevel18(),
            },
        ),
    )


class Y2024FighterBanneretRoderickVanguardCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Roderick Vanguard",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.SURVIVAL,
                origin_feat=origin_feats.Skilled(
                    skills=[
                        Skill.DECEPTION,
                        Skill.INVESTIGATION,
                        Skill.HISTORY,
                    ]
                ),
            ),
        )
