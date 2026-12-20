"""Example build: Monk Way of the Drunken Master (2014 edition). Demonstrates this unpredictable, mobile subclass."""

from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.monk_base import (
    MonkLevel1,
    MonkLevel2,
    MonkLevel3,
)
from character_content.classes.subclasses_2014.monk_drunken_master import (
    MonkDrunkenMasterCustomStarterClassArgs,
    MonkDrunkenMasterLevel3,
    MonkDrunkenMasterLevel6,
    MonkDrunkenMasterLevel11,
    MonkDrunkenMasterLevel17,
)
from rules.abilities import Ability, Skill
from character_content.features.character_feats import backgrounds, origin_feats
from character_content.species import human
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.tool_proficiencies.proficiencies import BrewersSupplies


def get_starter_class_builder():
    monk_level = 17
    return StarterClassBuilder(
        non_generic_arguments=MonkDrunkenMasterCustomStarterClassArgs(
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
            strength=10,
            dexterity=15,
            constitution=13,
            intelligence=8,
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
                Skill.PERFORMANCE,
                Skill.PERCEPTION,
            ]
        ),
        add_default_equipment=True,
        origin_feat=origin_feats.Alert(),
        armor=[],
        weapons=[],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: MonkLevel1(),
                2: MonkLevel2(),
                3: MonkLevel3(),
            },
            subclass_features_by_level={
                3: MonkDrunkenMasterLevel3(),
                6: MonkDrunkenMasterLevel6(),
                11: MonkDrunkenMasterLevel11(),
                17: MonkDrunkenMasterLevel17(),
            },
        ),
        tool_proficiencies=[BrewersSupplies()],
    )


class Y2014MonkDrunkenMasterChenWobblejarCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Chen Wobblejar",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                origin_feat=origin_feats.Skilled(
                    [Skill.INSIGHT, Skill.MEDICINE, Skill.SLEIGHT_OF_HAND]
                ),
                skill_proficiency=Skill.ANIMAL_HANDLING,
            ),
        )
