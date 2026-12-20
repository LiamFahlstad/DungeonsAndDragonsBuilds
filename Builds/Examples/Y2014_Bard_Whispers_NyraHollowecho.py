"""Example build: Bard College of Whispers (2014 rules). Demonstrates the subclass up through level 14."""

from Builds.CharacterBuilder import CharacterBuilder
from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.ClassBuilder import StarterClassBuilder
from CharacterContent.Classes.BaseClasses.BardBase import (
    BardLevel1,
    BardLevel2,
    BardLevel3,
    BardLevel4,
    BardLevel5,
    BardLevel6,
    BardLevel7,
    BardLevel8,
    BardLevel9,
    BardLevel10,
    BardLevel11,
    BardLevel12,
    BardLevel13,
    BardLevel14,
)
from CharacterContent.Classes.SubClasses2014.BardWhispers import (
    BardWhispersCustomStarterClassArgs,
    BardWhispersLevel3,
    BardWhispersLevel6,
    BardWhispersLevel14,
)
from core.definitions import Ability, Skill
from CharacterContent.Features.CharacterFeats import (
    Backgrounds,
    GeneralFeats,
    OriginFeats,
)
from CharacterContent.Features.CharacterFeats import OriginFeats as SpeciesOriginFeats
from CharacterContent.Species import Human
from model.ability_scores import StandardArrayAbilityScores
from CharacterContent.ToolProficiencies.Proficiencies import Dulcimer, Lyre, Viol
from CharacterContent.Spells import SpellClasses as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=BardWhispersCustomStarterClassArgs(
            skills=[
                Skill.PERFORMANCE,
                Skill.PERSUASION,
                Skill.DECEPTION,
            ],
        ),
        base_class_level=14,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=8,
            dexterity=14,
            constitution=13,
            intelligence=10,
            wisdom=12,
            charisma=15,
        ),
        background_ability_bonuses=Backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.CHARISMA, 2),
                (Ability.DEXTERITY, 1),
            ]
        ),
        background_skill_proficiencies=Backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.INTIMIDATION,
                Skill.INSIGHT,
            ]
        ),
        add_default_equipment=True,
        origin_feat=OriginFeats.Musician(),
        armor=[],
        weapons=[],
        tool_proficiencies=[
            Lyre(),
            Viol(),
            Dulcimer(),
        ],
        base_class_level_features=ClassBuilder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: BardLevel1(
                    cantrip_1=Spells.ViciousMockery,
                    cantrip_2=Spells.MinorIllusion,
                    spell_1=Spells.CharmPerson,
                    spell_2=Spells.DisguiseSelf,
                    spell_3=Spells.FaerieFire,
                    spell_4=Spells.HealingWord,
                ),
                2: BardLevel2(
                    spell=Spells.DissonantWhispers,
                    skill_expertise_1=Skill.DECEPTION,
                    skill_expertise_2=Skill.PERSUASION,
                ),
                3: BardLevel3(
                    spell=Spells.Suggestion,
                ),
                4: BardLevel4(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        bonuses=[(Ability.CHARISMA, 2)]
                    ),
                    cantrip=Spells.MageHand,
                    spell=Spells.Invisibility,
                ),
                5: BardLevel5(
                    spell_1=Spells.BestowCurse,
                    spell_2=Spells.Fear,
                ),
                6: BardLevel6(
                    spell=Spells.HypnoticPattern,
                ),
                7: BardLevel7(
                    spell=Spells.CalmEmotions,
                ),
                8: BardLevel8(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        bonuses=[(Ability.CONSTITUTION, 2)]
                    ),
                    spell=Spells.CharmMonster,
                ),
                9: BardLevel9(
                    spell_1=Spells.Confusion,
                    spell_2=Spells.Compulsion,
                    skill_expertise_1=Skill.INSIGHT,
                    skill_expertise_2=Skill.PERFORMANCE,
                ),
                10: BardLevel10(
                    cantrip=Spells.Prestidigitation,
                    spell=Spells.GreaterInvisibility,
                ),
                11: BardLevel11(
                    spell=Spells.Polymorph,
                ),
                12: BardLevel12(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        bonuses=[(Ability.CHARISMA, 1), (Ability.WISDOM, 1)]
                    ),
                ),
                13: BardLevel13(
                    spell=Spells.DimensionDoor,
                ),
                14: BardLevel14(),
            },
            subclass_features_by_level={
                3: BardWhispersLevel3(),
                6: BardWhispersLevel6(),
                14: BardWhispersLevel14(),
            },
        ),
    )


class Y2014BardWhispersNyraHollowechoCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Nyra Hollowecho",
            starter_class_builder=get_starter_class_builder(),
            species_builder=Human.HumanSpeciesBuilder(
                origin_feat=SpeciesOriginFeats.Tough(),
                skill_proficiency=Skill.ACROBATICS,
            ),
        )
