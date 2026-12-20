"""Example build: Paladin Oath of Glory. Adapted from an optimized reference build to demonstrate this subclass."""

from Builds.CharacterBuilder import CharacterBuilder
from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.ClassBuilder import StarterClassBuilder
from CharacterContent.Classes.BaseClasses.PaladinBase import (
    PaladinLevel1,
    PaladinLevel2,
    PaladinLevel3,
    PaladinLevel4,
    PaladinLevel5,
    PaladinLevel6,
    PaladinLevel7,
    PaladinLevel8,
    PaladinLevel9,
    PaladinLevel10,
    PaladinLevel11,
    PaladinLevel12,
    PaladinLevel13,
    PaladinLevel14,
    PaladinLevel15,
    PaladinLevel16,
    PaladinLevel17,
    PaladinLevel18,
    PaladinLevel19,
    PaladinLevel20,
)
from CharacterContent.Classes.SubClasses2024.PaladinGlory import (
    PaladinGloryCustomStarterClassArgs,
    PaladinGloryLevel3,
    PaladinGloryLevel5,
    PaladinGloryLevel7,
    PaladinGloryLevel9,
    PaladinGloryLevel13,
    PaladinGloryLevel15,
    PaladinGloryLevel17,
    PaladinGloryLevel20,
)
from core.definitions import Ability, Skill
from CharacterContent.Features.CharacterFeats import (
    Backgrounds,
    EpicBoon,
    GeneralFeats,
    OriginFeats,
)
from CharacterContent.Features.CombatFeatures import FightingStyles
from CharacterContent.Items import Weapons
from CharacterContent.Species import Human
from model.ability_scores import StandardArrayAbilityScores
from CharacterContent.Spells import SpellClasses as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=PaladinGloryCustomStarterClassArgs(
            skills=[
                Skill.ATHLETICS,
                Skill.MEDICINE,
            ],
        ),
        base_class_level=20,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=13,
            dexterity=10,
            constitution=15,
            intelligence=12,
            wisdom=8,
            charisma=14,
        ),
        background_ability_bonuses=Backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.CONSTITUTION, 2),
                (Ability.CHARISMA, 1),
            ]
        ),
        background_skill_proficiencies=Backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.INTIMIDATION,
                Skill.PERSUASION,
            ]
        ),
        add_default_equipment=True,
        origin_feat=OriginFeats.Tough(),
        armor=[],
        weapons=[],
        base_class_level_features=ClassBuilder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: PaladinLevel1(
                    weapon_mastery_1=Weapons.Handaxe(),
                    weapon_mastery_2=Weapons.LightHammer(),
                    spell_1=Spells.DetectPoisonAndDisease,
                    spell_2=Spells.DivineFavor,
                ),
                2: PaladinLevel2(
                    fighting_style=FightingStyles.TwoWeaponFighting(),
                    spell=Spells.ShieldOfFaith,
                ),
                3: PaladinLevel3(
                    spell=Spells.Bless,
                ),
                4: PaladinLevel4(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        [
                            (Ability.CONSTITUTION, 2),
                        ]
                    ),
                    spell=Spells.CureWounds,
                ),
                5: PaladinLevel5(
                    spell=Spells.ZoneOfTruth,
                ),
                6: PaladinLevel6(),
                7: PaladinLevel7(
                    spell=Spells.LesserRestoration,
                ),
                8: PaladinLevel8(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        [
                            (Ability.STRENGTH, 2),
                        ]
                    ),
                ),
                9: PaladinLevel9(
                    spell_1=Spells.AuraOfVitality,
                    spell_2=Spells.MagicCircle,
                ),
                10: PaladinLevel10(),
                11: PaladinLevel11(
                    spell=Spells.BlindingSmite,
                ),
                12: PaladinLevel12(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        [
                            (Ability.CHARISMA, 2),
                        ]
                    ),
                ),
                13: PaladinLevel13(
                    spell=Spells.DeathWard,
                ),
                14: PaladinLevel14(),
                15: PaladinLevel15(
                    spell=Spells.AuraOfPurity,
                ),
                16: PaladinLevel16(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        [
                            (Ability.CHARISMA, 2),
                        ]
                    ),
                ),
                17: PaladinLevel17(
                    spell_1=Spells.BanishingSmite,
                    spell_2=Spells.Geas,
                ),
                19: PaladinLevel19(
                    epic_boon=EpicBoon.DummyEpicBoon(),
                    spell=Spells.CircleOfPower,
                ),
                18: PaladinLevel18(),
                20: PaladinLevel20(),
            },
            subclass_features_by_level={
                3: PaladinGloryLevel3(),
                5: PaladinGloryLevel5(),
                7: PaladinGloryLevel7(),
                9: PaladinGloryLevel9(),
                13: PaladinGloryLevel13(),
                15: PaladinGloryLevel15(),
                17: PaladinGloryLevel17(),
                20: PaladinGloryLevel20(),
            },
        ),
    )


class Y2024PaladinGloryTitusBattlegloryCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Titus Battleglory",
            starter_class_builder=get_starter_class_builder(),
            species_builder=Human.HumanSpeciesBuilder(
                skill_proficiency=Skill.SURVIVAL,
                origin_feat=OriginFeats.Skilled(
                    skills=[
                        Skill.PERCEPTION,
                        Skill.INSIGHT,
                        Skill.HISTORY,
                    ]
                ),
            ),
        )
