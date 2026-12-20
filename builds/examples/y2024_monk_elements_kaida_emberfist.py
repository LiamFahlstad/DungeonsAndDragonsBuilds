"""Example build: Monk Warrior of the Elements. Adapted from an optimized reference build to demonstrate this subclass."""

import core.definitions as Definitions
from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.monk_base import (
    MonkLevel1,
    MonkLevel2,
    MonkLevel3,
    MonkLevel4,
    MonkLevel5,
    MonkLevel6,
    MonkLevel7,
    MonkLevel8,
    MonkLevel9,
    MonkLevel10,
    MonkLevel11,
    MonkLevel12,
    MonkLevel13,
    MonkLevel14,
    MonkLevel15,
    MonkLevel16,
    MonkLevel17,
)
from character_content.classes.subclasses_2024.monk_elements import (
    MonkElementsCustomStarterClassArgs,
    MonkElementsLevel3,
    MonkElementsLevel6,
    MonkElementsLevel11,
    MonkElementsLevel17,
)
from core.definitions import Ability, Skill
from character_content.features.character_feats import (
    backgrounds,
    general_feats,
    origin_feats,
)
from character_content.species import elf
from model.ability_scores import StandardArrayAbilityScores
from character_content.tool_proficiencies.proficiencies import SmithsTools


def get_starter_class_builder():
    monk_level = 17
    return StarterClassBuilder(
        non_generic_arguments=MonkElementsCustomStarterClassArgs(
            skills=[
                Skill.ACROBATICS,
                Skill.STEALTH,
            ],
            monk_level=monk_level,
            unarmed_strike=Ability.DEXTERITY,
        ),
        base_class_level=monk_level,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=8,
            dexterity=15,
            constitution=13,
            intelligence=10,
            wisdom=14,
            charisma=12,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.WISDOM, 2),
                (Ability.DEXTERITY, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.SLEIGHT_OF_HAND,
                Skill.INSIGHT,
            ]
        ),
        add_default_equipment=True,
        origin_feat=origin_feats.Alert(),
        armor=[],
        weapons=[],
        tool_proficiencies=[SmithsTools()],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: MonkLevel1(),
                2: MonkLevel2(),
                3: MonkLevel3(),
                4: MonkLevel4(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.DEXTERITY, 2),
                        ]
                    ),
                ),
                5: MonkLevel5(),
                6: MonkLevel6(),
                7: MonkLevel7(),
                8: MonkLevel8(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.WISDOM, 2),
                        ]
                    ),
                ),
                9: MonkLevel9(),
                10: MonkLevel10(),
                11: MonkLevel11(),
                12: MonkLevel12(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.DEXTERITY, 2),
                        ]
                    ),
                ),
                13: MonkLevel13(),
                14: MonkLevel14(),
                15: MonkLevel15(),
                16: MonkLevel16(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.WISDOM, 2),
                        ]
                    ),
                ),
                17: MonkLevel17(),
            },
            subclass_features_by_level={
                3: MonkElementsLevel3(),
                6: MonkElementsLevel6(),
                11: MonkElementsLevel11(),
                17: MonkElementsLevel17(),
            },
        ),
    )


class Y2024MonkElementsKaidaEmberfistCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Kaida Emberfist",
            starter_class_builder=get_starter_class_builder(),
            species_builder=elf.ElfSpeciesBuilder(
                elven_lineage=elf.ElvenLineage.WOOD_ELF,
                skill_proficiency=Definitions.Skill.PERCEPTION,
            ),
        )
