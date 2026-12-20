from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.paladin_base import (
    PaladinLevel1,
    PaladinLevel2,
    PaladinLevel3,
    PaladinLevel4,
    PaladinLevel5,
    PaladinLevel6,
    PaladinLevel7,
    PaladinLevel8,
    PaladinLevel9,
    PaladinLevel10,
    PaladinLevel11,
    PaladinLevel12,
    PaladinLevel13,
    PaladinLevel14,
    PaladinLevel15,
    PaladinLevel16,
    PaladinLevel17,
    PaladinLevel18,
    PaladinLevel19,
)
from character_content.classes.base_classes.warlock_base import WarlockLevel1
from character_content.classes.subclasses_2024.paladin_devotion import (
    PaladinDevotionLevel3,
    PaladinDevotionLevel5,
    PaladinDevotionLevel7,
    PaladinDevotionLevel9,
    PaladinDevotionLevel13,
    PaladinDevotionLevel15,
    PaladinDevotionLevel17,
    PaladinDevotionMulticlassBuilder,
    PaladinDevotionCustomStarterClassArgs,
)
from character_content.classes.subclasses_2024.warlock_archfey import (
    WarlockArchfeyMulticlassBuilder,
)
from rules.abilities import Ability, Skill
from character_content.features.character_feats import (
    backgrounds,
    epic_boon,
    general_feats,
    origin_feats,
)
from character_content.features.combat_features import fighting_styles
from character_content.items import weapons
from character_content.invocations.definitions import InvocationsLevel0
from character_content.species import human
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=PaladinDevotionCustomStarterClassArgs(
            skills=[
                Skill.ATHLETICS,
                Skill.INSIGHT,
            ],
        ),
        base_class_level=1,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=14,
            dexterity=8,
            constitution=13,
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
                Skill.INTIMIDATION,
                Skill.PERSUASION,
            ]
        ),
        add_default_equipment=True,
        origin_feat=origin_feats.MagicInitiateWizard(
            cantrip_1=Spells.BladeWard,
            cantrip_2=Spells.Prestidigitation,
            spell=Spells.Shield,
            spell_casting_ability=Ability.CHARISMA,
        ),
        armor=[],
        weapons=[
            weapons.Greatsword(
                ability=Ability.STRENGTH,
            ),
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: PaladinLevel1(
                    weapon_mastery_1=weapons.Longsword(),
                    weapon_mastery_2=weapons.Greatsword(),
                    # Shield of Faith is deliberately not picked here - Oath
                    # of Devotion grants it automatically at level 3.
                    spell_1=Spells.CompelledDuel,
                    spell_2=Spells.DivineFavor,
                ),
            },
            subclass_features_by_level={},
        ),
    )


def get_warlock_multiclass_builder():
    return WarlockArchfeyMulticlassBuilder(
        warlock_level=1,
        warlock_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: WarlockLevel1(
                    cantrip_1=Spells.EldritchBlast,
                    cantrip_2=Spells.MinorIllusion,
                    spell_1=Spells.Hex,
                    spell_2=Spells.ArmorOfAgathys,
                    eldritch_invocation=InvocationsLevel0.PACT_OF_THE_BLADE,
                ),
            },
            subclass_features_by_level={},
        ),
        replace_spells={},
    )


def get_paladin_multiclass_builder():
    return PaladinDevotionMulticlassBuilder(
        paladin_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                # Level 1 is granted by the starter class builder; the
                # engine applies a given class level's features only once,
                # from whichever builder is processed first.
                2: PaladinLevel2(
                    fighting_style=fighting_styles.GreatWeaponFighting(),
                    spell=Spells.Command,
                ),
                3: PaladinLevel3(
                    spell=Spells.DetectMagic,
                ),
                4: PaladinLevel4(
                    general_feat=general_feats.GreatWeaponMaster(
                        character_level=5,
                        ability=Ability.STRENGTH,
                    ),
                    spell=Spells.Bless,
                ),
                5: PaladinLevel5(
                    spell=Spells.CureWounds,
                ),
                6: PaladinLevel6(),
                7: PaladinLevel7(
                    spell=Spells.LesserRestoration,
                ),
                8: PaladinLevel8(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.STRENGTH, 2),
                        ]
                    ),
                ),
                9: PaladinLevel9(
                    spell_1=Spells.BlindingSmite,
                    spell_2=Spells.CrusadersMantle,
                ),
                10: PaladinLevel10(),
                11: PaladinLevel11(
                    spell=Spells.Daylight,
                ),
                12: PaladinLevel12(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.CONSTITUTION, 2),
                        ]
                    ),
                ),
                13: PaladinLevel13(
                    spell=Spells.AuraOfLife,
                ),
                14: PaladinLevel14(),
                15: PaladinLevel15(
                    spell=Spells.Banishment,
                ),
                16: PaladinLevel16(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.CHARISMA, 2),
                        ]
                    ),
                ),
                17: PaladinLevel17(
                    spell_1=Spells.FindGreaterSteed,
                    spell_2=Spells.CircleOfPower,
                ),
                18: PaladinLevel18(),
                19: PaladinLevel19(
                    epic_boon=epic_boon.DummyEpicBoon(),
                    spell=Spells.HolyWeapon,
                ),
            },
            subclass_features_by_level={
                3: PaladinDevotionLevel3(),
                5: PaladinDevotionLevel5(),
                7: PaladinDevotionLevel7(),
                9: PaladinDevotionLevel9(),
                13: PaladinDevotionLevel13(),
                15: PaladinDevotionLevel15(),
                17: PaladinDevotionLevel17(),
            },
        ),
        paladin_level=19,
        replace_spells={},
    )


class Y2024PaladinDevotionElricPactswornCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Elric Pactsworn",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.DECEPTION,
                origin_feat=origin_feats.Skilled(
                    skills=[
                        Skill.PERFORMANCE,
                        Skill.MEDICINE,
                        Skill.RELIGION,
                    ]
                ),
            ),
            multiclass_builders=[
                get_warlock_multiclass_builder(),
                get_paladin_multiclass_builder(),
            ],
        )
