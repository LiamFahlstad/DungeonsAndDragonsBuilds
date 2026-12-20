"""Example build: Barbarian Path of the Storm Herald (2014 rules). Chooses the Sea environment."""

from builds.character_builder import CharacterBuilder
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
from character_content.classes.base_classes.class_builder import (
    BaseClassLevelFeatures,
    StarterClassBuilder,
)
from character_content.classes.subclasses_2014.barbarian_path_of_the_storm_herald import (
    BarbarianStormHeraldCustomStarterClassArgs,
    BarbarianStormHeraldLevel3,
    BarbarianStormHeraldLevel6,
    BarbarianStormHeraldLevel10,
    BarbarianStormHeraldLevel14,
)
from rules.abilities import Ability, Skill
from rules.classes import BarbarianStormEnvironment
from character_content.features.character_feats import (
    backgrounds,
    epic_boon,
    general_feats,
    origin_feats,
)
from character_content.items import weapons
from character_content.species import orc
from engine.character.ability_scores import StandardArrayAbilityScores


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=BarbarianStormHeraldCustomStarterClassArgs(
            skills=[
                Skill.ATHLETICS,
                Skill.INTIMIDATION,
            ],
        ),
        base_class_level=20,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=15,
            dexterity=13,
            constitution=14,
            intelligence=8,
            wisdom=10,
            charisma=12,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.CONSTITUTION, 1),
                (Ability.STRENGTH, 2),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.SURVIVAL,
                Skill.PERSUASION,
            ]
        ),
        add_default_equipment=False,
        origin_feat=origin_feats.Tough(),
        armor=[],
        weapons=[
            weapons.Greataxe(player_has_mastery=True),
        ],
        base_class_level_features=BaseClassLevelFeatures(
            base_class_features_by_level={
                1: BarbarianLevel1(
                    weapon_mastery_1=weapons.Handaxe(),
                    weapon_mastery_2=weapons.Greataxe(),
                ),
                2: BarbarianLevel2(),
                3: BarbarianLevel3(
                    skill_proficiency=Skill.ANIMAL_HANDLING,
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
                    general_feat=general_feats.AbilityScoreImprovement(
                        [(Ability.STRENGTH, 2)]
                    )
                ),
                9: BarbarianLevel9(),
                10: BarbarianLevel10(),
                11: BarbarianLevel11(),
                12: BarbarianLevel12(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [(Ability.CONSTITUTION, 2)]
                    )
                ),
                13: BarbarianLevel13(),
                14: BarbarianLevel14(),
                15: BarbarianLevel15(),
                16: BarbarianLevel16(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [(Ability.CONSTITUTION, 2)]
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
                3: BarbarianStormHeraldLevel3(
                    environment=BarbarianStormEnvironment.SEA
                ),
                6: BarbarianStormHeraldLevel6(
                    environment=BarbarianStormEnvironment.SEA
                ),
                10: BarbarianStormHeraldLevel10(),
                14: BarbarianStormHeraldLevel14(
                    environment=BarbarianStormEnvironment.SEA
                ),
            },
        ),
    )


class Y2014BarbarianStormHeraldTorvidStormcallerCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Torvid Stormcaller",
            starter_class_builder=get_starter_class_builder(),
            species_builder=orc.OrcSpeciesBuilder(),
        )
