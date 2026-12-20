"""Example build: Warlock The Genie Patron (2014 rules). Demonstrates the subclass up through level 14."""

from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.warlock_base import (
    WarlockLevel1,
    WarlockLevel2,
    WarlockLevel3,
    WarlockLevel4,
    WarlockLevel5,
    WarlockLevel6,
    WarlockLevel7,
    WarlockLevel8,
    WarlockLevel9,
    WarlockLevel10,
    WarlockLevel11,
    WarlockLevel12,
    WarlockLevel13,
    WarlockLevel14,
)
from character_content.classes.subclasses_2014.warlock_the_genie import (
    WarlockTheGenieLevel3,
    WarlockTheGenieLevel6,
    WarlockTheGenieLevel10,
    WarlockTheGenieLevel14,
    WarlockTheGenieCustomStarterClassArgs,
)
from rules.abilities import Ability, Skill
from rules.classes import WarlockGenieKind
from character_content.features.character_feats import (
    backgrounds,
    general_feats,
    origin_feats,
)
from character_content.invocations.definitions import (
    InvocationsLevel0,
    InvocationsLevel2,
    InvocationsLevel5,
    InvocationsLevel7,
    InvocationsLevel9,
    InvocationsLevel12,
)
from character_content.species import human
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=WarlockTheGenieCustomStarterClassArgs(
            skills=[
                Skill.DECEPTION,
                Skill.INTIMIDATION,
            ],
        ),
        base_class_level=14,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=8,
            dexterity=13,
            constitution=14,
            intelligence=10,
            wisdom=12,
            charisma=15,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.CONSTITUTION, 1),
                (Ability.CHARISMA, 2),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.RELIGION,
                Skill.INSIGHT,
            ]
        ),
        add_default_equipment=True,
        origin_feat=origin_feats.Lucky(),
        armor=[],
        weapons=[],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: WarlockLevel1(
                    cantrip_1=Spells.EldritchBlast,
                    cantrip_2=Spells.ChillTouch,
                    spell_1=Spells.Hex,
                    spell_2=Spells.ArmorOfAgathys,
                    eldritch_invocation=InvocationsLevel0.ARMOR_OF_SHADOWS,
                ),
                2: WarlockLevel2(
                    spell=Spells.HellishRebuke,
                    eldritch_invocation_1=InvocationsLevel2.AGONIZING_BLAST,
                    eldritch_invocation_2=InvocationsLevel2.DEVILS_SIGHT,
                ),
                3: WarlockLevel3(
                    spell=Spells.Darkness,
                ),
                4: WarlockLevel4(
                    general_feat=general_feats.AbilityScoreImprovement(
                        bonuses=[
                            (Ability.CHARISMA, 2),
                        ]
                    ),
                    cantrip=Spells.MinorIllusion,
                    spell=Spells.RayOfEnfeeblement,
                ),
                5: WarlockLevel5(
                    spell=Spells.VampiricTouch,
                    eldritch_invocation_1=InvocationsLevel5.ASCENDANT_STEP,
                    eldritch_invocation_2=InvocationsLevel5.GAZE_OF_TWO_MINDS,
                ),
                6: WarlockLevel6(
                    spell=Spells.Fear,
                ),
                7: WarlockLevel7(
                    spell=Spells.Blight,
                    eldritch_invocation=InvocationsLevel7.WHISPERS_OF_THE_GRAVE,
                ),
                8: WarlockLevel8(
                    general_feat=general_feats.AbilityScoreImprovement(
                        bonuses=[
                            (Ability.CHARISMA, 2),
                        ]
                    ),
                    spell=Spells.ShadowOfMoil,
                ),
                9: WarlockLevel9(
                    spell=Spells.NegativeEnergyFlood,
                    eldritch_invocation=InvocationsLevel9.LIFEDRINKER,
                ),
                10: WarlockLevel10(
                    cantrip=Spells.TrueStrike,
                ),
                11: WarlockLevel11(
                    spell=Spells.CircleOfDeath,
                ),
                12: WarlockLevel12(
                    general_feat=general_feats.AbilityScoreImprovement(
                        bonuses=[
                            (Ability.CHARISMA, 2),
                        ]
                    ),
                    eldritch_invocation=InvocationsLevel12.DEVOURING_BLADE,
                ),
                13: WarlockLevel13(
                    spell=Spells.FingerOfDeath,
                ),
                14: WarlockLevel14(),
            },
            subclass_features_by_level={
                3: WarlockTheGenieLevel3(genie_kind=WarlockGenieKind.EFREETI),
                6: WarlockTheGenieLevel6(genie_kind=WarlockGenieKind.EFREETI),
                10: WarlockTheGenieLevel10(),
                14: WarlockTheGenieLevel14(),
            },
        ),
        replace_spells={},
    )


class Y2014WarlockGenieKalindaBottleboundCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Kalinda Bottlebound",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.PERSUASION,
                origin_feat=origin_feats.Alert(),
            ),
        )
