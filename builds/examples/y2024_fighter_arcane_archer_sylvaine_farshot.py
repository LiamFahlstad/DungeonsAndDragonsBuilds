"""Example build: Fighter Arcane Archer. Built to character level 18 to exercise every subclass feature."""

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
from character_content.classes.subclasses_2024.fighter_arcane_archer import (
    FighterArcaneArcherCustomStarterClassArgs,
    FighterArcaneArcherLevel3,
    FighterArcaneArcherLevel7,
    FighterArcaneArcherLevel10,
    FighterArcaneArcherLevel15,
    FighterArcaneArcherLevel18,
)
from rules.abilities import Ability, Skill
from character_content.features.character_feats import (
    backgrounds,
    general_feats,
    origin_feats,
)
from character_content.features.combat_features import fighting_styles
from character_content.features.subclass_features.fighter import (
    fighter_arcane_archer_features,
)
from character_content.items import armor, weapons
from character_content.species import human
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=FighterArcaneArcherCustomStarterClassArgs(
            skills=[
                Skill.ACROBATICS,
                Skill.PERCEPTION,
            ],
        ),
        base_class_level=18,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=10,
            dexterity=15,
            constitution=14,
            intelligence=13,
            wisdom=12,
            charisma=8,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.DEXTERITY, 2),
                (Ability.INTELLIGENCE, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.SLEIGHT_OF_HAND,
                Skill.INVESTIGATION,
            ]
        ),
        add_default_equipment=False,
        origin_feat=origin_feats.Alert(),
        armor=[
            armor.StuddedLeatherArmor(),
        ],
        weapons=[
            weapons.Longbow(ability=Ability.DEXTERITY),
            weapons.Shortsword(),
        ],
        base_class_level_features=BaseClassLevelFeatures(
            base_class_features_by_level={
                1: FighterLevel1(
                    weapon_mastery_1=weapons.Longbow(),
                    weapon_mastery_2=weapons.Shortsword(),
                    weapon_mastery_3=weapons.Dagger(),
                    fighting_style=fighting_styles.Archery(),
                ),
                2: FighterLevel2(),
                3: FighterLevel3(),
                4: FighterLevel4(
                    weapon_mastery=weapons.Dagger(),
                    general_feat=general_feats.Sharpshooter(
                        character_level=4,
                        ability=Ability.DEXTERITY,
                    ),
                ),
                5: FighterLevel5(),
                6: FighterLevel6(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.DEXTERITY, 2),
                        ]
                    ),
                ),
                7: FighterLevel7(),
                8: FighterLevel8(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.INTELLIGENCE, 2),
                        ]
                    ),
                ),
                9: FighterLevel9(),
                10: FighterLevel10(
                    weapon_mastery=weapons.Longbow(),
                ),
                11: FighterLevel11(),
                12: FighterLevel12(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.DEXTERITY, 2),
                        ]
                    ),
                ),
                13: FighterLevel13(),
                14: FighterLevel14(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.CONSTITUTION, 2),
                        ]
                    ),
                ),
                15: FighterLevel15(),
                16: FighterLevel16(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.WISDOM, 2),
                        ]
                    ),
                    weapon_mastery=weapons.Handaxe(),
                ),
                17: FighterLevel17(),
                18: FighterLevel18(),
            },
            subclass_features_by_level={
                3: FighterArcaneArcherLevel3(
                    cantrip=Spells.Prestidigitation,
                    arcane_shot_option_1=fighter_arcane_archer_features.BurstingShot(),
                    arcane_shot_option_2=fighter_arcane_archer_features.GraspingShot(),
                    # Already proficient in Nature (Skilled), so a Fighter skill instead.
                    skill_2=Skill.INSIGHT,
                ),
                7: FighterArcaneArcherLevel7(
                    arcane_shot_option=fighter_arcane_archer_features.SeekingShot(),
                ),
                10: FighterArcaneArcherLevel10(
                    arcane_shot_option=fighter_arcane_archer_features.BanishingShot(),
                ),
                15: FighterArcaneArcherLevel15(
                    arcane_shot_option=fighter_arcane_archer_features.PiercingShot(),
                ),
                18: FighterArcaneArcherLevel18(
                    arcane_shot_option=fighter_arcane_archer_features.ShadowShot(),
                ),
            },
        ),
    )


class Y2024FighterArcaneArcherSylvaineFarshotCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Sylvaine Farshot",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.HISTORY,
                origin_feat=origin_feats.Skilled(
                    skills=[
                        Skill.SURVIVAL,
                        Skill.NATURE,
                        Skill.STEALTH,
                    ]
                ),
            ),
        )
