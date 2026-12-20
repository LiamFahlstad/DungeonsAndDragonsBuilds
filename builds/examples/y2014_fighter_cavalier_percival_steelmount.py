"""Example build: Fighter Cavalier (2014 rules)."""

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
    FighterLevel19,
    FighterLevel20,
)
from character_content.classes.base_classes.class_builder import (
    BaseClassLevelFeatures,
    StarterClassBuilder,
)
from character_content.classes.subclasses_2014.fighter_cavalier import (
    FighterCavalierCustomStarterClassArgs,
    FighterCavalierLevel3,
    FighterCavalierLevel7,
    FighterCavalierLevel10,
    FighterCavalierLevel15,
    FighterCavalierLevel18,
)
from rules.abilities import Ability, Skill
from character_content.features.character_feats import (
    backgrounds,
    epic_boon,
    general_feats,
    origin_feats,
)
from character_content.features.combat_features import fighting_styles
from character_content.items import armor, weapons
from character_content.species import human
from engine.character.ability_scores import StandardArrayAbilityScores


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=FighterCavalierCustomStarterClassArgs(
            skills=[
                Skill.ANIMAL_HANDLING,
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
                Skill.PERSUASION,
                Skill.PERFORMANCE,
            ]
        ),
        add_default_equipment=False,
        origin_feat=origin_feats.Tough(),
        armor=[
            armor.ChainMailArmor(),
        ],
        weapons=[
            weapons.Lance(),
            weapons.Longsword(),
        ],
        base_class_level_features=BaseClassLevelFeatures(
            base_class_features_by_level={
                1: FighterLevel1(
                    weapon_mastery_1=weapons.Lance(),
                    weapon_mastery_2=weapons.Longsword(),
                    weapon_mastery_3=weapons.Longbow(),
                    fighting_style=fighting_styles.Dueling(),
                ),
                2: FighterLevel2(),
                3: FighterLevel3(),
                4: FighterLevel4(
                    weapon_mastery=weapons.Handaxe(),
                    general_feat=general_feats.MountedCombatant(
                        character_level=4,
                        ability=Ability.STRENGTH,
                    ),
                ),
                5: FighterLevel5(),
                6: FighterLevel6(
                    general_feat=general_feats.Sentinel(
                        character_level=6,
                        ability=Ability.STRENGTH,
                    )
                ),
                7: FighterLevel7(),
                8: FighterLevel8(
                    general_feat=general_feats.Durable(
                        character_level=8,
                        ability=Ability.CONSTITUTION,
                    )
                ),
                9: FighterLevel9(),
                10: FighterLevel10(
                    weapon_mastery=weapons.Flail(),
                ),
                11: FighterLevel11(),
                12: FighterLevel12(
                    general_feat=general_feats.Resilient(
                        character_level=12,
                        ability=Ability.CONSTITUTION,
                    )
                ),
                13: FighterLevel13(),
                14: FighterLevel14(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [(Ability.CONSTITUTION, 2)]
                    )
                ),
                15: FighterLevel15(),
                16: FighterLevel16(
                    weapon_mastery=weapons.Warhammer(),
                    general_feat=general_feats.GreatWeaponMaster(
                        character_level=16,
                        ability=Ability.STRENGTH,
                    ),
                ),
                17: FighterLevel17(),
                18: FighterLevel18(),
                19: FighterLevel19(
                    epic_boon=epic_boon.DummyEpicBoon(),
                ),
                20: FighterLevel20(),
            },
            subclass_features_by_level={
                3: FighterCavalierLevel3(),
                7: FighterCavalierLevel7(),
                10: FighterCavalierLevel10(),
                15: FighterCavalierLevel15(),
                18: FighterCavalierLevel18(),
            },
        ),
    )


class Y2014FighterCavalierPercivalSteelmountCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Percival Steelmount",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.PERCEPTION,
                origin_feat=origin_feats.Skilled(
                    skills=[
                        Skill.SURVIVAL,
                        Skill.INSIGHT,
                        Skill.HISTORY,
                    ]
                ),
            ),
        )
