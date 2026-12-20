"""Example build: Fighter Echo Knight (2014 rules). Demonstrates the subclass up through level 18."""

from builds.character_builder import CharacterBuilder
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
from character_content.classes.base_classes.class_builder import (
    BaseClassLevelFeatures,
    StarterClassBuilder,
)
from character_content.classes.subclasses_2014.fighter_echo_knight import (
    FighterEchoKnightCustomStarterClassArgs,
    FighterEchoKnightLevel3,
    FighterEchoKnightLevel7,
    FighterEchoKnightLevel10,
    FighterEchoKnightLevel15,
    FighterEchoKnightLevel18,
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
    return StarterClassBuilder(
        non_generic_arguments=FighterEchoKnightCustomStarterClassArgs(
            skills=[
                Skill.ACROBATICS,
                Skill.ATHLETICS,
            ],
        ),
        base_class_level=18,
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
                (Ability.STRENGTH, 2),
                (Ability.CONSTITUTION, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.INTIMIDATION,
                Skill.PERSUASION,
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
        base_class_level_features=BaseClassLevelFeatures(
            base_class_features_by_level={
                1: FighterLevel1(
                    weapon_mastery_1=weapons.Longsword(),
                    weapon_mastery_2=weapons.Handaxe(),
                    weapon_mastery_3=weapons.Greatsword(),
                    fighting_style=fighting_styles.Dueling(),
                ),
                2: FighterLevel2(),
                3: FighterLevel3(),
                4: FighterLevel4(
                    weapon_mastery=weapons.Rapier(),
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.STRENGTH, 2),
                        ]
                    ),
                ),
                5: FighterLevel5(),
                6: FighterLevel6(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.CONSTITUTION, 2),
                        ]
                    ),
                ),
                7: FighterLevel7(),
                8: FighterLevel8(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.STRENGTH, 2),
                        ]
                    ),
                ),
                9: FighterLevel9(),
                10: FighterLevel10(
                    weapon_mastery=weapons.Warhammer(),
                ),
                11: FighterLevel11(),
                12: FighterLevel12(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.CONSTITUTION, 2),
                        ]
                    ),
                ),
                13: FighterLevel13(),
                14: FighterLevel14(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.STRENGTH, 2),
                        ]
                    ),
                ),
                15: FighterLevel15(),
                16: FighterLevel16(
                    weapon_mastery=weapons.Longsword(),
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.CONSTITUTION, 2),
                        ]
                    ),
                ),
                17: FighterLevel17(),
                18: FighterLevel18(),
            },
            subclass_features_by_level={
                3: FighterEchoKnightLevel3(),
                7: FighterEchoKnightLevel7(),
                10: FighterEchoKnightLevel10(),
                15: FighterEchoKnightLevel15(),
                18: FighterEchoKnightLevel18(),
            },
        ),
    )


class Y2014FighterEchoKnightLucianMirrorstrikeCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Lucian Mirrorstrike",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.PERCEPTION,
                origin_feat=origin_feats.Alert(),
            ),
        )
