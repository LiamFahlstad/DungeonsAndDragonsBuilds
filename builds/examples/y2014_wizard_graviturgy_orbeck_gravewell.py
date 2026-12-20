"""Example build: Wizard School of Graviturgy (2014 rules). Demonstrates the subclass through level 14."""

from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.wizard_base import (
    WizardLevel1,
    WizardLevel2,
    WizardLevel3,
    WizardLevel4,
    WizardLevel5,
    WizardLevel6,
    WizardLevel7,
    WizardLevel8,
    WizardLevel9,
    WizardLevel10,
    WizardLevel11,
    WizardLevel12,
    WizardLevel13,
    WizardLevel14,
)
from character_content.classes.subclasses_2014.wizard_graviturgy import (
    WizardGraviturgyLevel3,
    WizardGraviturgyLevel6,
    WizardGraviturgyLevel10,
    WizardGraviturgyLevel14,
    WizardGraviturgyCustomStarterClassArgs,
)
from rules.abilities import Ability, Skill
from character_content.features.character_feats import (
    backgrounds,
    general_feats,
    origin_feats,
)
from character_content.species import gnome
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=WizardGraviturgyCustomStarterClassArgs(
            skills=[
                Skill.ARCANA,
                Skill.INVESTIGATION,
            ],
        ),
        base_class_level=14,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=8,
            dexterity=14,
            constitution=13,
            intelligence=15,
            wisdom=10,
            charisma=12,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.INTELLIGENCE, 2),
                (Ability.CONSTITUTION, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.RELIGION,
                Skill.PERCEPTION,
            ]
        ),
        add_default_equipment=True,
        origin_feat=origin_feats.Alert(),
        armor=[],
        weapons=[],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: WizardLevel1(
                    cantrip_1=Spells.FireBolt,
                    cantrip_2=Spells.MageHand,
                    cantrip_3=Spells.Prestidigitation,
                    spell_1=Spells.Shield,
                    spell_2=Spells.MageArmor,
                    spell_3=Spells.Alarm,
                    spell_4=Spells.DetectMagic,
                ),
                2: WizardLevel2(
                    skill_expertise=Skill.ARCANA,
                    spell=Spells.FeatherFall,
                ),
                3: WizardLevel3(
                    spell=Spells.Levitate,
                ),
                4: WizardLevel4(
                    general_feat=general_feats.AbilityScoreImprovement(
                        bonuses=[
                            (Ability.INTELLIGENCE, 2),
                        ]
                    ),
                    cantrip=Spells.RayOfFrost,
                    spell=Spells.MagicWeapon,
                ),
                5: WizardLevel5(
                    spell_1=Spells.Fly,
                    spell_2=Spells.Counterspell,
                ),
                6: WizardLevel6(
                    spell=Spells.Haste,
                ),
                7: WizardLevel7(
                    spell=Spells.Banishment,
                ),
                8: WizardLevel8(
                    general_feat=general_feats.AbilityScoreImprovement(
                        bonuses=[
                            (Ability.INTELLIGENCE, 2),
                        ]
                    ),
                    spell=Spells.Stoneskin,
                ),
                9: WizardLevel9(
                    spell_1=Spells.WallOfForce,
                    spell_2=Spells.Telekinesis,
                ),
                10: WizardLevel10(
                    cantrip=Spells.Frostbite,
                    spell=Spells.WallOfStone,
                ),
                11: WizardLevel11(
                    spell=Spells.GlobeOfInvulnerability,
                ),
                12: WizardLevel12(
                    general_feat=general_feats.AbilityScoreImprovement(
                        bonuses=[
                            (Ability.CONSTITUTION, 2),
                        ]
                    ),
                ),
                13: WizardLevel13(
                    spell=Spells.ReverseGravity,
                ),
                14: WizardLevel14(
                    spell=Spells.Simulacrum,
                ),
            },
            subclass_features_by_level={
                3: WizardGraviturgyLevel3(),
                6: WizardGraviturgyLevel6(),
                10: WizardGraviturgyLevel10(),
                14: WizardGraviturgyLevel14(),
            },
        ),
        replace_spells={},
    )


class Y2014WizardGraviturgyOrbeckGravewellCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Orbeck Gravewell",
            starter_class_builder=get_starter_class_builder(),
            species_builder=gnome.RockGnomeSpeciesBuilder(),
        )
