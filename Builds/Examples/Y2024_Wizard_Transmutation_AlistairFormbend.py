"""Example build: Wizard School of Transmutation. Built to character level 20 to exercise every subclass feature."""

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
    WizardLevel15,
    WizardLevel16,
    WizardLevel17,
    WizardLevel18,
    WizardLevel19,
    WizardLevel20,
)
from CharacterContent.Classes.SubClasses2024.WizardTransmuter import (
    WizardTransmuterCustomStarterClassArgs,
    WizardTransmuterLevel3,
    WizardTransmuterLevel5,
    WizardTransmuterLevel6,
    WizardTransmuterLevel7,
    WizardTransmuterLevel9,
    WizardTransmuterLevel10,
    WizardTransmuterLevel11,
    WizardTransmuterLevel13,
    WizardTransmuterLevel14,
    WizardTransmuterLevel15,
    WizardTransmuterLevel17,
)
from core.definitions import Ability, Skill
from CharacterContent.Features.CharacterFeats import (
    Backgrounds,
    EpicBoon,
    GeneralFeats,
    OriginFeats,
)
from CharacterContent.Items import Weapons
from CharacterContent.Species import Gnome
from model.ability_scores import StandardArrayAbilityScores
from CharacterContent.Spells import SpellClasses as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=WizardTransmuterCustomStarterClassArgs(
            skills=[
                Skill.ARCANA,
                Skill.INVESTIGATION,
            ],
        ),
        base_class_level=20,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=8,
            dexterity=13,
            constitution=14,
            intelligence=15,
            wisdom=12,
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
                Skill.PERCEPTION,
                Skill.SLEIGHT_OF_HAND,
            ]
        ),
        add_default_equipment=True,
        origin_feat=OriginFeats.Tough(),
        armor=[],
        weapons=[
            Weapons.Quarterstaff(ability=Ability.INTELLIGENCE),
        ],
        base_class_level_features=ClassBuilder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: WizardLevel1(
                    cantrip_1=Spells.FireBolt,
                    cantrip_2=Spells.MageHand,
                    cantrip_3=Spells.Prestidigitation,
                    spell_1=Spells.MageArmor,
                    spell_2=Spells.Shield,
                    spell_3=Spells.MagicMissile,
                    spell_4=Spells.FeatherFall,
                ),
                2: WizardLevel2(
                    skill_expertise=Skill.ARCANA,
                    spell=Spells.FindFamiliar,
                ),
                3: WizardLevel3(
                    spell=Spells.MirrorImage,
                ),
                4: WizardLevel4(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        [(Ability.INTELLIGENCE, 2)]
                    ),
                    cantrip=Spells.RayOfFrost,
                    spell=Spells.MistyStep,
                ),
                5: WizardLevel5(
                    spell_1=Spells.Counterspell,
                    spell_2=Spells.Haste,
                ),
                6: WizardLevel6(
                    spell=Spells.DispelMagic,
                ),
                7: WizardLevel7(
                    spell=Spells.DimensionDoor,
                ),
                8: WizardLevel8(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        [(Ability.CONSTITUTION, 2)]
                    ),
                    spell=Spells.Banishment,
                ),
                9: WizardLevel9(
                    spell_1=Spells.WallOfForce,
                    spell_2=Spells.Cloudkill,
                ),
                10: WizardLevel10(
                    cantrip=Spells.ShockingGrasp,
                    spell=Spells.TeleportationCircle,
                ),
                11: WizardLevel11(
                    spell=Spells.ChainLightning,
                ),
                12: WizardLevel12(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        [
                            (Ability.INTELLIGENCE, 1),
                            (Ability.CONSTITUTION, 1),
                        ]
                    ),
                ),
                13: WizardLevel13(
                    spell=Spells.Teleport,
                ),
                14: WizardLevel14(
                    spell=Spells.Forcecage,
                ),
                15: WizardLevel15(
                    spell=Spells.DominateMonster,
                ),
                16: WizardLevel16(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        [(Ability.INTELLIGENCE, 2)]
                    ),
                    spell_1=Spells.AntimagicField,
                    spell_2=Spells.MindBlank,
                ),
                17: WizardLevel17(
                    spell=Spells.MeteorSwarm,
                ),
                18: WizardLevel18(
                    spell=Spells.Foresight,
                ),
                19: WizardLevel19(
                    epic_boon=EpicBoon.DummyEpicBoon(),
                    spell=Spells.Wish,
                ),
                20: WizardLevel20(
                    spell=Spells.TimeStop,
                ),
            },
            subclass_features_by_level={
                3: WizardTransmuterLevel3(
                    spell_1=Spells.ExpeditiousRetreat,
                    spell_2=Spells.EnlargeReduce,
                ),
                5: WizardTransmuterLevel5(
                    spell=Spells.Fly,
                ),
                6: WizardTransmuterLevel6(),
                7: WizardTransmuterLevel7(
                    spell=Spells.Stoneskin,
                ),
                9: WizardTransmuterLevel9(
                    spell=Spells.Telekinesis,
                ),
                10: WizardTransmuterLevel10(),
                11: WizardTransmuterLevel11(
                    spell=Spells.TensersTransformation,
                ),
                13: WizardTransmuterLevel13(
                    spell=Spells.ReverseGravity,
                ),
                14: WizardTransmuterLevel14(),
                15: WizardTransmuterLevel15(
                    spell=Spells.ControlWeather,
                ),
                17: WizardTransmuterLevel17(
                    spell=Spells.TruePolymorph,
                ),
            },
        ),
    )


class Y2024WizardTransmutationAlistairFormbendCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Alistair Formbend",
            starter_class_builder=get_starter_class_builder(),
            species_builder=Gnome.RockGnomeSpeciesBuilder(),
        )
