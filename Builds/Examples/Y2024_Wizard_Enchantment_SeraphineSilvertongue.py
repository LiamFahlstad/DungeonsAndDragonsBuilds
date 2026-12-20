"""Example build: Wizard Enchanter. Built to character level 20 to exercise every subclass feature."""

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
from CharacterContent.Classes.SubClasses2024.WizardEnchanter import (
    WizardEnchanterCustomStarterClassArgs,
    WizardEnchanterLevel3,
    WizardEnchanterLevel5,
    WizardEnchanterLevel6,
    WizardEnchanterLevel7,
    WizardEnchanterLevel9,
    WizardEnchanterLevel10,
    WizardEnchanterLevel11,
    WizardEnchanterLevel13,
    WizardEnchanterLevel14,
    WizardEnchanterLevel15,
    WizardEnchanterLevel17,
)
from core.definitions import Ability, Skill
from CharacterContent.Features.CharacterFeats import (
    Backgrounds,
    EpicBoon,
    GeneralFeats,
    OriginFeats,
)
from CharacterContent.Items import Weapons
from CharacterContent.Species import Elf
from model.ability_scores import StandardArrayAbilityScores
from CharacterContent.Spells import SpellClasses as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=WizardEnchanterCustomStarterClassArgs(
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
                3: WizardEnchanterLevel3(
                    skill=Skill.PERSUASION,
                    spell_1=Spells.Sleep,
                    spell_2=Spells.HoldPerson,
                ),
                5: WizardEnchanterLevel5(
                    spell=Spells.EnemiesAbound,
                ),
                6: WizardEnchanterLevel6(),
                7: WizardEnchanterLevel7(
                    spell=Spells.CharmMonster,
                ),
                9: WizardEnchanterLevel9(
                    spell=Spells.DominatePerson,
                ),
                10: WizardEnchanterLevel10(),
                11: WizardEnchanterLevel11(
                    spell=Spells.MassSuggestion,
                ),
                13: WizardEnchanterLevel13(
                    spell=Spells.PowerWordPain,
                ),
                14: WizardEnchanterLevel14(),
                15: WizardEnchanterLevel15(
                    spell=Spells.Feeblemind,
                ),
                17: WizardEnchanterLevel17(
                    spell=Spells.PowerWordKill,
                ),
            },
        ),
    )


class Y2024WizardEnchantmentSeraphineSilvertongueCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Seraphine Silvertongue",
            starter_class_builder=get_starter_class_builder(),
            species_builder=Elf.ElfSpeciesBuilder(
                elven_lineage=Elf.ElvenLineage.HIGH_ELF,
                skill_proficiency=Skill.INSIGHT,
            ),
        )
