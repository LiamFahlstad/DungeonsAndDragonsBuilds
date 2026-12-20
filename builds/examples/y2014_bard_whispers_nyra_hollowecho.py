"""Example build: Bard College of Whispers (2014 rules). Demonstrates the subclass up through level 14."""

from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.bard_base import (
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
from character_content.classes.subclasses_2014.bard_whispers import (
    BardWhispersCustomStarterClassArgs,
    BardWhispersLevel3,
    BardWhispersLevel6,
    BardWhispersLevel14,
)
from rules.abilities import Ability, Skill
from character_content.features.character_feats import (
    backgrounds,
    general_feats,
    origin_feats,
)
from character_content.features.character_feats import (
    origin_feats as SpeciesOriginFeats,
)
from character_content.species import human
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.tool_proficiencies.proficiencies import Dulcimer, Lyre, Viol
from character_content.spells import spell_classes as Spells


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
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.CHARISMA, 2),
                (Ability.DEXTERITY, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.INTIMIDATION,
                Skill.INSIGHT,
            ]
        ),
        add_default_equipment=True,
        origin_feat=origin_feats.Musician(),
        armor=[],
        weapons=[],
        tool_proficiencies=[
            Lyre(),
            Viol(),
            Dulcimer(),
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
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
                    general_feat=general_feats.AbilityScoreImprovement(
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
                    general_feat=general_feats.AbilityScoreImprovement(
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
                    general_feat=general_feats.AbilityScoreImprovement(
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
            species_builder=human.HumanSpeciesBuilder(
                origin_feat=SpeciesOriginFeats.Tough(),
                skill_proficiency=Skill.ACROBATICS,
            ),
        )
