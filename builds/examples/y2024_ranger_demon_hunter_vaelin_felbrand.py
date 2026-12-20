"""Example build: Ranger Demon Hunter (Havoc). A dual-wielding Wisdom-fuelled glaive fighter, built to Ranger 20 to demonstrate every subclass feature."""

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
from character_content.classes.subclasses_2024.ranger_demon_hunter import (
    RangerDemonHunterCustomStarterClassArgs,
    RangerDemonHunterLevel3,
    RangerDemonHunterLevel5,
    RangerDemonHunterLevel7,
    RangerDemonHunterLevel9,
    RangerDemonHunterLevel11,
    RangerDemonHunterLevel13,
    RangerDemonHunterLevel15,
    RangerDemonHunterLevel17,
    RangerDemonHunterLevel18,
)
from rules.abilities import Ability, Skill
from character_content.features.character_feats import (
    backgrounds,
    epic_boon,
    general_feats,
    origin_feats,
)
from character_content.features.combat_features import fighting_styles
from character_content.features.subclass_features.ranger.ranger_demon_hunter_features import (
    DemonHunterSpecialization,
)
from character_content.items import weapons
from character_content.species import elf
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=RangerDemonHunterCustomStarterClassArgs(
            skills=[
                Skill.ATHLETICS,
                Skill.PERCEPTION,
                Skill.STEALTH,
            ],
        ),
        base_class_level=20,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=10,
            dexterity=15,
            constitution=13,
            intelligence=8,
            wisdom=14,
            charisma=12,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.DEXTERITY, 2),
                (Ability.WISDOM, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.INTIMIDATION,
                Skill.SURVIVAL,
            ]
        ),
        add_default_equipment=True,
        origin_feat=origin_feats.Alert(),
        armor=[],
        weapons=[],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: RangerLevel1(
                    weapon_mastery_1=weapons.Scimitar(),
                    weapon_mastery_2=weapons.Shortsword(),
                    spell_1=Spells.EnsnaringStrike,
                    spell_2=Spells.CureWounds,
                ),
                2: RangerLevel2(
                    skill_expertise=Skill.PERCEPTION,
                    fighting_style=fighting_styles.TwoWeaponFighting(),
                    spell=Spells.FogCloud,
                ),
                3: RangerLevel3(
                    spell=Spells.Entangle,
                ),
                4: RangerLevel4(
                    general_feat=general_feats.DualWielder(
                        character_level=4, ability=Ability.DEXTERITY
                    ),
                    spell=Spells.Goodberry,
                ),
                5: RangerLevel5(
                    spell=Spells.PassWithoutTrace,
                ),
                6: RangerLevel6(),
                7: RangerLevel7(
                    spell=Spells.SpikeGrowth,
                ),
                8: RangerLevel8(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.WISDOM, 2),
                        ]
                    ),
                ),
                9: RangerLevel9(
                    skill_expertise_1=Skill.STEALTH,
                    skill_expertise_2=Skill.SURVIVAL,
                    spell_1=Spells.ConjureAnimals,
                    spell_2=Spells.LesserRestoration,
                ),
                10: RangerLevel10(),
                11: RangerLevel11(
                    spell=Spells.DispelMagic,
                ),
                12: RangerLevel12(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.DEXTERITY, 2),
                        ]
                    ),
                ),
                13: RangerLevel13(
                    spell=Spells.FreedomOfMovement,
                ),
                14: RangerLevel14(),
                15: RangerLevel15(
                    spell=Spells.ConjureWoodlandBeings,
                ),
                16: RangerLevel16(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.WISDOM, 1),
                            (Ability.CONSTITUTION, 1),
                        ]
                    ),
                ),
                17: RangerLevel17(
                    spell_1=Spells.SwiftQuiver,
                    spell_2=Spells.GreaterRestoration,
                ),
                18: RangerLevel18(),
                19: RangerLevel19(
                    epic_boon=epic_boon.DummyEpicBoon(),
                    spell=Spells.TreeStride,
                ),
                20: RangerLevel20(),
            },
            subclass_features_by_level={
                3: RangerDemonHunterLevel3(
                    specialization=DemonHunterSpecialization.HAVOC
                ),
                5: RangerDemonHunterLevel5(
                    specialization=DemonHunterSpecialization.HAVOC
                ),
                7: RangerDemonHunterLevel7(),
                9: RangerDemonHunterLevel9(
                    specialization=DemonHunterSpecialization.HAVOC
                ),
                11: RangerDemonHunterLevel11(),
                13: RangerDemonHunterLevel13(
                    specialization=DemonHunterSpecialization.HAVOC
                ),
                15: RangerDemonHunterLevel15(),
                17: RangerDemonHunterLevel17(
                    specialization=DemonHunterSpecialization.HAVOC
                ),
                18: RangerDemonHunterLevel18(),
            },
        ),
        replace_spells={},
    )


class Y2024RangerDemonHunterVaelinFelbrandCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Vaelin Felbrand",
            starter_class_builder=get_starter_class_builder(),
            species_builder=elf.ElfSpeciesBuilder(
                elven_lineage=elf.ElvenLineage.HIGH_ELF,
                skill_proficiency=Skill.INSIGHT,
            ),
        )
