"""Example build: Ranger Fey Wanderer."""

from Builds.CharacterBuilder import CharacterBuilder
from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.ClassBuilder import StarterClassBuilder
from CharacterContent.Classes.BaseClasses.RangerBase import (
    RangerLevel1,
    RangerLevel2,
    RangerLevel3,
)
from CharacterContent.Classes.SubClasses2024.RangerFeyWanderer import (
    RangerFeyWandererLevel3,
    RangerFeyWandererCustomStarterClassArgs,
)
from core.definitions import Ability, Skill
from CharacterContent.Features.CharacterFeats import Backgrounds, OriginFeats
from CharacterContent.Features.CombatFeatures import FightingStyles
from CharacterContent.Items import Weapons
from CharacterContent.Species import Elf
from CharacterContent.Species.Elf import ElvenLineage
from model.ability_scores import StandardArrayAbilityScores
from CharacterContent.Spells import SpellClasses as Spells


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
        background_ability_bonuses=Backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.DEXTERITY, 1),
                (Ability.CHARISMA, 2),
            ]
        ),
        background_skill_proficiencies=Backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.ACROBATICS,
                Skill.DECEPTION,
            ]
        ),
        add_default_equipment=True,
        origin_feat=OriginFeats.Alert(),
        armor=[],
        weapons=[],
        base_class_level_features=ClassBuilder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: RangerLevel1(
                    weapon_mastery_1=Weapons.Longbow(),
                    weapon_mastery_2=Weapons.Dagger(),
                    spell_1=Spells.EnsnaringStrike,
                    spell_2=Spells.Goodberry,
                ),
                2: RangerLevel2(
                    skill_expertise=Skill.INSIGHT,
                    fighting_style=FightingStyles.Archery(),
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
            species_builder=Elf.ElfSpeciesBuilder(
                elven_lineage=ElvenLineage.WOOD_ELF,
                skill_proficiency=Skill.SURVIVAL,
            ),
        )
