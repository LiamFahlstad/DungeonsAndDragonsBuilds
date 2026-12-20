from Builds.CharacterBuilder import CharacterBuilder
from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.ClassBuilder import StarterClassBuilder
from CharacterContent.Classes.BaseClasses.FighterBase import FighterLevel1
from CharacterContent.Classes.BaseClasses.WarlockBase import (
    WarlockLevel1,
    WarlockLevel2,
    WarlockLevel3,
    WarlockLevel4,
    WarlockLevel5,
)
from CharacterContent.Classes.SubClasses2024.FighterBattleMaster import (
    FighterBattleMasterCustomStarterClassArgs,
)
from CharacterContent.Classes.SubClasses2024.WarlockArchfey import (
    WarlockArchfeyLevel3,
    WarlockArchfeyLevel5,
    WarlockArchfeyMulticlassBuilder,
)
from core.definitions import Ability, Skill
from CharacterContent.Features.CharacterFeats import (
    Backgrounds,
    GeneralFeats,
    OriginFeats,
)
from CharacterContent.Features.CombatFeatures import FightingStyles
from CharacterContent.Items import Weapons
from CharacterContent.Invocations.Definitions import (
    InvocationsLevel0,
    InvocationsLevel2,
    InvocationsLevel5,
)
from CharacterContent.Species import Human
from model.ability_scores import StandardArrayAbilityScores
from CharacterContent.Spells import SpellClasses as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=FighterBattleMasterCustomStarterClassArgs(
            skills=[
                Skill.ACROBATICS,
                Skill.ATHLETICS,
            ],
        ),
        base_class_level=1,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=13,
            dexterity=12,
            constitution=14,
            intelligence=8,
            wisdom=10,
            charisma=15,
        ),
        background_ability_bonuses=Backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.CONSTITUTION, 2),
                (Ability.CHARISMA, 1),
            ]
        ),
        background_skill_proficiencies=Backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.INTIMIDATION,
                Skill.PERSUASION,
            ]
        ),
        add_default_equipment=True,
        origin_feat=OriginFeats.Tough(),
        armor=[],
        weapons=[
            Weapons.Greatsword(
                ability=Ability.CHARISMA,
            ),
        ],
        base_class_level_features=ClassBuilder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: FighterLevel1(
                    weapon_mastery_1=Weapons.Longsword(),
                    weapon_mastery_2=Weapons.Flail(),
                    weapon_mastery_3=Weapons.Greatsword(),
                    fighting_style=FightingStyles.Defense(),
                ),
            },
            subclass_features_by_level={},
        ),
    )


def get_multiclass_builder():
    return WarlockArchfeyMulticlassBuilder(
        warlock_level=5,
        warlock_level_features=ClassBuilder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: WarlockLevel1(
                    cantrip_1=Spells.TrueStrike,
                    cantrip_2=Spells.MageHand,
                    spell_1=Spells.CharmPerson,
                    spell_2=Spells.Hex,
                    eldritch_invocation=InvocationsLevel0.PACT_OF_THE_BLADE,  # InvocationsLevel0.ELDRITCH_MIND,
                ),
                2: WarlockLevel2(
                    spell=Spells.TashasHideousLaughter,
                    eldritch_invocation_1=InvocationsLevel2.AGONIZING_BLAST,
                    eldritch_invocation_2=InvocationsLevel2.REPELLING_BLAST,
                ),
                3: WarlockLevel3(
                    spell=Spells.MirrorImage,
                ),
                4: WarlockLevel4(
                    general_feat=GeneralFeats.GreatWeaponMaster(
                        character_level=4,
                        ability=Ability.STRENGTH,
                    ),
                    cantrip=Spells.MinorIllusion,
                    spell=Spells.SpiderClimb,
                ),
                5: WarlockLevel5(
                    spell=Spells.MajorImage,
                    eldritch_invocation_1=InvocationsLevel5.GAZE_OF_TWO_MINDS,
                    eldritch_invocation_2=InvocationsLevel5.ONE_WITH_SHADOWS,
                ),
            },
            subclass_features_by_level={
                3: WarlockArchfeyLevel3(),
                5: WarlockArchfeyLevel5(),
            },
        ),
        replace_spells={
            Spells.TashasHideousLaughter: Spells.HungerOfHadar,
            Spells.CharmPerson: Spells.Suggestion,
        },
    )


class Y2024WarlockArchfeyCaelumBladefeyCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Caelum Bladefey",
            starter_class_builder=get_starter_class_builder(),
            species_builder=Human.HumanSpeciesBuilder(
                skill_proficiency=Skill.DECEPTION,
                origin_feat=OriginFeats.Skilled(
                    skills=[
                        Skill.ANIMAL_HANDLING,
                        Skill.MEDICINE,
                        Skill.NATURE,
                    ]
                ),
            ),
            multiclass_builders=[get_multiclass_builder()],
        )
