from Builds.CharacterBuilder import CharacterBuilder
from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.ClassBuilder import StarterClassBuilder
from CharacterContent.Classes.BaseClasses.PaladinBase import (
    PaladinLevel1,
    PaladinLevel2,
    PaladinLevel3,
    PaladinLevel4,
    PaladinLevel5,
)
from CharacterContent.Classes.SubClasses2024.PaladinGlory import (
    PaladinGloryCustomStarterClassArgs,
    PaladinGloryLevel3,
    PaladinGloryLevel5,
)
from core.definitions import Ability, Skill
from CharacterContent.Features.CharacterFeats import (
    Backgrounds,
    GeneralFeats,
    OriginFeats,
)
from CharacterContent.Features.CombatFeatures import FightingStyles
from CharacterContent.Items import Weapons
from CharacterContent.Species import Human
from model.ability_scores import StandardArrayAbilityScores
from CharacterContent.Spells import SpellClasses as Spells


# Paladin 5 (half caster, single class).
# Expected spell slots: {1: 4, 2: 2}  — (5+1)//2 = 3 → full caster level 3
def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=PaladinGloryCustomStarterClassArgs(
            skills=[
                Skill.ATHLETICS,
                Skill.MEDICINE,
            ],
        ),
        base_class_level=5,
        abilities=StandardArrayAbilityScores(
            strength=15,
            dexterity=10,
            constitution=13,
            intelligence=8,
            wisdom=12,
            charisma=14,
        ),
        background_ability_bonuses=Backgrounds.FreeBackgroundAbilityBonus(
            [(Ability.STRENGTH, 2), (Ability.CHARISMA, 1)]
        ),
        background_skill_proficiencies=Backgrounds.FreeBackgroundSkillProficiency(
            [Skill.INTIMIDATION, Skill.PERSUASION]
        ),
        add_default_equipment=True,
        origin_feat=OriginFeats.Tough(),
        armor=[],
        weapons=[],
        base_class_level_features=ClassBuilder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: PaladinLevel1(
                    weapon_mastery_1=Weapons.Longsword(),
                    weapon_mastery_2=Weapons.Javelin(),
                    spell_1=Spells.DetectPoisonAndDisease,
                    spell_2=Spells.DivineFavor,
                ),
                2: PaladinLevel2(
                    fighting_style=FightingStyles.Defense(),
                    spell=Spells.ShieldOfFaith,
                ),
                3: PaladinLevel3(
                    spell=Spells.Bless,
                ),
                4: PaladinLevel4(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        [(Ability.CHARISMA, 2)]
                    ),
                    spell=Spells.CureWounds,
                ),
                5: PaladinLevel5(
                    spell=Spells.ZoneOfTruth,
                ),
            },
            subclass_features_by_level={
                3: PaladinGloryLevel3(),
                5: PaladinGloryLevel5(),
            },
        ),
    )


class SpellSlotTestPaladin5CharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Spell Slot Test Paladin 5",
            starter_class_builder=get_starter_class_builder(),
            species_builder=Human.HumanSpeciesBuilder(
                skill_proficiency=Skill.PERCEPTION,
                origin_feat=OriginFeats.Skilled(
                    skills=[Skill.INVESTIGATION, Skill.NATURE, Skill.SURVIVAL]
                ),
            ),
        )
