"""Example build: Druid Circle of the Sea. Adapted from an optimized reference build to demonstrate this subclass."""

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
from CharacterContent.Classes.SubClasses2024.DruidSea import (
    DruidSeaCustomStarterClassArgs,
    DruidSeaLevel3,
    DruidSeaLevel5,
    DruidSeaLevel6,
    DruidSeaLevel7,
    DruidSeaLevel9,
    DruidSeaLevel10,
    DruidSeaLevel14,
)
from combat.monsters.cr_0.monsters import ConstrictorSnake, Crab, GiantFrog, Octopus
from core.definitions import Ability, Skill
from CharacterContent.Features.CharacterFeats import (
    Backgrounds,
    EpicBoon,
    GeneralFeats,
    OriginFeats,
)
from CharacterContent.Species.Elf import ElfSpeciesBuilder, ElvenLineage
from model.ability_scores import StandardArrayAbilityScores
from CharacterContent.ToolProficiencies.Proficiencies import HerbalismKit
from CharacterContent.Spells import SpellClasses as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=DruidSeaCustomStarterClassArgs(
            skills=[
                Skill.ANIMAL_HANDLING,
                Skill.PERCEPTION,
            ],
        ),
        base_class_level=3,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=8,
            dexterity=13,
            constitution=14,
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
                Skill.NATURE,
                Skill.SURVIVAL,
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
                    cantrip_1=Spells.Thunderclap,
                    cantrip_2=Spells.Shillelagh,
                    spell_1=Spells.Entangle,
                    spell_2=Spells.FaerieFire,
                    spell_3=Spells.AnimalFriendship,
                    spell_4=Spells.Goodberry,
                ),
                2: DruidLevel2(
                    spell=Spells.HealingWord,
                    known_forms=[Crab, Octopus, ConstrictorSnake, GiantFrog],
                ),
                3: DruidLevel3(
                    spell=Spells.SpikeGrowth,
                ),
                4: DruidLevel4(
                    general_feat=GeneralFeats.WarCaster(
                        character_level=4,
                        ability=Ability.WISDOM,
                    ),
                    cantrip=Spells.Elementalism,
                    spell=Spells.Aid,
                ),
                5: DruidLevel5(
                    spell_1=Spells.CallLightning,
                    spell_2=Spells.AuraOfVitality,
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
                            (Ability.WISDOM, 2),
                        ]
                    ),
                    spell=Spells.FreedomOfMovement,
                ),
                9: DruidLevel9(
                    spell_1=Spells.Contagion,
                    spell_2=Spells.Geas,
                ),
                10: DruidLevel10(
                    cantrip=Spells.Guidance,
                    spell=Spells.AntilifeShell,
                ),
                11: DruidLevel11(
                    spell=Spells.ConjureFey,
                ),
                12: DruidLevel12(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        [
                            (Ability.CONSTITUTION, 2),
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
                            (Ability.WISDOM, 2),
                        ]
                    ),
                ),
                17: DruidLevel17(
                    spell=Spells.StormOfVengeance,
                ),
                19: DruidLevel19(
                    epic_boon=EpicBoon.DummyEpicBoon(),
                    spell=Spells.Shapechange,
                ),
                18: DruidLevel18(
                    spell=Spells.TrueResurrection,
                ),
                20: DruidLevel20(
                    spell=Spells.Foresight,
                ),
            },
            subclass_features_by_level={
                3: DruidSeaLevel3(),
                5: DruidSeaLevel5(),
                6: DruidSeaLevel6(),
                7: DruidSeaLevel7(),
                9: DruidSeaLevel9(),
                10: DruidSeaLevel10(),
                14: DruidSeaLevel14(),
            },
        ),
        replace_spells={},
    )


class Y2024DruidSeaCoralTidewalkerCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Coral Tidewalker",
            starter_class_builder=get_starter_class_builder(),
            species_builder=ElfSpeciesBuilder(
                elven_lineage=ElvenLineage.WOOD_ELF,
                skill_proficiency=Skill.INSIGHT,
            ),
        )
