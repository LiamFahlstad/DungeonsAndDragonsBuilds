"""Example build: Ranger Fey Wanderer."""

from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.ranger_base import (
    RangerLevel1,
    RangerLevel2,
    RangerLevel3,
)
from character_content.classes.subclasses_2024.ranger_fey_wanderer import (
    RangerFeyWandererLevel3,
    RangerFeyWandererCustomStarterClassArgs,
)
from rules.abilities import Ability, Skill
from character_content.features.character_feats import backgrounds, origin_feats
from character_content.features.combat_features import fighting_styles
from character_content.items import weapons
from character_content.species import elf
from character_content.species.elf import ElvenLineage
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=RangerFeyWandererCustomStarterClassArgs(
            skills=[
                Skill.INSIGHT,
                Skill.PERCEPTION,
                Skill.STEALTH,
            ],
        ),
        base_class_level=3,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=8,
            dexterity=15,
            constitution=12,
            intelligence=10,
            wisdom=14,
            charisma=13,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.DEXTERITY, 1),
                (Ability.CHARISMA, 2),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.ACROBATICS,
                Skill.DECEPTION,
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
                    weapon_mastery_2=weapons.Dagger(),
                    spell_1=Spells.EnsnaringStrike,
                    spell_2=Spells.Goodberry,
                ),
                2: RangerLevel2(
                    skill_expertise=Skill.INSIGHT,
                    fighting_style=fighting_styles.Archery(),
                    spell=Spells.AnimalFriendship,
                ),
                3: RangerLevel3(
                    spell=Spells.DetectMagic,
                ),
            },
            subclass_features_by_level={
                3: RangerFeyWandererLevel3(skill=Skill.PERSUASION),
            },
        ),
        replace_spells={},
    )


class Y2024RangerFeyWandererAlderMistwalkerCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Alder Mistwalker",
            starter_class_builder=get_starter_class_builder(),
            species_builder=elf.ElfSpeciesBuilder(
                elven_lineage=ElvenLineage.WOOD_ELF,
                skill_proficiency=Skill.SURVIVAL,
            ),
        )
