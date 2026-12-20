from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.fighter_base import FighterLevel1
from character_content.classes.base_classes.warlock_base import (
    WarlockLevel1,
    WarlockLevel2,
    WarlockLevel3,
    WarlockLevel4,
    WarlockLevel5,
)
from character_content.classes.subclasses_2024.fighter_battle_master import (
    FighterBattleMasterCustomStarterClassArgs,
)
from character_content.classes.subclasses_2024.warlock_archfey import (
    WarlockArchfeyLevel3,
    WarlockArchfeyLevel5,
    WarlockArchfeyMulticlassBuilder,
)
from rules.abilities import Ability, Skill
from character_content.features.character_feats import (
    backgrounds,
    general_feats,
    origin_feats,
)
from character_content.features.combat_features import fighting_styles
from character_content.items import weapons
from character_content.invocations.definitions import (
    InvocationsLevel0,
    InvocationsLevel2,
    InvocationsLevel5,
)
from character_content.species import human
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.spells import spell_classes as Spells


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
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.CONSTITUTION, 2),
                (Ability.CHARISMA, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.INTIMIDATION,
                Skill.PERSUASION,
            ]
        ),
        add_default_equipment=True,
        origin_feat=origin_feats.Tough(),
        armor=[],
        weapons=[
            weapons.Greatsword(
                ability=Ability.CHARISMA,
            ),
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: FighterLevel1(
                    weapon_mastery_1=weapons.Longsword(),
                    weapon_mastery_2=weapons.Flail(),
                    weapon_mastery_3=weapons.Greatsword(),
                    fighting_style=fighting_styles.Defense(),
                ),
            },
            subclass_features_by_level={},
        ),
    )


def get_multiclass_builder():
    return WarlockArchfeyMulticlassBuilder(
        warlock_level=5,
        warlock_level_features=class_builder.BaseClassLevelFeatures(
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
                    general_feat=general_feats.GreatWeaponMaster(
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
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.DECEPTION,
                origin_feat=origin_feats.Skilled(
                    skills=[
                        Skill.ANIMAL_HANDLING,
                        Skill.MEDICINE,
                        Skill.NATURE,
                    ]
                ),
            ),
            multiclass_builders=[get_multiclass_builder()],
        )
