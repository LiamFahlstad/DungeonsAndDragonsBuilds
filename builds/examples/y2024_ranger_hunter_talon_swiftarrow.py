"""Example build: Ranger Hunter."""

from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.ranger_base import (
    RangerLevel1,
    RangerLevel2,
    RangerLevel3,
)
from character_content.classes.subclasses_2024.ranger_hunter import (
    ColossusSlayerChoice,
    RangerHunterLevel3,
    RangerHunterCustomStarterClassArgs,
)
from rules.abilities import Ability, Skill
from character_content.features.character_feats import backgrounds
from character_content.features.character_feats import origin_feats
from character_content.features.character_feats import (
    origin_feats as SpeciesOriginFeats,
)
from character_content.features.combat_features import fighting_styles
from character_content.items import weapons
from character_content.species import human
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=RangerHunterCustomStarterClassArgs(
            skills=[
                Skill.ANIMAL_HANDLING,
                Skill.PERCEPTION,
                Skill.SURVIVAL,
            ],
        ),
        base_class_level=3,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=14,
            dexterity=15,
            constitution=13,
            intelligence=8,
            wisdom=12,
            charisma=10,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.DEXTERITY, 1),
                (Ability.WISDOM, 2),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.ACROBATICS,
                Skill.NATURE,
            ]
        ),
        add_default_equipment=True,
        origin_feat=origin_feats.Alert(),
        armor=[],
        weapons=[],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: RangerLevel1(
                    weapon_mastery_1=weapons.Longbow(),
                    weapon_mastery_2=weapons.Shortsword(),
                    spell_1=Spells.EnsnaringStrike,
                    spell_2=Spells.FogCloud,
                ),
                2: RangerLevel2(
                    skill_expertise=Skill.SURVIVAL,
                    fighting_style=fighting_styles.Archery(),
                    spell=Spells.Entangle,
                ),
                3: RangerLevel3(
                    spell=Spells.AnimalFriendship,
                ),
            },
            subclass_features_by_level={
                3: RangerHunterLevel3(
                    hunters_prey=ColossusSlayerChoice(),
                ),
            },
        ),
        replace_spells={},
    )


class Y2024RangerHunterTalonSwiftarrowCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Talon Swiftarrow",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                origin_feat=SpeciesOriginFeats.Tough(),
                skill_proficiency=Skill.SLEIGHT_OF_HAND,
            ),
        )
