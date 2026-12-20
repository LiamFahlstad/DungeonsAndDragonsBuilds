"""Example build: Monk Way of Shadow. Adapted from an optimized reference build to demonstrate this subclass."""

import core.definitions as Definitions
from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.monk_base import (
    MonkLevel1,
    MonkLevel2,
    MonkLevel3,
)
from character_content.classes.subclasses_2024.monk_shadow import (
    MonkShadowCustomStarterClassArgs,
    MonkShadowLevel3,
)
from core.definitions import Ability, Skill
from character_content.features.character_feats import backgrounds, origin_feats
from character_content.species import elf
from model.ability_scores import StandardArrayAbilityScores
from character_content.tool_proficiencies.proficiencies import CobblersTools


def get_starter_class_builder():
    monk_level = 3
    return StarterClassBuilder(
        non_generic_arguments=MonkShadowCustomStarterClassArgs(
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
            intelligence=12,
            wisdom=14,
            charisma=10,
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
        tool_proficiencies=[CobblersTools()],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: MonkLevel1(),
                2: MonkLevel2(),
                3: MonkLevel3(),
            },
            subclass_features_by_level={
                3: MonkShadowLevel3(),
            },
        ),
    )


class Y2024MonkShadowKiraNightstepCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Kira Nightstep",
            starter_class_builder=get_starter_class_builder(),
            species_builder=elf.ElfSpeciesBuilder(
                elven_lineage=elf.ElvenLineage.WOOD_ELF,
                skill_proficiency=Definitions.Skill.PERCEPTION,
            ),
        )
