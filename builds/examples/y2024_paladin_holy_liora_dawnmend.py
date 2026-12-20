"""Example build: Paladin Oath of the Holy (World of Warcraft). A Charisma-forward support paladin with a Longsword and Shield."""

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
from character_content.classes.subclasses_2024.paladin_holy import (
    PaladinHolyCustomStarterClassArgs,
    PaladinHolyLevel3,
    PaladinHolyLevel5,
    PaladinHolyLevel7,
    PaladinHolyLevel9,
    PaladinHolyLevel13,
    PaladinHolyLevel15,
    PaladinHolyLevel17,
    PaladinHolyLevel20,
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
        non_generic_arguments=PaladinHolyCustomStarterClassArgs(
            skills=[
                Skill.MEDICINE,
                Skill.PERSUASION,
            ],
        ),
        base_class_level=20,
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
                (Ability.CHARISMA, 2),
                (Ability.CONSTITUTION, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.RELIGION,
                Skill.INSIGHT,
            ]
        ),
        add_default_equipment=True,
        origin_feat=origin_feats.Healer(),
        armor=[],
        weapons=[],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: PaladinLevel1(
                    weapon_mastery_1=weapons.Longsword(),
                    weapon_mastery_2=weapons.Javelin(),
                    spell_1=Spells.Bless,
                    spell_2=Spells.ShieldOfFaith,
                ),
                2: PaladinLevel2(
                    fighting_style=fighting_styles.Protection(),
                    spell=Spells.DivineFavor,
                ),
                3: PaladinLevel3(
                    spell=Spells.ProtectionFromEvilAndGood,
                ),
                4: PaladinLevel4(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.CHARISMA, 2),
                        ]
                    ),
                    spell=Spells.Heroism,
                ),
                5: PaladinLevel5(
                    spell=Spells.Aid,
                ),
                6: PaladinLevel6(),
                7: PaladinLevel7(
                    spell=Spells.WardingBond,
                ),
                8: PaladinLevel8(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.CONSTITUTION, 2),
                        ]
                    ),
                ),
                9: PaladinLevel9(
                    spell_1=Spells.Revivify,
                    spell_2=Spells.AuraOfVitality,
                ),
                10: PaladinLevel10(),
                11: PaladinLevel11(
                    spell=Spells.Daylight,
                ),
                12: PaladinLevel12(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.STRENGTH, 2),
                        ]
                    ),
                ),
                13: PaladinLevel13(
                    spell=Spells.AuraOfPurity,
                ),
                14: PaladinLevel14(),
                15: PaladinLevel15(
                    spell=Spells.Banishment,
                ),
                16: PaladinLevel16(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.WISDOM, 2),
                        ]
                    ),
                ),
                17: PaladinLevel17(
                    spell_1=Spells.RaiseDead,
                    spell_2=Spells.CircleOfPower,
                ),
                18: PaladinLevel18(),
                19: PaladinLevel19(
                    epic_boon=epic_boon.DummyEpicBoon(),
                    spell=Spells.HolyWeapon,
                ),
                20: PaladinLevel20(),
            },
            subclass_features_by_level={
                3: PaladinHolyLevel3(),
                5: PaladinHolyLevel5(),
                7: PaladinHolyLevel7(),
                9: PaladinHolyLevel9(),
                13: PaladinHolyLevel13(),
                15: PaladinHolyLevel15(),
                17: PaladinHolyLevel17(),
                20: PaladinHolyLevel20(),
            },
        ),
    )


class Y2024PaladinHolyLioraDawnmendCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Liora Dawnmend",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.PERCEPTION,
                origin_feat=origin_feats.Skilled(
                    skills=[
                        Skill.ATHLETICS,
                        Skill.HISTORY,
                        Skill.ARCANA,
                    ]
                ),
            ),
        )
