"""Example build: Paladin Oath of the Crown (2014 rules). Demonstrates the subclass up through level 20."""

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
from character_content.classes.subclasses_2014.paladin_crown import (
    PaladinCrownLevel3,
    PaladinCrownLevel5,
    PaladinCrownLevel7,
    PaladinCrownLevel9,
    PaladinCrownLevel13,
    PaladinCrownLevel15,
    PaladinCrownLevel17,
    PaladinCrownLevel20,
    PaladinCrownCustomStarterClassArgs,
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
        non_generic_arguments=PaladinCrownCustomStarterClassArgs(
            skills=[
                Skill.ATHLETICS,
                Skill.PERSUASION,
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
                Skill.DECEPTION,
                Skill.INTIMIDATION,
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
                    spell_1=Spells.Bless,
                    spell_2=Spells.ShieldOfFaith,
                ),
                2: PaladinLevel2(
                    fighting_style=fighting_styles.Defense(),
                    spell=Spells.DivineFavor,
                ),
                3: PaladinLevel3(
                    spell=Spells.Heroism,
                ),
                4: PaladinLevel4(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.STRENGTH, 2),
                        ]
                    ),
                    spell=Spells.ProtectionFromEvilAndGood,
                ),
                5: PaladinLevel5(
                    spell=Spells.MagicWeapon,
                ),
                6: PaladinLevel6(),
                7: PaladinLevel7(
                    spell=Spells.Aid,
                ),
                8: PaladinLevel8(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.CHARISMA, 2),
                        ]
                    ),
                ),
                9: PaladinLevel9(
                    spell_1=Spells.CrusadersMantle,
                    spell_2=Spells.RemoveCurse,
                ),
                10: PaladinLevel10(),
                11: PaladinLevel11(
                    spell=Spells.DispelMagic,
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
                    spell=Spells.DeathWard,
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
                    spell_2=Spells.DispelEvilAndGood,
                ),
                18: PaladinLevel18(),
                19: PaladinLevel19(
                    epic_boon=epic_boon.DummyEpicBoon(),
                    spell=Spells.HolyWeapon,
                ),
                20: PaladinLevel20(),
            },
            subclass_features_by_level={
                3: PaladinCrownLevel3(),
                5: PaladinCrownLevel5(),
                7: PaladinCrownLevel7(),
                9: PaladinCrownLevel9(),
                13: PaladinCrownLevel13(),
                15: PaladinCrownLevel15(),
                17: PaladinCrownLevel17(),
                20: PaladinCrownLevel20(),
            },
        ),
        replace_spells={},
    )


class Y2014PaladinCrownRegaliaTrueheartCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Regalia Trueheart",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.PERFORMANCE,
                origin_feat=origin_feats.Alert(),
            ),
        )
