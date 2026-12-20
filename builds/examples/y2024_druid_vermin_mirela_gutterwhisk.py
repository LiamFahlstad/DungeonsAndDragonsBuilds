"""Example build: Druid Circle of Vermin. A swarm-familiar controller who lets her rats harry enemies while she shapes the battlefield."""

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
)
from character_content.classes.subclasses_2024.druid_vermin import (
    DruidVerminCustomStarterClassArgs,
    DruidVerminLevel3,
    DruidVerminLevel5,
    DruidVerminLevel6,
    DruidVerminLevel7,
    DruidVerminLevel9,
    DruidVerminLevel10,
    DruidVerminLevel14,
)
from combat.monsters.cr_0.monsters import GiantBadger, GiantRat, Rat, Spider
from rules.abilities import Ability, Skill
from character_content.features.character_feats import (
    backgrounds,
    general_feats,
    origin_feats,
)
from character_content.species import halfling
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.tool_proficiencies.proficiencies import HerbalismKit
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=DruidVerminCustomStarterClassArgs(
            skills=[
                Skill.ANIMAL_HANDLING,
                Skill.PERCEPTION,
            ],
        ),
        base_class_level=14,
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
                (Ability.DEXTERITY, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.STEALTH,
                Skill.SURVIVAL,
            ]
        ),
        add_default_equipment=True,
        origin_feat=origin_feats.Alert(),
        armor=[],
        weapons=[],
        tool_proficiencies=[HerbalismKit()],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: DruidLevel1(
                    cantrip_1=Spells.PoisonSpray,
                    cantrip_2=Spells.ThornWhip,
                    spell_1=Spells.Entangle,
                    spell_2=Spells.HealingWord,
                    spell_3=Spells.Goodberry,
                    spell_4=Spells.Thunderwave,
                ),
                2: DruidLevel2(
                    spell=Spells.FaerieFire,
                    known_forms=[GiantBadger, GiantRat, Rat, Spider],
                ),
                3: DruidLevel3(
                    spell=Spells.SpikeGrowth,
                ),
                4: DruidLevel4(
                    general_feat=general_feats.WarCaster(
                        character_level=4,
                        ability=Ability.WISDOM,
                    ),
                    cantrip=Spells.Guidance,
                    spell=Spells.Barkskin,
                ),
                5: DruidLevel5(
                    spell_1=Spells.CallLightning,
                    spell_2=Spells.DispelMagic,
                ),
                6: DruidLevel6(
                    spell=Spells.PlantGrowth,
                ),
                7: DruidLevel7(
                    spell=Spells.GiantInsect,
                    elemental_fury=PotentSpellcastingChoice(),
                ),
                8: DruidLevel8(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.WISDOM, 2),
                        ]
                    ),
                    spell=Spells.DominateBeast,
                ),
                9: DruidLevel9(
                    spell_1=Spells.Contagion,
                    spell_2=Spells.WallOfStone,
                ),
                10: DruidLevel10(
                    cantrip=Spells.Druidcraft,
                    spell=Spells.AntilifeShell,
                ),
                11: DruidLevel11(
                    spell=Spells.Sunbeam,
                ),
                12: DruidLevel12(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.CONSTITUTION, 1),
                            (Ability.DEXTERITY, 1),
                        ]
                    ),
                ),
                13: DruidLevel13(
                    spell=Spells.FireStorm,
                ),
                14: DruidLevel14(),
            },
            subclass_features_by_level={
                3: DruidVerminLevel3(),
                5: DruidVerminLevel5(),
                6: DruidVerminLevel6(),
                7: DruidVerminLevel7(),
                9: DruidVerminLevel9(),
                10: DruidVerminLevel10(),
                14: DruidVerminLevel14(),
            },
        ),
        replace_spells={},
    )


class Y2024DruidVerminMirelaGutterwhiskCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Mirela Gutterwhisk",
            starter_class_builder=get_starter_class_builder(),
            species_builder=halfling.HalflingSpeciesBuilder(),
        )
