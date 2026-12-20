"""Example build: Paladin Oath of the Watchers (2014 rules). Demonstrates the subclass up through level 20."""

from Builds.CharacterBuilder import CharacterBuilder
from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.ClassBuilder import StarterClassBuilder
from CharacterContent.Classes.BaseClasses.PaladinBase import (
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
from CharacterContent.Classes.SubClasses2014.PaladinWatchers import (
    PaladinWatchersLevel3,
    PaladinWatchersLevel5,
    PaladinWatchersLevel7,
    PaladinWatchersLevel9,
    PaladinWatchersLevel13,
    PaladinWatchersLevel15,
    PaladinWatchersLevel17,
    PaladinWatchersLevel18,
    PaladinWatchersLevel20,
    PaladinWatchersCustomStarterClassArgs,
)
from core.definitions import Ability, Skill
from CharacterContent.Features.CharacterFeats import (
    Backgrounds,
    EpicBoon,
    GeneralFeats,
    OriginFeats,
)
from CharacterContent.Features.CombatFeatures import FightingStyles
from CharacterContent.Items import Weapons
from CharacterContent.Species import Human
from model.ability_scores import StandardArrayAbilityScores
from CharacterContent.Spells import SpellClasses as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=PaladinWatchersCustomStarterClassArgs(
            skills=[
                Skill.INSIGHT,
                Skill.RELIGION,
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
        background_ability_bonuses=Backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.STRENGTH, 2),
                (Ability.CHARISMA, 1),
            ]
        ),
        background_skill_proficiencies=Backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.ATHLETICS,
                Skill.PERCEPTION,
            ]
        ),
        add_default_equipment=True,
        origin_feat=OriginFeats.Alert(),
        armor=[],
        weapons=[
            Weapons.Longsword(ability=Ability.STRENGTH),
        ],
        base_class_level_features=ClassBuilder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: PaladinLevel1(
                    weapon_mastery_1=Weapons.Longsword(),
                    weapon_mastery_2=Weapons.Javelin(),
                    spell_1=Spells.Bless,
                    spell_2=Spells.ShieldOfFaith,
                ),
                2: PaladinLevel2(
                    fighting_style=FightingStyles.Defense(),
                    spell=Spells.DivineFavor,
                ),
                3: PaladinLevel3(
                    spell=Spells.Heroism,
                ),
                4: PaladinLevel4(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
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
                    general_feat=GeneralFeats.AbilityScoreImprovement(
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
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        [
                            (Ability.STRENGTH, 2),
                        ]
                    ),
                ),
                13: PaladinLevel13(
                    spell=Spells.DeathWard,
                ),
                14: PaladinLevel14(),
                15: PaladinLevel15(
                    spell=Spells.StaggeringSmite,
                ),
                16: PaladinLevel16(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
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
                    epic_boon=EpicBoon.DummyEpicBoon(),
                    spell=Spells.HolyWeapon,
                ),
                20: PaladinLevel20(),
            },
            subclass_features_by_level={
                3: PaladinWatchersLevel3(),
                5: PaladinWatchersLevel5(),
                7: PaladinWatchersLevel7(),
                9: PaladinWatchersLevel9(),
                13: PaladinWatchersLevel13(),
                15: PaladinWatchersLevel15(),
                17: PaladinWatchersLevel17(),
                18: PaladinWatchersLevel18(),
                20: PaladinWatchersLevel20(),
            },
        ),
        replace_spells={},
    )


class Y2014PaladinWatchersArgusFarwatchCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Argus Farwatch",
            starter_class_builder=get_starter_class_builder(),
            species_builder=Human.HumanSpeciesBuilder(
                skill_proficiency=Skill.DECEPTION,
                origin_feat=OriginFeats.Skilled(
                    [Skill.INTIMIDATION, Skill.PERFORMANCE, Skill.PERSUASION]
                ),
            ),
        )
