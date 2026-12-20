"""Example build: Ranger Beast Master. Adapted from an optimized reference build to demonstrate this subclass."""

from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.ranger_base import (
    RangerLevel1,
    RangerLevel2,
    RangerLevel3,
    RangerLevel4,
    RangerLevel5,
    RangerLevel6,
    RangerLevel7,
    RangerLevel8,
    RangerLevel9,
    RangerLevel10,
    RangerLevel11,
    RangerLevel12,
    RangerLevel13,
    RangerLevel14,
    RangerLevel15,
    RangerLevel16,
    RangerLevel17,
    RangerLevel18,
    RangerLevel19,
    RangerLevel20,
)
from character_content.classes.subclasses_2024.ranger_beast_master import (
    RangerBeastMasterCustomStarterClassArgs,
    RangerBeastMasterLevel3,
    RangerBeastMasterLevel7,
    RangerBeastMasterLevel11,
    RangerBeastMasterLevel15,
)
from rules.abilities import Ability, Skill
from rules.damage import DamageType
from character_content.features.character_feats import (
    backgrounds,
    epic_boon,
    general_feats,
    origin_feats,
)
from character_content.features.class_features.ranger.primal_companions import (
    CompanionType,
)
from character_content.features.combat_features import fighting_styles
from character_content.items import weapons
from character_content.species import gnome
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=RangerBeastMasterCustomStarterClassArgs(
            skills=[
                Skill.ATHLETICS,
                Skill.INVESTIGATION,
                Skill.PERCEPTION,
            ],
        ),
        base_class_level=20,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=10,
            dexterity=15,
            constitution=12,
            intelligence=14,
            wisdom=13,
            charisma=8,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.DEXTERITY, 2),
                (Ability.WISDOM, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.SLEIGHT_OF_HAND,
                Skill.ACROBATICS,
            ]
        ),
        add_default_equipment=True,
        origin_feat=origin_feats.Tough(),
        armor=[],
        weapons=[],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: RangerLevel1(
                    weapon_mastery_1=weapons.Longbow(),
                    weapon_mastery_2=weapons.Scimitar(),
                    spell_1=Spells.CureWounds,
                    spell_2=Spells.EnsnaringStrike,
                ),
                2: RangerLevel2(
                    skill_expertise=Skill.PERCEPTION,
                    fighting_style=fighting_styles.Archery(),
                    spell=Spells.AnimalFriendship,
                ),
                3: RangerLevel3(
                    spell=Spells.Goodberry,
                ),
                4: RangerLevel4(
                    general_feat=general_feats.Sharpshooter(
                        character_level=4,
                        ability=Ability.DEXTERITY,
                    ),
                    spell=Spells.Entangle,
                ),
                5: RangerLevel5(
                    spell=Spells.Barkskin,
                ),
                6: RangerLevel6(),
                7: RangerLevel7(
                    spell=Spells.LesserRestoration,
                ),
                8: RangerLevel8(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.WISDOM, 2),
                        ]
                    ),
                ),
                9: RangerLevel9(
                    skill_expertise_1=Skill.ATHLETICS,
                    skill_expertise_2=Skill.INVESTIGATION,
                    spell_1=Spells.ConjureAnimals,
                    spell_2=Spells.SpikeGrowth,
                ),
                10: RangerLevel10(),
                11: RangerLevel11(
                    spell=Spells.DispelMagic,
                ),
                12: RangerLevel12(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.CONSTITUTION, 2),
                        ]
                    ),
                ),
                13: RangerLevel13(
                    spell=Spells.ConjureWoodlandBeings,
                ),
                14: RangerLevel14(),
                15: RangerLevel15(
                    spell=Spells.FreedomOfMovement,
                ),
                16: RangerLevel16(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.WISDOM, 2),
                        ]
                    ),
                ),
                17: RangerLevel17(
                    spell_1=Spells.SwiftQuiver,
                    spell_2=Spells.ConjureVolley,
                ),
                18: RangerLevel18(),
                19: RangerLevel19(
                    epic_boon=epic_boon.DummyEpicBoon(),
                    spell=Spells.GreaterRestoration,
                ),
                20: RangerLevel20(),
            },
            subclass_features_by_level={
                3: RangerBeastMasterLevel3(
                    companion_type=CompanionType.BEAST_OF_THE_LAND,
                    damage_type=DamageType.SLASHING,
                ),
                7: RangerBeastMasterLevel7(),
                11: RangerBeastMasterLevel11(),
                15: RangerBeastMasterLevel15(),
            },
        ),
        replace_spells={},
    )


class Y2024RangerBeastMasterFennWildstriderCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Fenn Wildstrider",
            starter_class_builder=get_starter_class_builder(),
            species_builder=gnome.RockGnomeSpeciesBuilder(),
        )
