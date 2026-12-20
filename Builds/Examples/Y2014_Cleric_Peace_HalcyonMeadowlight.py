"""Example build: Cleric Peace Domain (2014 rules). Demonstrates the subclass up through level 17."""

from Builds.CharacterBuilder import CharacterBuilder
from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.ClassBuilder import StarterClassBuilder
from CharacterContent.Classes.BaseClasses.ClericBase import (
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
from CharacterContent.Classes.SubClasses2014.ClericPeace import (
    ClericPeaceCustomStarterClassArgs,
    ClericPeaceLevel3,
    ClericPeaceLevel6,
    ClericPeaceLevel17,
)
from core.definitions import Ability, Skill
from CharacterContent.Features.CharacterFeats import (
    Backgrounds,
    GeneralFeats,
    OriginFeats,
)
from CharacterContent.Species import Human
from model.ability_scores import StandardArrayAbilityScores
from CharacterContent.Spells import SpellClasses as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=ClericPeaceCustomStarterClassArgs(
            skills=[
                Skill.INSIGHT,
                Skill.PERSUASION,
            ],
        ),
        base_class_level=17,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=10,
            dexterity=13,
            constitution=14,
            intelligence=8,
            wisdom=15,
            charisma=12,
        ),
        background_ability_bonuses=Backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.WISDOM, 2),
                (Ability.CHARISMA, 1),
            ]
        ),
        background_skill_proficiencies=Backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.PERFORMANCE,
                Skill.HISTORY,
            ]
        ),
        add_default_equipment=True,
        origin_feat=OriginFeats.Tough(),
        armor=[],
        weapons=[],
        base_class_level_features=ClassBuilder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: ClericLevel1(
                    cantrip_1=Spells.Guidance,
                    cantrip_2=Spells.SacredFlame,
                    cantrip_3=Spells.Mending,
                    spell_1=Spells.Sanctuary,
                    spell_2=Spells.Bless,
                    spell_3=Spells.HealingWord,
                    spell_4=Spells.ShieldOfFaith,
                    divine_order=DivineOrderProtectorChoice(),
                ),
                2: ClericLevel2(
                    spell=Spells.Ceremony,
                ),
                3: ClericLevel3(
                    spell=Spells.Aid,
                ),
                4: ClericLevel4(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        [
                            (Ability.WISDOM, 2),
                        ]
                    ),
                    cantrip=Spells.SpareTheDying,
                    spell=Spells.WardingBond,
                ),
                5: ClericLevel5(
                    spell_1=Spells.BeaconOfHope,
                    spell_2=Spells.Sending,
                ),
                6: ClericLevel6(
                    spell=Spells.Revivify,
                ),
                7: ClericLevel7(
                    spell=Spells.AuraOfPurity,
                    blessed_strikes=DivineStrikeChoice(),
                ),
                8: ClericLevel8(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        [
                            (Ability.WISDOM, 2),
                        ]
                    ),
                    spell=Spells.FreedomOfMovement,
                ),
                9: ClericLevel9(
                    spell_1=Spells.GreaterRestoration,
                    spell_2=Spells.MassCureWounds,
                ),
                10: ClericLevel10(
                    cantrip=Spells.Resistance,
                    spell=Spells.Hallow,
                ),
                11: ClericLevel11(
                    spell=Spells.HeroesFeast,
                ),
                12: ClericLevel12(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        [
                            (Ability.CONSTITUTION, 2),
                        ]
                    ),
                ),
                13: ClericLevel13(
                    spell=Spells.Regenerate,
                ),
                14: ClericLevel14(),
                15: ClericLevel15(
                    spell=Spells.HolyAura,
                ),
                16: ClericLevel16(
                    general_feat=GeneralFeats.WarCaster(
                        character_level=16,
                        ability=Ability.WISDOM,
                    ),
                ),
                17: ClericLevel17(
                    spell=Spells.MassHeal,
                ),
            },
            subclass_features_by_level={
                3: ClericPeaceLevel3(),
                6: ClericPeaceLevel6(),
                17: ClericPeaceLevel17(),
            },
        ),
        replace_spells={},
    )


class Y2014ClericPeaceHalcyonMeadowlightCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Halcyon Meadowlight",
            starter_class_builder=get_starter_class_builder(),
            species_builder=Human.HumanSpeciesBuilder(
                skill_proficiency=Skill.PERCEPTION,
                origin_feat=OriginFeats.Skilled(
                    [Skill.ANIMAL_HANDLING, Skill.MEDICINE, Skill.SURVIVAL]
                ),
            ),
        )
