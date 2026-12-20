"""Example build: Paladin Oath of the Ancients."""

from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.paladin_base import (
    PaladinLevel1,
    PaladinLevel2,
    PaladinLevel3,
)
from character_content.classes.subclasses_2024.paladin_ancients import (
    PaladinAncientsLevel3,
    PaladinAncientsCustomStarterClassArgs,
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
        non_generic_arguments=PaladinAncientsCustomStarterClassArgs(
            skills=[
                Skill.ATHLETICS,
                Skill.INSIGHT,
            ],
        ),
        base_class_level=3,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=15,
            dexterity=13,
            constitution=12,
            intelligence=8,
            wisdom=14,
            charisma=10,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.WISDOM, 2),
                (Ability.CHARISMA, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.RELIGION,
                Skill.NATURE,
            ]
        ),
        add_default_equipment=True,
        origin_feat=origin_feats.Alert(),
        armor=[],
        weapons=[
            weapons.Longsword(ability=Ability.STRENGTH),
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: PaladinLevel1(
                    weapon_mastery_1=weapons.Longsword(),
                    weapon_mastery_2=weapons.Handaxe(),
                    spell_1=Spells.ShieldOfFaith,
                    spell_2=Spells.Command,
                ),
                2: PaladinLevel2(
                    fighting_style=fighting_styles.Dueling(),
                    spell=Spells.Bless,
                ),
                3: PaladinLevel3(
                    spell=Spells.Heroism,
                ),
            },
            subclass_features_by_level={
                3: PaladinAncientsLevel3(),
            },
        ),
        replace_spells={},
    )


class Y2024PaladinAncientsSylvanaGreenwardCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Sylvana Greenward",
            starter_class_builder=get_starter_class_builder(),
            species_builder=elf.ElfSpeciesBuilder(
                elven_lineage=ElvenLineage.WOOD_ELF,
                skill_proficiency=Skill.PERCEPTION,
            ),
        )
