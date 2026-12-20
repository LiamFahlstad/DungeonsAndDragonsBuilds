"""Example build: Druid Circle of the Moon. Adapted from an optimized reference build to demonstrate this subclass."""

from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.druid_base import (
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
from character_content.classes.subclasses_2024.druid_moon import (
    DruidMoonCustomStarterClassArgs,
    DruidMoonLevel3,
    DruidMoonLevel5,
    DruidMoonLevel6,
    DruidMoonLevel7,
    DruidMoonLevel9,
    DruidMoonLevel10,
    DruidMoonLevel14,
)
from combat.monsters.cr_1.monsters import BrownBear, DireWolf, GiantSpider, Tiger
from rules.abilities import Ability, Skill
from character_content.features.character_feats import (
    backgrounds,
    epic_boon,
    general_feats,
    origin_feats,
)
from character_content.species import gnome
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.tool_proficiencies.proficiencies import HerbalismKit
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=DruidMoonCustomStarterClassArgs(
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
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.WISDOM, 2),
                (Ability.CONSTITUTION, 1),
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
        weapons=[],
        tool_proficiencies=[HerbalismKit()],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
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
                    known_forms=[BrownBear, DireWolf, GiantSpider, Tiger],
                ),
                3: DruidLevel3(
                    spell=Spells.SpikeGrowth,
                ),
                4: DruidLevel4(
                    general_feat=general_feats.WarCaster(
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
                    general_feat=general_feats.AbilityScoreImprovement(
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
                    cantrip=Spells.Guidance,
                    spell=Spells.AntilifeShell,
                ),
                11: DruidLevel11(
                    spell=Spells.ConjureFey,
                ),
                12: DruidLevel12(
                    general_feat=general_feats.AbilityScoreImprovement(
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
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.CONSTITUTION, 2),
                        ]
                    ),
                ),
                17: DruidLevel17(
                    spell=Spells.StormOfVengeance,
                ),
                19: DruidLevel19(
                    epic_boon=epic_boon.DummyEpicBoon(),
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
                3: DruidMoonLevel3(),
                5: DruidMoonLevel5(),
                6: DruidMoonLevel6(),
                7: DruidMoonLevel7(),
                9: DruidMoonLevel9(),
                10: DruidMoonLevel10(),
                14: DruidMoonLevel14(),
            },
        ),
        replace_spells={},
    )


class Y2024DruidMoonBriarWolfshadeCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Briar Wolfshade",
            starter_class_builder=get_starter_class_builder(),
            species_builder=gnome.ForestGnomeSpeciesBuilder(
                spell_casting_ability=Ability.WISDOM
            ),
        )
