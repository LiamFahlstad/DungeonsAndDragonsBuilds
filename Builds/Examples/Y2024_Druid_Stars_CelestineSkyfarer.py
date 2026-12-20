"""Example build: Druid Circle of the Stars. Adapted from an optimized reference build to demonstrate this subclass."""

from Builds.CharacterBuilder import CharacterBuilder
from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.ClassBuilder import StarterClassBuilder
from CharacterContent.Classes.BaseClasses.DruidBase import (
    PotentSpellcastingChoice,
    DruidLevel1,
    DruidLevel2,
    DruidLevel3,
    DruidLevel4,
    DruidLevel5,
    DruidLevel6,
    DruidLevel7,
    DruidLevel8,
    DruidLevel9,
    DruidLevel10,
    DruidLevel11,
    DruidLevel12,
    DruidLevel13,
    DruidLevel14,
    DruidLevel15,
    DruidLevel16,
    DruidLevel17,
    DruidLevel18,
    DruidLevel19,
    DruidLevel20,
)
from CharacterContent.Classes.SubClasses2024.DruidStars import (
    DruidStarsCustomStarterClassArgs,
    DruidStarsLevel3,
    DruidStarsLevel6,
    DruidStarsLevel10,
    DruidStarsLevel14,
)
from Combat.Monsters.CR_0.monsters import Rat, RidingHorse, Spider, Wolf
from core.definitions import Ability, Skill
from CharacterContent.Features.CharacterFeats import (
    Backgrounds,
    EpicBoon,
    GeneralFeats,
    OriginFeats,
)
from CharacterContent.Species import Gnome
from model.ability_scores import StandardArrayAbilityScores
from CharacterContent.ToolProficiencies.Proficiencies import HerbalismKit
from CharacterContent.Spells import SpellClasses as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=DruidStarsCustomStarterClassArgs(
            skills=[
                Skill.ARCANA,
                Skill.PERCEPTION,
            ],
        ),
        base_class_level=3,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=8,
            dexterity=14,
            constitution=13,
            intelligence=10,
            wisdom=15,
            charisma=12,
        ),
        background_ability_bonuses=Backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.WISDOM, 2),
                (Ability.CONSTITUTION, 1),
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
        tool_proficiencies=[HerbalismKit()],
        base_class_level_features=ClassBuilder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: DruidLevel1(
                    cantrip_1=Spells.StarryWisp,
                    cantrip_2=Spells.ThornWhip,
                    spell_1=Spells.FaerieFire,
                    spell_2=Spells.DetectMagic,
                    spell_3=Spells.AnimalFriendship,
                    spell_4=Spells.Goodberry,
                ),
                2: DruidLevel2(
                    spell=Spells.HealingWord,
                    known_forms=[Rat, RidingHorse, Spider, Wolf],
                ),
                3: DruidLevel3(
                    spell=Spells.Aid,
                ),
                4: DruidLevel4(
                    general_feat=GeneralFeats.WarCaster(
                        character_level=4,
                        ability=Ability.WISDOM,
                    ),
                    cantrip=Spells.Elementalism,
                    spell=Spells.Moonbeam,
                ),
                5: DruidLevel5(
                    spell_1=Spells.CallLightning,
                    spell_2=Spells.Daylight,
                ),
                6: DruidLevel6(
                    spell=Spells.DispelMagic,
                ),
                7: DruidLevel7(
                    spell=Spells.LesserRestoration,
                    elemental_fury=PotentSpellcastingChoice(),
                ),
                8: DruidLevel8(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        [
                            (Ability.DEXTERITY, 2),
                        ]
                    ),
                    spell=Spells.FreedomOfMovement,
                ),
                9: DruidLevel9(
                    spell_1=Spells.Contagion,
                    spell_2=Spells.Geas,
                ),
                10: DruidLevel10(
                    cantrip=Spells.Resistance,
                    spell=Spells.AntilifeShell,
                ),
                11: DruidLevel11(
                    spell=Spells.ConjureFey,
                ),
                12: DruidLevel12(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        [
                            (Ability.WISDOM, 2),
                        ]
                    ),
                ),
                13: DruidLevel13(
                    spell=Spells.FireStorm,
                ),
                14: DruidLevel14(),
                15: DruidLevel15(
                    spell=Spells.Regenerate,
                ),
                16: DruidLevel16(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        [
                            (Ability.CONSTITUTION, 2),
                        ]
                    ),
                ),
                17: DruidLevel17(
                    spell=Spells.StormOfVengeance,
                ),
                18: DruidLevel18(
                    spell=Spells.TrueResurrection,
                ),
                19: DruidLevel19(
                    epic_boon=EpicBoon.DummyEpicBoon(),
                    spell=Spells.Shapechange,
                ),
                20: DruidLevel20(
                    spell=Spells.Foresight,
                ),
            },
            subclass_features_by_level={
                3: DruidStarsLevel3(),
                6: DruidStarsLevel6(),
                10: DruidStarsLevel10(),
                14: DruidStarsLevel14(),
            },
        ),
        replace_spells={},
    )


class Y2024DruidStarsCelestineSkyfarerCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Celestine Skyfarer",
            starter_class_builder=get_starter_class_builder(),
            species_builder=Gnome.ForestGnomeSpeciesBuilder(
                spell_casting_ability=Ability.WISDOM
            ),
        )
