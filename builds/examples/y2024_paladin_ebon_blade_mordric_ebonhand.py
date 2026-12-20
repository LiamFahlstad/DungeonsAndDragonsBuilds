"""Example build: Paladin Oath of the Ebon Blade (World of Warcraft). A Strength-based Unholy-rune death knight with a Greatsword."""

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
    PaladinLevel20,
)
from character_content.classes.subclasses_2024.paladin_ebon_blade import (
    PaladinEbonBladeCustomStarterClassArgs,
    PaladinEbonBladeLevel3,
    PaladinEbonBladeLevel5,
    PaladinEbonBladeLevel7,
    PaladinEbonBladeLevel9,
    PaladinEbonBladeLevel11,
    PaladinEbonBladeLevel13,
    PaladinEbonBladeLevel14,
    PaladinEbonBladeLevel15,
    PaladinEbonBladeLevel17,
    PaladinEbonBladeLevel20,
)
from rules.abilities import Ability, Skill
from rules.classes import PaladinEbonBladeRune
from character_content.features.character_feats import (
    backgrounds,
    epic_boon,
    general_feats,
    origin_feats,
)
from character_content.features.combat_features import fighting_styles
from character_content.items import weapons
from character_content.species import human
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=PaladinEbonBladeCustomStarterClassArgs(
            skills=[
                Skill.ATHLETICS,
                Skill.INTIMIDATION,
            ],
        ),
        base_class_level=20,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=15,
            dexterity=10,
            constitution=14,
            intelligence=8,
            wisdom=12,
            charisma=13,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.STRENGTH, 2),
                (Ability.CHARISMA, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.RELIGION,
                Skill.STEALTH,
            ]
        ),
        add_default_equipment=True,
        origin_feat=origin_feats.Tough(),
        armor=[],
        weapons=[],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: PaladinLevel1(
                    weapon_mastery_1=weapons.Greatsword(),
                    weapon_mastery_2=weapons.Javelin(),
                    spell_1=Spells.Command,
                    spell_2=Spells.DivineFavor,
                ),
                2: PaladinLevel2(
                    fighting_style=fighting_styles.GreatWeaponFighting(),
                    spell=Spells.WrathfulSmite,
                ),
                3: PaladinLevel3(
                    spell=Spells.ShieldOfFaith,
                ),
                4: PaladinLevel4(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.STRENGTH, 2),
                        ]
                    ),
                    spell=Spells.SearingSmite,
                ),
                5: PaladinLevel5(
                    spell=Spells.MagicWeapon,
                ),
                6: PaladinLevel6(),
                7: PaladinLevel7(
                    spell=Spells.BrandingSmite,
                ),
                8: PaladinLevel8(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.CHARISMA, 2),
                        ]
                    ),
                ),
                9: PaladinLevel9(
                    spell_1=Spells.SpiritShroud,
                    spell_2=Spells.RemoveCurse,
                ),
                10: PaladinLevel10(),
                11: PaladinLevel11(
                    spell=Spells.BlindingSmite,
                ),
                12: PaladinLevel12(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.CHARISMA, 2),
                        ]
                    ),
                ),
                13: PaladinLevel13(
                    spell=Spells.StaggeringSmite,
                ),
                14: PaladinLevel14(),
                15: PaladinLevel15(
                    spell=Spells.Banishment,
                ),
                16: PaladinLevel16(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.CONSTITUTION, 2),
                        ]
                    ),
                ),
                17: PaladinLevel17(
                    spell_1=Spells.BanishingSmite,
                    spell_2=Spells.DestructiveWave,
                ),
                18: PaladinLevel18(),
                19: PaladinLevel19(
                    epic_boon=epic_boon.DummyEpicBoon(),
                    spell=Spells.HolyWeapon,
                ),
                20: PaladinLevel20(),
            },
            subclass_features_by_level={
                3: PaladinEbonBladeLevel3(rune=PaladinEbonBladeRune.UNHOLY),
                5: PaladinEbonBladeLevel5(rune=PaladinEbonBladeRune.UNHOLY),
                7: PaladinEbonBladeLevel7(),
                9: PaladinEbonBladeLevel9(rune=PaladinEbonBladeRune.UNHOLY),
                11: PaladinEbonBladeLevel11(),
                13: PaladinEbonBladeLevel13(rune=PaladinEbonBladeRune.UNHOLY),
                14: PaladinEbonBladeLevel14(),
                15: PaladinEbonBladeLevel15(),
                17: PaladinEbonBladeLevel17(rune=PaladinEbonBladeRune.UNHOLY),
                20: PaladinEbonBladeLevel20(),
            },
        ),
    )


class Y2024PaladinEbonBladeMordricEbonhandCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Mordric Ebonhand",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.SURVIVAL,
                origin_feat=origin_feats.Skilled(
                    skills=[
                        Skill.PERCEPTION,
                        Skill.INSIGHT,
                        Skill.HISTORY,
                    ]
                ),
            ),
        )
