"""Example build: Barbarian Path of the World Tree. Adapted from an optimized reference build to demonstrate this subclass."""

from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.barbarian_base import (
    BarbarianLevel1,
    BarbarianLevel2,
    BarbarianLevel3,
    BarbarianLevel4,
    BarbarianLevel5,
    BarbarianLevel6,
    BarbarianLevel7,
    BarbarianLevel8,
    BarbarianLevel9,
    BarbarianLevel10,
    BarbarianLevel11,
    BarbarianLevel12,
    BarbarianLevel13,
    BarbarianLevel14,
    BarbarianLevel15,
    BarbarianLevel16,
    BarbarianLevel17,
    BarbarianLevel18,
    BarbarianLevel19,
    BarbarianLevel20,
)
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.subclasses_2024.barbarian_path_of_the_world_tree import (
    BarbarianWorldTreeCustomStarterClassArgs,
    BarbarianWorldTreeLevel3,
    BarbarianWorldTreeLevel6,
    BarbarianWorldTreeLevel10,
    BarbarianWorldTreeLevel14,
)
from rules.abilities import Ability, Skill
from character_content.features.character_feats import (
    backgrounds,
    epic_boon,
    general_feats,
    origin_feats,
)
from character_content.items import weapons
from character_content.features.species_features import goliath_features
from character_content.species import goliath
from engine.character.ability_scores import StandardArrayAbilityScores


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=BarbarianWorldTreeCustomStarterClassArgs(
            skills=[
                Skill.ATHLETICS,
                Skill.SURVIVAL,
            ],
        ),
        base_class_level=4,  # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=15,
            dexterity=13,
            constitution=14,
            intelligence=8,
            wisdom=12,
            charisma=10,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.DEXTERITY, 1),
                (Ability.STRENGTH, 2),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.ACROBATICS,
                Skill.PERFORMANCE,
            ]
        ),
        add_default_equipment=False,
        origin_feat=origin_feats.Tough(),
        armor=[],
        weapons=[
            weapons.WarPick(),
            weapons.LightCrossbow(),
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: BarbarianLevel1(
                    weapon_mastery_1=weapons.LightCrossbow(),
                    weapon_mastery_2=weapons.WarPick(),
                ),
                2: BarbarianLevel2(),
                3: BarbarianLevel3(
                    skill_proficiency=Skill.PERCEPTION,
                ),
                4: BarbarianLevel4(
                    general_feat=general_feats.Sentinel(
                        character_level=4,
                        ability=Ability.STRENGTH,
                    )
                ),
                5: BarbarianLevel5(),
                6: BarbarianLevel6(),
                7: BarbarianLevel7(),
                8: BarbarianLevel8(
                    general_feat=general_feats.Sentinel(
                        character_level=4,
                        ability=Ability.STRENGTH,
                    )
                ),
                9: BarbarianLevel9(),
                10: BarbarianLevel10(),
                11: BarbarianLevel11(),
                12: BarbarianLevel12(
                    general_feat=general_feats.Sentinel(
                        character_level=4,
                        ability=Ability.STRENGTH,
                    )
                ),
                13: BarbarianLevel13(),
                14: BarbarianLevel14(),
                15: BarbarianLevel15(),
                16: BarbarianLevel16(
                    general_feat=general_feats.Sentinel(
                        character_level=4,
                        ability=Ability.STRENGTH,
                    )
                ),
                17: BarbarianLevel17(),
                18: BarbarianLevel18(),
                19: BarbarianLevel19(
                    epic_boon=epic_boon.DummyEpicBoon(),
                ),
                20: BarbarianLevel20(),
            },
            subclass_features_by_level={
                3: BarbarianWorldTreeLevel3(),
                6: BarbarianWorldTreeLevel6(),
                10: BarbarianWorldTreeLevel10(),
                14: BarbarianWorldTreeLevel14(),
            },
        ),
    )


class Y2024BarbarianWorldTreeBrannaRootshieldCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Branna Rootshield",
            starter_class_builder=get_starter_class_builder(),
            species_builder=goliath.GoliathSpeciesBuilder(
                giant_ancestry_type=goliath_features.GiantAncestryType.HILL_GIANT,
            ),
        )
