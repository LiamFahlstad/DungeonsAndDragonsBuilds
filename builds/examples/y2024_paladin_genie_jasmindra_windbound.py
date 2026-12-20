"""Example build: Paladin Oath of Genies."""

from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.paladin_base import (
    PaladinLevel1,
    PaladinLevel2,
    PaladinLevel3,
)
from character_content.classes.subclasses_2024.paladin_genies import (
    PaladinGeniesLevel3,
    PaladinGeniesCustomStarterClassArgs,
)
from rules.abilities import Ability, Skill
from character_content.features.character_feats import backgrounds, origin_feats
from character_content.features.combat_features import fighting_styles
from character_content.items import weapons
from character_content.features.species_features.dragonborn_features import DragonColor
from character_content.species import dragonborn
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=PaladinGeniesCustomStarterClassArgs(
            skills=[
                Skill.ATHLETICS,
                Skill.INSIGHT,
            ],
        ),
        base_class_level=3,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=13,
            dexterity=10,
            constitution=14,
            intelligence=8,
            wisdom=12,
            charisma=15,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.CONSTITUTION, 2),
                (Ability.CHARISMA, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.PERSUASION,
                Skill.DECEPTION,
            ]
        ),
        add_default_equipment=True,
        origin_feat=origin_feats.MagicInitiateWizard(
            cantrip_1=Spells.FireBolt,
            cantrip_2=Spells.MageHand,
            spell=Spells.Shield,
            spell_casting_ability=Ability.CHARISMA,
        ),
        armor=[],
        weapons=[
            weapons.Longsword(ability=Ability.STRENGTH),
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: PaladinLevel1(
                    weapon_mastery_1=weapons.Longsword(),
                    weapon_mastery_2=weapons.Dagger(),
                    spell_1=Spells.CompelledDuel,
                    spell_2=Spells.SearingSmite,
                ),
                2: PaladinLevel2(
                    fighting_style=fighting_styles.Defense(),
                    spell=Spells.Bless,
                ),
                3: PaladinLevel3(
                    spell=Spells.CureWounds,
                ),
            },
            subclass_features_by_level={
                3: PaladinGeniesLevel3(skill=Skill.INTIMIDATION),
            },
        ),
        replace_spells={},
    )


class Y2024PaladinGenieJasmindraWindboundCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Jasmindra Windbound",
            starter_class_builder=get_starter_class_builder(),
            species_builder=dragonborn.DragonbornSpeciesBuilder(
                dragon_ancestry_color=DragonColor.GOLD,
            ),
        )
