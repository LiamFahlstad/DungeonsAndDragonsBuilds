"""Example build: Ranger Hollow Warden."""

from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.ranger_base import (
    RangerLevel1,
    RangerLevel2,
    RangerLevel3,
)
from character_content.classes.subclasses_2024.ranger_hollow_warden import (
    RangerHollowWardenCustomStarterClassArgs,
    RangerHollowWardenLevel3,
)
from rules.abilities import Ability, Skill
from character_content.features.character_feats import backgrounds, origin_feats
from character_content.features.combat_features import fighting_styles
from character_content.items import weapons
from character_content.species import orc
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=RangerHollowWardenCustomStarterClassArgs(
            skills=[
                Skill.ATHLETICS,
                Skill.NATURE,
                Skill.PERCEPTION,
            ],
        ),
        base_class_level=3,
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
                Skill.ANIMAL_HANDLING,
                Skill.SURVIVAL,
            ]
        ),
        add_default_equipment=True,
        origin_feat=origin_feats.Tough(),
        armor=[],
        weapons=[],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: RangerLevel1(
                    weapon_mastery_1=weapons.Greataxe(),
                    weapon_mastery_2=weapons.Shortsword(),
                    spell_1=Spells.FogCloud,
                    spell_2=Spells.Goodberry,
                ),
                2: RangerLevel2(
                    skill_expertise=Skill.SURVIVAL,
                    fighting_style=fighting_styles.Dueling(),
                    spell=Spells.Entangle,
                ),
                3: RangerLevel3(
                    spell=Spells.AnimalFriendship,
                ),
            },
            subclass_features_by_level={
                3: RangerHollowWardenLevel3(),
            },
        ),
        replace_spells={},
    )


class Y2024RangerHollowWardenBrambleHollowguardCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Bramble Hollowguard",
            starter_class_builder=get_starter_class_builder(),
            species_builder=orc.OrcSpeciesBuilder(),
        )
