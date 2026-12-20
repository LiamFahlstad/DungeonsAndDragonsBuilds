"""Example build: Paladin Oath of Vengeance. Adapted from an optimized reference build to demonstrate this subclass."""

from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.paladin_base import (
    PaladinLevel1,
    PaladinLevel2,
    PaladinLevel3,
)
from character_content.classes.subclasses_2024.paladin_vengeance import (
    PaladinVengeanceCustomStarterClassArgs,
    PaladinVengeanceLevel3,
)
from rules.abilities import Ability, Skill
from character_content.features.character_feats import backgrounds, origin_feats
from character_content.features.combat_features import fighting_styles
from character_content.items import weapons
from character_content.species import human
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=PaladinVengeanceCustomStarterClassArgs(
            skills=[
                Skill.ATHLETICS,
                Skill.INSIGHT,
            ],
        ),
        base_class_level=3,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=13,
            dexterity=8,
            constitution=15,
            intelligence=10,
            wisdom=12,
            charisma=14,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.CONSTITUTION, 1),
                (Ability.CHARISMA, 2),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.INTIMIDATION,
                Skill.PERSUASION,
            ]
        ),
        add_default_equipment=True,
        origin_feat=origin_feats.Tough(),
        armor=[],
        weapons=[
            weapons.Morningstar(ability=Ability.CHARISMA),
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: PaladinLevel1(
                    weapon_mastery_1=weapons.Handaxe(),
                    weapon_mastery_2=weapons.Morningstar(),
                    spell_1=Spells.ShieldOfFaith,
                    spell_2=Spells.ThunderousSmite,
                ),
                2: PaladinLevel2(
                    fighting_style=fighting_styles.Defense(),
                    spell=Spells.CompelledDuel,
                ),
                3: PaladinLevel3(
                    spell=Spells.Bless,
                ),
            },
            subclass_features_by_level={
                3: PaladinVengeanceLevel3(),
            },
        ),
        replace_spells={},
    )


class Y2024PaladinVengeanceSeraphineWrathboundCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Seraphine Wrathbound",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.DECEPTION,
                origin_feat=origin_feats.MagicInitiateWizard(
                    cantrip_1=Spells.TrueStrike,
                    cantrip_2=Spells.BladeWard,
                    spell=Spells.Shield,
                    spell_casting_ability=Ability.CHARISMA,
                ),
            ),
        )
