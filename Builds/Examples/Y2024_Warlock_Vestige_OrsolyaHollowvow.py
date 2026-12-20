"""Example build: Warlock Vestige Patron. Demonstrates the subclass up through level 14."""

from Builds.CharacterBuilder import CharacterBuilder
from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.ClassBuilder import StarterClassBuilder
from CharacterContent.Classes.BaseClasses.WarlockBase import (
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
from CharacterContent.Classes.SubClasses2024.WarlockVestige import (
    WarlockVestigeLevel3,
    WarlockVestigeLevel5,
    WarlockVestigeLevel6,
    WarlockVestigeLevel7,
    WarlockVestigeLevel9,
    WarlockVestigeLevel10,
    WarlockVestigeLevel14,
    WarlockVestigeCustomStarterClassArgs,
)
from core.definitions import (
    Ability,
    Skill,
    WarlockVestigeDomain,
    WarlockVestigeType,
)
from CharacterContent.Features.CharacterFeats import (
    Backgrounds,
    GeneralFeats,
    OriginFeats,
)
from CharacterContent.Invocations.Definitions import (
    InvocationsLevel0,
    InvocationsLevel2,
    InvocationsLevel5,
    InvocationsLevel7,
    InvocationsLevel9,
    InvocationsLevel12,
)
from CharacterContent.Species import Human
from model.ability_scores import StandardArrayAbilityScores
from CharacterContent.Spells import SpellClasses as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=WarlockVestigeCustomStarterClassArgs(
            skills=[
                Skill.DECEPTION,
                Skill.RELIGION,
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
        background_ability_bonuses=Backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.CONSTITUTION, 1),
                (Ability.CHARISMA, 2),
            ]
        ),
        background_skill_proficiencies=Backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.INSIGHT,
                Skill.SURVIVAL,
            ]
        ),
        add_default_equipment=True,
        origin_feat=OriginFeats.Lucky(),
        armor=[],
        weapons=[],
        base_class_level_features=ClassBuilder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: WarlockLevel1(
                    cantrip_1=Spells.EldritchBlast,
                    cantrip_2=Spells.ChillTouch,
                    spell_1=Spells.CharmPerson,
                    spell_2=Spells.Hex,
                    eldritch_invocation=InvocationsLevel0.ARMOR_OF_SHADOWS,
                ),
                2: WarlockLevel2(
                    spell=Spells.ArmorOfAgathys,
                    eldritch_invocation_1=InvocationsLevel2.AGONIZING_BLAST,
                    eldritch_invocation_2=InvocationsLevel2.REPELLING_BLAST,
                ),
                3: WarlockLevel3(
                    spell=Spells.Suggestion,
                ),
                4: WarlockLevel4(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        bonuses=[
                            (Ability.CHARISMA, 1),
                            (Ability.CONSTITUTION, 1),
                        ]
                    ),
                    cantrip=Spells.MinorIllusion,
                    spell=Spells.RayOfEnfeeblement,
                ),
                5: WarlockLevel5(
                    spell=Spells.Fear,
                    eldritch_invocation_1=InvocationsLevel5.ASCENDANT_STEP,
                    eldritch_invocation_2=InvocationsLevel5.GAZE_OF_TWO_MINDS,
                ),
                6: WarlockLevel6(
                    spell=Spells.HypnoticPattern,
                ),
                7: WarlockLevel7(
                    spell=Spells.CharmMonster,
                    eldritch_invocation=InvocationsLevel7.WHISPERS_OF_THE_GRAVE,
                ),
                8: WarlockLevel8(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        bonuses=[
                            (Ability.CHARISMA, 1),
                            (Ability.WISDOM, 1),
                        ]
                    ),
                    spell=Spells.DimensionDoor,
                ),
                9: WarlockLevel9(
                    spell=Spells.SynapticStatic,
                    eldritch_invocation=InvocationsLevel9.LIFEDRINKER,
                ),
                10: WarlockLevel10(
                    cantrip=Spells.TrueStrike,
                ),
                11: WarlockLevel11(
                    spell=Spells.Eyebite,
                ),
                12: WarlockLevel12(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        bonuses=[
                            (Ability.CHARISMA, 1),
                            (Ability.CONSTITUTION, 1),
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
                3: WarlockVestigeLevel3(
                    vestige_type=WarlockVestigeType.UNDEAD,
                    domain=WarlockVestigeDomain.WAR,
                ),
                5: WarlockVestigeLevel5(domain=WarlockVestigeDomain.WAR),
                6: WarlockVestigeLevel6(),
                7: WarlockVestigeLevel7(domain=WarlockVestigeDomain.WAR),
                9: WarlockVestigeLevel9(domain=WarlockVestigeDomain.WAR),
                10: WarlockVestigeLevel10(),
                14: WarlockVestigeLevel14(),
            },
        ),
        replace_spells={},
    )


class Y2024WarlockVestigeOrsolyaHollowvowCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Orsolya Hollowvow",
            starter_class_builder=get_starter_class_builder(),
            species_builder=Human.HumanSpeciesBuilder(
                skill_proficiency=Skill.PERSUASION,
                origin_feat=OriginFeats.Skilled(
                    skills=[
                        Skill.ANIMAL_HANDLING,
                        Skill.MEDICINE,
                        Skill.PERCEPTION,
                    ]
                ),
            ),
        )
