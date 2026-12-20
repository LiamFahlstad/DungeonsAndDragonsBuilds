"""Example build: Fighter Sorrow Knight. A Strength/Wisdom great-weapon fighter built to demonstrate this subclass."""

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
from character_content.classes.subclasses_2024.fighter_sorrow_knight import (
    FighterSorrowKnightCustomStarterClassArgs,
    FighterSorrowKnightLevel3,
    FighterSorrowKnightLevel7,
    FighterSorrowKnightLevel10,
    FighterSorrowKnightLevel15,
    FighterSorrowKnightLevel18,
)
from rules.abilities import Ability, Skill
from character_content.features.character_feats import (
    backgrounds,
    general_feats,
    origin_feats,
)
from character_content.features.combat_features import fighting_styles
from character_content.items import armor, weapons
from character_content.species import orc
from engine.character.ability_scores import StandardArrayAbilityScores


def get_starter_class_builder():
    fighter_level = 18
    return StarterClassBuilder(
        non_generic_arguments=FighterSorrowKnightCustomStarterClassArgs(
            skills=[
                Skill.ATHLETICS,
                Skill.INTIMIDATION,
            ],
        ),
        base_class_level=fighter_level,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=15,
            dexterity=12,
            constitution=14,
            intelligence=8,
            wisdom=13,
            charisma=10,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.STRENGTH, 2),
                (Ability.WISDOM, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.INSIGHT,
                Skill.PERCEPTION,
            ]
        ),
        add_default_equipment=False,
        origin_feat=origin_feats.Alert(),
        armor=[
            armor.PlateArmor(),
        ],
        weapons=[
            weapons.Greatsword(),
            weapons.Javelin(),
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: FighterLevel1(
                    weapon_mastery_1=weapons.Greatsword(),
                    weapon_mastery_2=weapons.Maul(),
                    weapon_mastery_3=weapons.Javelin(),
                    fighting_style=fighting_styles.GreatWeaponFighting(),
                ),
                2: FighterLevel2(),
                3: FighterLevel3(),
                4: FighterLevel4(
                    weapon_mastery=weapons.Glaive(),
                    general_feat=general_feats.AbilityScoreImprovement(
                        bonuses=[(Ability.STRENGTH, 1), (Ability.WISDOM, 1)]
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
                        bonuses=[(Ability.WISDOM, 2)]
                    ),
                ),
                9: FighterLevel9(),
                10: FighterLevel10(
                    weapon_mastery=weapons.Longsword(),
                ),
                11: FighterLevel11(),
                12: FighterLevel12(
                    general_feat=general_feats.AbilityScoreImprovement(
                        bonuses=[(Ability.CONSTITUTION, 2)]
                    ),
                ),
                13: FighterLevel13(),
                14: FighterLevel14(
                    general_feat=general_feats.AbilityScoreImprovement(
                        bonuses=[(Ability.WISDOM, 2)]
                    ),
                ),
                15: FighterLevel15(),
                16: FighterLevel16(
                    weapon_mastery=weapons.Halberd(),
                    general_feat=general_feats.AbilityScoreImprovement(
                        bonuses=[(Ability.CONSTITUTION, 2)]
                    ),
                ),
                17: FighterLevel17(),
                18: FighterLevel18(),
            },
            subclass_features_by_level={
                3: FighterSorrowKnightLevel3(),
                7: FighterSorrowKnightLevel7(),
                10: FighterSorrowKnightLevel10(),
                15: FighterSorrowKnightLevel15(),
                18: FighterSorrowKnightLevel18(),
            },
        ),
    )


class Y2024FighterSorrowKnightMoiraAshenveilCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Moira Ashenveil",
            starter_class_builder=get_starter_class_builder(),
            species_builder=orc.OrcSpeciesBuilder(),
        )
