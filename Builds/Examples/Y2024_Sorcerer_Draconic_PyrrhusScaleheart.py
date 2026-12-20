"""Example build: Sorcerer Draconic Bloodline. Adapted from an optimized reference build to demonstrate this subclass."""

from Builds.CharacterBuilder import CharacterBuilder
from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.ClassBuilder import StarterClassBuilder
from CharacterContent.Classes.BaseClasses.SorcererBase import (
    SorcererLevel1,
    SorcererLevel2,
    SorcererLevel3,
    SorcererLevel4,
    SorcererLevel5,
)
from CharacterContent.Classes.SubClasses2024.SorcererDraconic import (
    SorcererDraconicCustomStarterClassArgs,
    SorcererDraconicLevel3,
    SorcererDraconicLevel5,
)
from core.definitions import Ability, Skill
from CharacterContent.Features.CharacterFeats import (
    Backgrounds,
    GeneralFeats,
    OriginFeats,
)
from CharacterContent.Items import Weapons
from CharacterContent.Features.SpeciesFeatures import DragonbornFeatures
from CharacterContent.Species import Dragonborn
from model.ability_scores import StandardArrayAbilityScores
from CharacterContent.Spells import SpellClasses as Spells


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
        background_ability_bonuses=Backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.CHARISMA, 2),
                (Ability.DEXTERITY, 1),
            ]
        ),
        background_skill_proficiencies=Backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.INSIGHT,
                Skill.PERSUASION,
            ]
        ),
        add_default_equipment=False,
        origin_feat=OriginFeats.Lucky(),
        weapons=[
            Weapons.Spear(),
            Weapons.Dagger(),
        ],
        base_class_level_features=ClassBuilder.BaseClassLevelFeatures(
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
                    general_feat=GeneralFeats.AbilityScoreImprovement(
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
            species_builder=Dragonborn.DragonbornSpeciesBuilder(
                dragon_ancestry_color=DragonbornFeatures.DragonColor.RED,
            ),
        )
