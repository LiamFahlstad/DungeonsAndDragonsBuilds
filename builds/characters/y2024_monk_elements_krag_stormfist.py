from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.monk_base import (
    MonkLevel1,
    MonkLevel2,
    MonkLevel3,
)
from character_content.classes.subclasses_2024.monk_elements import (
    MonkElementsCustomStarterClassArgs,
    MonkElementsLevel3,
)
from rules.abilities import Ability, Skill
from character_content.features.character_feats import backgrounds, origin_feats
from character_content.features.species_features import goliath_features
from character_content.species import goliath
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.tool_proficiencies.proficiencies import Drum


def get_starter_class_builder():
    monk_level = 3
    return StarterClassBuilder(
        non_generic_arguments=MonkElementsCustomStarterClassArgs(
            skills=[
                Skill.ATHLETICS,
                Skill.INSIGHT,
            ],
            monk_level=monk_level,
            unarmed_strike=Ability.DEXTERITY,
        ),
        base_class_level=monk_level,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        # Base array: STR 12, DEX 15, CON 14, INT 8, WIS 13, CHA 10
        # After background bonus (DEX +2, WIS +1): STR 12, DEX 17, CON 14, INT 8, WIS 14, CHA 10
        abilities=StandardArrayAbilityScores(
            strength=12,
            dexterity=15,
            constitution=14,
            intelligence=8,
            wisdom=13,
            charisma=10,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.DEXTERITY, 2),
                (Ability.WISDOM, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.ACROBATICS,
                Skill.PERCEPTION,
            ]
        ),
        add_default_equipment=True,
        origin_feat=origin_feats.TavernBrawler(),
        armor=[],
        weapons=[],
        tool_proficiencies=[Drum()],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: MonkLevel1(),
                2: MonkLevel2(),
                3: MonkLevel3(),
            },
            subclass_features_by_level={
                3: MonkElementsLevel3(),
            },
        ),
    )


class Y2024MonkElementsKragStormfistCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Krag Stormfist",
            starter_class_builder=get_starter_class_builder(),
            species_builder=goliath.GoliathSpeciesBuilder(
                giant_ancestry_type=goliath_features.GiantAncestryType.STONE_GIANT,
            ),
        )
