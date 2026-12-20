"""Example build: Ranger Drakewarden (2014 rules). Demonstrates the subclass up through level 17."""

from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.ranger_base import (
    RangerLevel1,
    RangerLevel2,
    RangerLevel3,
    RangerLevel4,
    RangerLevel5,
    RangerLevel6,
    RangerLevel7,
    RangerLevel8,
    RangerLevel9,
    RangerLevel10,
    RangerLevel11,
    RangerLevel12,
    RangerLevel13,
    RangerLevel14,
    RangerLevel15,
    RangerLevel16,
    RangerLevel17,
)
from character_content.classes.subclasses_2014.ranger_drakewarden import (
    RangerDrakewardenLevel3,
    RangerDrakewardenLevel7,
    RangerDrakewardenLevel11,
    RangerDrakewardenLevel15,
    RangerDrakewardenCustomStarterClassArgs,
)
from rules.abilities import Ability, Skill
from rules.damage import DamageType
from character_content.features.character_feats import (
    backgrounds,
    general_feats,
    origin_feats,
)
from character_content.features.combat_features import fighting_styles
from character_content.items import weapons
from character_content.species import human
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=RangerDrakewardenCustomStarterClassArgs(
            skills=[
                Skill.ANIMAL_HANDLING,
                Skill.ATHLETICS,
                Skill.NATURE,
            ],
        ),
        base_class_level=17,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=12,
            dexterity=14,
            constitution=13,
            intelligence=8,
            wisdom=15,
            charisma=10,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.WISDOM, 2),
                (Ability.CONSTITUTION, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.SURVIVAL,
                Skill.ARCANA,
            ]
        ),
        add_default_equipment=True,
        origin_feat=origin_feats.Tough(),
        armor=[],
        weapons=[],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: RangerLevel1(
                    weapon_mastery_1=weapons.Longbow(),
                    weapon_mastery_2=weapons.Scimitar(),
                    spell_1=Spells.CureWounds,
                    spell_2=Spells.EnsnaringStrike,
                ),
                2: RangerLevel2(
                    skill_expertise=Skill.ANIMAL_HANDLING,
                    fighting_style=fighting_styles.Dueling(),
                    spell=Spells.Longstrider,
                ),
                3: RangerLevel3(
                    spell=Spells.Goodberry,
                ),
                4: RangerLevel4(
                    general_feat=general_feats.AbilityScoreImprovement(
                        bonuses=[
                            (Ability.WISDOM, 1),
                            (Ability.CONSTITUTION, 1),
                        ]
                    ),
                    spell=Spells.Entangle,
                ),
                5: RangerLevel5(
                    spell=Spells.Barkskin,
                ),
                6: RangerLevel6(),
                7: RangerLevel7(
                    spell=Spells.SpikeGrowth,
                ),
                8: RangerLevel8(
                    general_feat=general_feats.AbilityScoreImprovement(
                        bonuses=[
                            (Ability.WISDOM, 1),
                            (Ability.STRENGTH, 1),
                        ]
                    ),
                ),
                9: RangerLevel9(
                    skill_expertise_1=Skill.ATHLETICS,
                    skill_expertise_2=Skill.NATURE,
                    spell_1=Spells.ConjureAnimals,
                    spell_2=Spells.LesserRestoration,
                ),
                10: RangerLevel10(),
                11: RangerLevel11(
                    spell=Spells.LightningArrow,
                ),
                12: RangerLevel12(
                    general_feat=general_feats.AbilityScoreImprovement(
                        bonuses=[
                            (Ability.WISDOM, 1),
                            (Ability.CONSTITUTION, 1),
                        ]
                    ),
                ),
                13: RangerLevel13(
                    spell=Spells.LocateCreature,
                ),
                14: RangerLevel14(),
                15: RangerLevel15(
                    spell=Spells.GuardianOfNature,
                ),
                16: RangerLevel16(
                    general_feat=general_feats.AbilityScoreImprovement(
                        bonuses=[
                            (Ability.WISDOM, 1),
                            (Ability.STRENGTH, 1),
                        ]
                    ),
                ),
                17: RangerLevel17(
                    spell_1=Spells.GustOfWind,
                    spell_2=Spells.WaterWalk,
                ),
            },
            subclass_features_by_level={
                3: RangerDrakewardenLevel3(
                    damage_type=DamageType.FIRE,
                    language="Ignan",
                ),
                7: RangerDrakewardenLevel7(),
                11: RangerDrakewardenLevel11(),
                15: RangerDrakewardenLevel15(),
            },
        ),
        replace_spells={},
    )


class Y2014RangerDrakewardenWyrmhildScalebornCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Wyrmhild Scaleborn",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.INSIGHT,
                origin_feat=origin_feats.Alert(),
            ),
        )
