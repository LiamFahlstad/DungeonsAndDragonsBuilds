"""Example build: Wizard Order of Scribes (2014 rules). Demonstrates the subclass through level 14."""

from Builds.CharacterBuilder import CharacterBuilder
from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.ClassBuilder import StarterClassBuilder
from CharacterContent.Classes.BaseClasses.WizardBase import (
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
from CharacterContent.Classes.SubClasses2014.WizardOrderOfScribes import (
    WizardOrderOfScribesLevel3,
    WizardOrderOfScribesLevel6,
    WizardOrderOfScribesLevel10,
    WizardOrderOfScribesLevel14,
    WizardOrderOfScribesCustomStarterClassArgs,
)
from core.definitions import Ability, Skill
from CharacterContent.Features.CharacterFeats import (
    Backgrounds,
    GeneralFeats,
    OriginFeats,
)
from CharacterContent.Species import Gnome
from model.ability_scores import StandardArrayAbilityScores
from CharacterContent.Spells import SpellClasses as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=WizardOrderOfScribesCustomStarterClassArgs(
            skills=[
                Skill.ARCANA,
                Skill.HISTORY,
            ],
        ),
        base_class_level=14,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=8,
            dexterity=12,
            constitution=14,
            intelligence=15,
            wisdom=13,
            charisma=10,
        ),
        background_ability_bonuses=Backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.INTELLIGENCE, 2),
                (Ability.CONSTITUTION, 1),
            ]
        ),
        background_skill_proficiencies=Backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.RELIGION,
                Skill.PERCEPTION,
            ]
        ),
        add_default_equipment=True,
        origin_feat=OriginFeats.Alert(),
        armor=[],
        weapons=[],
        base_class_level_features=ClassBuilder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: WizardLevel1(
                    cantrip_1=Spells.FireBolt,
                    cantrip_2=Spells.MageHand,
                    cantrip_3=Spells.Prestidigitation,
                    spell_1=Spells.Shield,
                    spell_2=Spells.MageArmor,
                    spell_3=Spells.Identify,
                    spell_4=Spells.DetectMagic,
                ),
                2: WizardLevel2(
                    skill_expertise=Skill.ARCANA,
                    spell=Spells.ComprehendLanguages,
                ),
                3: WizardLevel3(
                    spell=Spells.MirrorImage,
                ),
                4: WizardLevel4(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        bonuses=[
                            (Ability.INTELLIGENCE, 2),
                        ]
                    ),
                    cantrip=Spells.RayOfFrost,
                    spell=Spells.ArcaneLock,
                ),
                5: WizardLevel5(
                    spell_1=Spells.Counterspell,
                    spell_2=Spells.DispelMagic,
                ),
                6: WizardLevel6(
                    spell=Spells.Fireball,
                ),
                7: WizardLevel7(
                    spell=Spells.Banishment,
                ),
                8: WizardLevel8(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        bonuses=[
                            (Ability.INTELLIGENCE, 2),
                        ]
                    ),
                    spell=Spells.Stoneskin,
                ),
                9: WizardLevel9(
                    spell_1=Spells.WallOfForce,
                    spell_2=Spells.ConeOfCold,
                ),
                10: WizardLevel10(
                    cantrip=Spells.Frostbite,
                    spell=Spells.WallOfStone,
                ),
                11: WizardLevel11(
                    spell=Spells.GlobeOfInvulnerability,
                ),
                12: WizardLevel12(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        bonuses=[
                            (Ability.CONSTITUTION, 2),
                        ]
                    ),
                ),
                13: WizardLevel13(
                    spell=Spells.PlaneShift,
                ),
                14: WizardLevel14(
                    spell=Spells.Simulacrum,
                ),
            },
            subclass_features_by_level={
                3: WizardOrderOfScribesLevel3(),
                6: WizardOrderOfScribesLevel6(),
                10: WizardOrderOfScribesLevel10(),
                14: WizardOrderOfScribesLevel14(),
            },
        ),
        replace_spells={},
    )


class Y2014WizardOrderOfScribesQuillonInkboundCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Quillon Inkbound",
            starter_class_builder=get_starter_class_builder(),
            species_builder=Gnome.RockGnomeSpeciesBuilder(),
        )
