"""Example build: Bard College of Eloquence (2014 rules). Demonstrates the subclass up through level 14."""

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
from character_content.classes.subclasses_2014.bard_eloquence import (
    BardEloquenceCustomStarterClassArgs,
    BardEloquenceLevel3,
    BardEloquenceLevel6,
    BardEloquenceLevel14,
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
from character_content.tool_proficiencies.proficiencies import Horn, Lute, Lyre
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=BardEloquenceCustomStarterClassArgs(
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
            dexterity=12,
            constitution=14,
            intelligence=10,
            wisdom=13,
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
                Skill.INSIGHT,
                Skill.PERCEPTION,
            ]
        ),
        add_default_equipment=True,
        origin_feat=origin_feats.Musician(),
        armor=[],
        weapons=[],
        tool_proficiencies=[
            Lute(),
            Lyre(),
            Horn(),
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: BardLevel1(
                    cantrip_1=Spells.ViciousMockery,
                    cantrip_2=Spells.MageHand,
                    spell_1=Spells.HealingWord,
                    spell_2=Spells.FaerieFire,
                    spell_3=Spells.Sleep,
                    spell_4=Spells.TashasHideousLaughter,
                ),
                2: BardLevel2(
                    spell=Spells.DissonantWhispers,
                    skill_expertise_1=Skill.PERFORMANCE,
                    skill_expertise_2=Skill.PERSUASION,
                ),
                3: BardLevel3(
                    spell=Spells.Aid,
                ),
                4: BardLevel4(
                    general_feat=general_feats.AbilityScoreImprovement(
                        bonuses=[(Ability.CHARISMA, 2)]
                    ),
                    cantrip=Spells.MinorIllusion,
                    spell=Spells.EnhanceAbility,
                ),
                5: BardLevel5(
                    spell_1=Spells.BestowCurse,
                    spell_2=Spells.Fear,
                ),
                6: BardLevel6(
                    spell=Spells.DispelMagic,
                ),
                7: BardLevel7(
                    spell=Spells.LesserRestoration,
                ),
                8: BardLevel8(
                    general_feat=general_feats.AbilityScoreImprovement(
                        bonuses=[(Ability.CONSTITUTION, 2)]
                    ),
                    spell=Spells.FreedomOfMovement,
                ),
                9: BardLevel9(
                    spell_1=Spells.CharmMonster,
                    spell_2=Spells.Polymorph,
                    skill_expertise_1=Skill.PERFORMANCE,
                    skill_expertise_2=Skill.PERSUASION,
                ),
                10: BardLevel10(
                    cantrip=Spells.Prestidigitation,
                    spell=Spells.GreaterInvisibility,
                ),
                11: BardLevel11(
                    spell=Spells.Confusion,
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
                3: BardEloquenceLevel3(),
                6: BardEloquenceLevel6(),
                14: BardEloquenceLevel14(),
            },
        ),
    )


class Y2014BardEloquenceCorvinusTalebrightCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Corvinus Talebright",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                origin_feat=SpeciesOriginFeats.Tough(),
                skill_proficiency=Skill.INTIMIDATION,
            ),
        )
