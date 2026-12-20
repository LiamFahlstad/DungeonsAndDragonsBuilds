"""Example build: Rogue Mastermind (2014 rules). Demonstrates the subclass up through level 17."""

import core.definitions as Definitions
from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.rogue_base import (
    RogueLevel1,
    RogueLevel2,
    RogueLevel3,
    RogueLevel4,
    RogueLevel5,
    RogueLevel6,
    RogueLevel7,
    RogueLevel8,
    RogueLevel9,
    RogueLevel10,
    RogueLevel11,
    RogueLevel12,
    RogueLevel13,
    RogueLevel14,
    RogueLevel15,
    RogueLevel16,
    RogueLevel17,
)
from character_content.classes.subclasses_2014.rogue_mastermind import (
    RogueMastermindCustomStarterClassArgs,
    RogueMastermindLevel3,
    RogueMastermindLevel9,
    RogueMastermindLevel13,
    RogueMastermindLevel17,
)
from core.definitions import Ability, Skill
from character_content.features.character_feats import (
    backgrounds,
    general_feats,
    origin_feats,
)
from character_content.items import armor, weapons
from character_content.items import items
from character_content.tool_proficiencies.proficiencies import (
    ThievesTools as ThievesToolsProficiency,
    DisguiseKit as DisguiseKitProficiency,
    ForgeryKit as ForgeryKitProficiency,
    PlayingCards,
)
from character_content.species import human
from model.ability_scores import StandardArrayAbilityScores


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=RogueMastermindCustomStarterClassArgs(
            skills=[
                Skill.DECEPTION,
                Skill.INSIGHT,
                Skill.INVESTIGATION,
                Skill.STEALTH,
            ],
        ),
        base_class_level=17,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=8,
            dexterity=15,
            constitution=13,
            intelligence=12,
            wisdom=10,
            charisma=14,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.CHARISMA, 1),
                (Ability.DEXTERITY, 2),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.PERSUASION,
                Skill.HISTORY,
            ]
        ),
        add_default_equipment=False,
        origin_feat=origin_feats.Alert(),
        armor=[
            armor.LeatherArmor(),
        ],
        weapons=[
            weapons.Rapier(),
            weapons.Shortsword(),
        ],
        items=[
            (items.ThievesTools(), 1),
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: RogueLevel1(
                    skill_expertise_1=Definitions.Skill.DECEPTION,
                    skill_expertise_2=Definitions.Skill.INSIGHT,
                    weapon_mastery_1=weapons.Rapier(),
                    weapon_mastery_2=weapons.Shortsword(),
                ),
                2: RogueLevel2(),
                3: RogueLevel3(),
                4: RogueLevel4(
                    general_feat=general_feats.AbilityScoreImprovement(
                        bonuses=[(Ability.DEXTERITY, 2)]
                    ),
                ),
                5: RogueLevel5(),
                6: RogueLevel6(
                    skill_expertise_1=Definitions.Skill.STEALTH,
                    skill_expertise_2=Definitions.Skill.PERSUASION,
                ),
                7: RogueLevel7(),
                8: RogueLevel8(
                    general_feat=general_feats.AbilityScoreImprovement(
                        bonuses=[(Ability.CHARISMA, 2)]
                    ),
                ),
                9: RogueLevel9(),
                10: RogueLevel10(
                    general_feat=general_feats.AbilityScoreImprovement(
                        bonuses=[(Ability.DEXTERITY, 2)]
                    ),
                ),
                11: RogueLevel11(),
                12: RogueLevel12(
                    general_feat=general_feats.AbilityScoreImprovement(
                        bonuses=[(Ability.CHARISMA, 2)]
                    ),
                ),
                13: RogueLevel13(),
                14: RogueLevel14(),
                15: RogueLevel15(),
                16: RogueLevel16(
                    general_feat=general_feats.AbilityScoreImprovement(
                        bonuses=[(Ability.DEXTERITY, 2)]
                    ),
                ),
                17: RogueLevel17(),
            },
            subclass_features_by_level={
                3: RogueMastermindLevel3(),
                9: RogueMastermindLevel9(),
                13: RogueMastermindLevel13(),
                17: RogueMastermindLevel17(),
            },
        ),
        tool_proficiencies=[
            ThievesToolsProficiency(),
            DisguiseKitProficiency(),
            ForgeryKitProficiency(),
            PlayingCards(),
        ],
    )


class Y2014RogueMastermindDelphineWebswornCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Delphine Websworn",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Definitions.Skill.PERCEPTION,
                origin_feat=origin_feats.Skilled(
                    [Skill.ACROBATICS, Skill.SLEIGHT_OF_HAND, Skill.INTIMIDATION]
                ),
            ),
        )
