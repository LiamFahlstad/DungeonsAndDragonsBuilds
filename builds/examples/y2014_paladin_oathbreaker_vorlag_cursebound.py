"""Example build: Paladin Oathbreaker (2014 rules)."""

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
from character_content.classes.subclasses_2014.paladin_oathbreaker import (
    PaladinOathbreakerLevel3,
    PaladinOathbreakerLevel5,
    PaladinOathbreakerLevel7,
    PaladinOathbreakerLevel9,
    PaladinOathbreakerLevel13,
    PaladinOathbreakerLevel15,
    PaladinOathbreakerLevel17,
    PaladinOathbreakerLevel18,
    PaladinOathbreakerLevel20,
    PaladinOathbreakerCustomStarterClassArgs,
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
from character_content.species import human
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=PaladinOathbreakerCustomStarterClassArgs(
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
                Skill.PERFORMANCE,
                Skill.DECEPTION,
            ]
        ),
        add_default_equipment=True,
        origin_feat=origin_feats.Tough(),
        armor=[],
        weapons=[
            weapons.Longsword(ability=Ability.STRENGTH),
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: PaladinLevel1(
                    weapon_mastery_1=weapons.Longsword(),
                    weapon_mastery_2=weapons.Javelin(),
                    spell_1=Spells.WrathfulSmite,
                    spell_2=Spells.Command,
                ),
                2: PaladinLevel2(
                    fighting_style=fighting_styles.GreatWeaponFighting(),
                    spell=Spells.DivineFavor,
                ),
                3: PaladinLevel3(
                    spell=Spells.SearingSmite,
                ),
                4: PaladinLevel4(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.STRENGTH, 2),
                        ]
                    ),
                    spell=Spells.CureWounds,
                ),
                5: PaladinLevel5(
                    spell=Spells.ShiningSmite,
                ),
                6: PaladinLevel6(),
                7: PaladinLevel7(
                    spell=Spells.MagicWeapon,
                ),
                8: PaladinLevel8(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.CHARISMA, 2),
                        ]
                    ),
                ),
                9: PaladinLevel9(
                    spell_1=Spells.BlindingSmite,
                    spell_2=Spells.CrusadersMantle,
                ),
                10: PaladinLevel10(),
                11: PaladinLevel11(
                    spell=Spells.ElementalWeapon,
                ),
                12: PaladinLevel12(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.STRENGTH, 2),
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
                            (Ability.CHARISMA, 2),
                        ]
                    ),
                ),
                17: PaladinLevel17(
                    spell_1=Spells.DestructiveWave,
                    spell_2=Spells.Geas,
                ),
                18: PaladinLevel18(),
                19: PaladinLevel19(
                    epic_boon=epic_boon.DummyEpicBoon(),
                    spell=Spells.BanishingSmite,
                ),
                20: PaladinLevel20(),
            },
            subclass_features_by_level={
                3: PaladinOathbreakerLevel3(),
                5: PaladinOathbreakerLevel5(),
                7: PaladinOathbreakerLevel7(),
                9: PaladinOathbreakerLevel9(),
                13: PaladinOathbreakerLevel13(),
                15: PaladinOathbreakerLevel15(),
                17: PaladinOathbreakerLevel17(),
                18: PaladinOathbreakerLevel18(),
                20: PaladinOathbreakerLevel20(),
            },
        ),
        replace_spells={},
    )


class Y2014PaladinOathbreakerVorlagCurseboundCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Vorlag Cursebound",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.PERSUASION,
                origin_feat=origin_feats.Alert(),
            ),
        )
