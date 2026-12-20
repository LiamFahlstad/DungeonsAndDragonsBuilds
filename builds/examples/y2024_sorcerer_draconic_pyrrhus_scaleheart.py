"""Example build: Sorcerer Draconic Bloodline. Adapted from an optimized reference build to demonstrate this subclass."""

from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.sorcerer_base import (
    SorcererLevel1,
    SorcererLevel2,
    SorcererLevel3,
    SorcererLevel4,
    SorcererLevel5,
)
from character_content.classes.subclasses_2024.sorcerer_draconic import (
    SorcererDraconicCustomStarterClassArgs,
    SorcererDraconicLevel3,
    SorcererDraconicLevel5,
)
from rules.abilities import Ability, Skill
from character_content.features.character_feats import (
    backgrounds,
    general_feats,
    origin_feats,
)
from character_content.items import weapons
from character_content.features.species_features import dragonborn_features
from character_content.species import dragonborn
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=SorcererDraconicCustomStarterClassArgs(
            skills=[
                Skill.ARCANA,
                Skill.INTIMIDATION,
            ],
        ),
        base_class_level=5,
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
                (Ability.CHARISMA, 2),
                (Ability.DEXTERITY, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.INSIGHT,
                Skill.PERSUASION,
            ]
        ),
        add_default_equipment=False,
        origin_feat=origin_feats.Lucky(),
        weapons=[
            weapons.Spear(),
            weapons.Dagger(),
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: SorcererLevel1(
                    cantrip_1=Spells.FireBolt,
                    cantrip_2=Spells.Prestidigitation,
                    cantrip_3=Spells.Light,
                    cantrip_4=Spells.ShockingGrasp,
                    spell_1=Spells.Shield,
                    spell_2=Spells.BurningHands,
                ),
                2: SorcererLevel2(
                    spell_1=Spells.FalseLife,
                    spell_2=Spells.MagicMissile,
                ),
                3: SorcererLevel3(
                    spell_1=Spells.ScorchingRay,
                    spell_2=Spells.MirrorImage,
                ),
                4: SorcererLevel4(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [(Ability.CHARISMA, 2)]
                    ),
                    cantrip=Spells.MageHand,
                    spell=Spells.MistyStep,
                ),
                5: SorcererLevel5(
                    spell_1=Spells.Fireball,
                    spell_2=Spells.Counterspell,
                ),
            },
            subclass_features_by_level={
                3: SorcererDraconicLevel3(),
                5: SorcererDraconicLevel5(),
            },
        ),
    )


class Y2024SorcererDraconicPyrrhusScaleheartCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Pyrrhus Scaleheart",
            starter_class_builder=get_starter_class_builder(),
            species_builder=dragonborn.DragonbornSpeciesBuilder(
                dragon_ancestry_color=dragonborn_features.DragonColor.RED,
            ),
        )
