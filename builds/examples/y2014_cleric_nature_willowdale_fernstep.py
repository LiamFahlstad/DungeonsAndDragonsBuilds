"""Example build: Cleric Nature Domain (2014 rules). Demonstrates the subclass up through level 17."""

from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.cleric_base import (
    ClericLevel1,
    ClericLevel2,
    ClericLevel3,
    ClericLevel4,
    ClericLevel5,
    ClericLevel6,
    ClericLevel7,
    ClericLevel8,
    ClericLevel9,
    ClericLevel10,
    ClericLevel11,
    ClericLevel12,
    ClericLevel13,
    ClericLevel14,
    ClericLevel15,
    ClericLevel16,
    ClericLevel17,
    DivineOrderProtectorChoice,
    DivineStrikeChoice,
)
from character_content.classes.subclasses_2014.cleric_nature import (
    ClericNatureCustomStarterClassArgs,
    ClericNatureLevel3,
    ClericNatureLevel6,
    ClericNatureLevel17,
)
from rules.abilities import Ability, Skill
from character_content.features.character_feats import (
    backgrounds,
    general_feats,
    origin_feats,
)
from character_content.species import human
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=ClericNatureCustomStarterClassArgs(
            skills=[
                Skill.INSIGHT,
                Skill.MEDICINE,
            ],
        ),
        base_class_level=17,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=13,
            dexterity=10,
            constitution=14,
            intelligence=8,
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
                Skill.NATURE,
                Skill.ANIMAL_HANDLING,
            ]
        ),
        add_default_equipment=True,
        origin_feat=origin_feats.Tough(),
        armor=[],
        weapons=[],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: ClericLevel1(
                    cantrip_1=Spells.Guidance,
                    cantrip_2=Spells.Resistance,
                    cantrip_3=Spells.SpareTheDying,
                    spell_1=Spells.CureWounds,
                    spell_2=Spells.Bless,
                    spell_3=Spells.HealingWord,
                    spell_4=Spells.CreateOrDestroyWater,
                    divine_order=DivineOrderProtectorChoice(),
                ),
                2: ClericLevel2(
                    spell=Spells.DetectMagic,
                ),
                3: ClericLevel3(
                    spell=Spells.LesserRestoration,
                ),
                4: ClericLevel4(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.WISDOM, 2),
                        ]
                    ),
                    cantrip=Spells.Thaumaturgy,
                    spell=Spells.PrayerOfHealing,
                ),
                5: ClericLevel5(
                    spell_1=Spells.SpiritGuardians,
                    spell_2=Spells.DispelMagic,
                ),
                6: ClericLevel6(
                    spell=Spells.MeldIntoStone,
                ),
                7: ClericLevel7(
                    spell=Spells.FreedomOfMovement,
                    blessed_strikes=DivineStrikeChoice(),
                ),
                8: ClericLevel8(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.WISDOM, 2),
                        ]
                    ),
                    spell=Spells.SticksToSnakes,
                ),
                9: ClericLevel9(
                    spell_1=Spells.InsectPlague,
                    spell_2=Spells.GreaterRestoration,
                ),
                10: ClericLevel10(
                    cantrip=Spells.Mending,
                    spell=Spells.Commune,
                ),
                11: ClericLevel11(
                    spell=Spells.Heal,
                ),
                12: ClericLevel12(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.CONSTITUTION, 2),
                        ]
                    ),
                ),
                13: ClericLevel13(
                    spell=Spells.FireStorm,
                ),
                14: ClericLevel14(),
                15: ClericLevel15(
                    spell=Spells.ControlWeather,
                ),
                16: ClericLevel16(
                    general_feat=general_feats.WarCaster(
                        character_level=16,
                        ability=Ability.WISDOM,
                    ),
                ),
                17: ClericLevel17(
                    spell=Spells.MassHeal,
                ),
            },
            subclass_features_by_level={
                3: ClericNatureLevel3(),
                6: ClericNatureLevel6(),
                17: ClericNatureLevel17(),
            },
        ),
        replace_spells={},
    )


class Y2014ClericNatureWillowdaleFernstepCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Willowdale Fernstep",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.PERCEPTION,
                origin_feat=origin_feats.Skilled(
                    [Skill.SURVIVAL, Skill.ATHLETICS, Skill.DECEPTION]
                ),
            ),
        )
