"""Example build: Sorcerer Aberrant Mind. Demonstrates the Aberrant Sorcery subclass up through level 18."""

from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.sorcerer_base import (
    SorcererLevel1,
    SorcererLevel2,
    SorcererLevel3,
    SorcererLevel4,
    SorcererLevel5,
    SorcererLevel6,
    SorcererLevel7,
    SorcererLevel8,
    SorcererLevel9,
    SorcererLevel10,
    SorcererLevel11,
    SorcererLevel12,
    SorcererLevel13,
    SorcererLevel14,
    SorcererLevel15,
    SorcererLevel16,
    SorcererLevel17,
    SorcererLevel18,
)
from character_content.classes.subclasses_2024.sorcerer_aberrant import (
    SorcererAberrantCustomStarterClassArgs,
    SorcererAberrantLevel3,
    SorcererAberrantLevel5,
    SorcererAberrantLevel6,
    SorcererAberrantLevel7,
    SorcererAberrantLevel9,
    SorcererAberrantLevel14,
    SorcererAberrantLevel18,
)
from rules.abilities import Ability, Skill
from character_content.features.character_feats import (
    backgrounds,
    general_feats,
    origin_feats,
)
from character_content.items import weapons
from character_content.species import human
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=SorcererAberrantCustomStarterClassArgs(
            skills=[
                Skill.ARCANA,
                Skill.INSIGHT,
            ],
        ),
        base_class_level=18,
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
                (Ability.CONSTITUTION, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.DECEPTION,
                Skill.RELIGION,
            ]
        ),
        add_default_equipment=False,
        origin_feat=origin_feats.Lucky(),
        weapons=[
            weapons.Dagger(),
            weapons.Quarterstaff(),
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: SorcererLevel1(
                    cantrip_1=Spells.FireBolt,
                    cantrip_2=Spells.Prestidigitation,
                    cantrip_3=Spells.MageHand,
                    cantrip_4=Spells.Message,
                    spell_1=Spells.Shield,
                    spell_2=Spells.ChromaticOrb,
                ),
                2: SorcererLevel2(
                    spell_1=Spells.DetectMagic,
                    spell_2=Spells.MagicMissile,
                ),
                3: SorcererLevel3(
                    spell_1=Spells.MirrorImage,
                    spell_2=Spells.ScorchingRay,
                ),
                4: SorcererLevel4(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [(Ability.CHARISMA, 2)]
                    ),
                    cantrip=Spells.MinorIllusion,
                    spell=Spells.MistyStep,
                ),
                5: SorcererLevel5(
                    spell_1=Spells.Counterspell,
                    spell_2=Spells.HypnoticPattern,
                ),
                6: SorcererLevel6(
                    spell=Spells.Fear,
                ),
                7: SorcererLevel7(
                    spell=Spells.DimensionDoor,
                ),
                8: SorcererLevel8(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [(Ability.CHARISMA, 2)]
                    ),
                    spell=Spells.GreaterInvisibility,
                ),
                9: SorcererLevel9(
                    spell_1=Spells.DominatePerson,
                    spell_2=Spells.SynapticStatic,
                ),
                10: SorcererLevel10(
                    cantrip=Spells.TrueStrike,
                    spell=Spells.HoldMonster,
                ),
                11: SorcererLevel11(
                    spell=Spells.Disintegrate,
                ),
                12: SorcererLevel12(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [(Ability.CHARISMA, 2)]
                    ),
                ),
                13: SorcererLevel13(
                    spell=Spells.PlaneShift,
                ),
                14: SorcererLevel14(),
                15: SorcererLevel15(
                    spell=Spells.DominateMonster,
                ),
                16: SorcererLevel16(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [(Ability.CHARISMA, 2)]
                    ),
                ),
                17: SorcererLevel17(
                    spell=Spells.PsychicScream,
                ),
                18: SorcererLevel18(
                    spell=Spells.TimeStop,
                ),
            },
            subclass_features_by_level={
                3: SorcererAberrantLevel3(),
                5: SorcererAberrantLevel5(),
                6: SorcererAberrantLevel6(),
                7: SorcererAberrantLevel7(),
                9: SorcererAberrantLevel9(),
                14: SorcererAberrantLevel14(),
                18: SorcererAberrantLevel18(),
            },
        ),
    )


class Y2024SorcererAberrantMindNyssaVoidwhisperCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Nyssa Voidwhisper",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.PERCEPTION,
                origin_feat=origin_feats.Skilled(
                    skills=[
                        Skill.HISTORY,
                        Skill.INVESTIGATION,
                        Skill.NATURE,
                    ]
                ),
            ),
        )
