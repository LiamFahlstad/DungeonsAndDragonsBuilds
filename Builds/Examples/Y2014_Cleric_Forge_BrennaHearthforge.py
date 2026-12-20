"""Example build: Cleric Forge Domain (2014 rules). Demonstrates the subclass up through level 17."""

from Builds.CharacterBuilder import CharacterBuilder
from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.ClassBuilder import StarterClassBuilder
from CharacterContent.Classes.BaseClasses.ClericBase import (
    ClericLevel1,
    ClericLevel2,
    ClericLevel3,
    ClericLevel4,
    ClericLevel5,
    ClericLevel6,
    ClericLevel7,
    ClericLevel8,
    ClericLevel9,
    ClericLevel10,
    ClericLevel11,
    ClericLevel12,
    ClericLevel13,
    ClericLevel14,
    ClericLevel15,
    ClericLevel16,
    ClericLevel17,
    DivineOrderProtectorChoice,
    DivineStrikeChoice,
)
from CharacterContent.Classes.SubClasses2014.ClericForge import (
    ClericForgeCustomStarterClassArgs,
    ClericForgeLevel3,
    ClericForgeLevel6,
    ClericForgeLevel17,
)
from core.definitions import Ability, Skill
from CharacterContent.Features.CharacterFeats import (
    Backgrounds,
    GeneralFeats,
    OriginFeats,
)
from CharacterContent.Species import Dwarf
from model.ability_scores import StandardArrayAbilityScores
from CharacterContent.ToolProficiencies.Proficiencies import SmithsTools
from CharacterContent.Spells import SpellClasses as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=ClericForgeCustomStarterClassArgs(
            skills=[
                Skill.INSIGHT,
                Skill.MEDICINE,
            ],
        ),
        base_class_level=17,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=15,
            dexterity=10,
            constitution=14,
            intelligence=8,
            wisdom=13,
            charisma=12,
        ),
        background_ability_bonuses=Backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.STRENGTH, 2),
                (Ability.CONSTITUTION, 1),
            ]
        ),
        background_skill_proficiencies=Backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.HISTORY,
                Skill.ATHLETICS,
            ]
        ),
        add_default_equipment=True,
        origin_feat=OriginFeats.Tough(),
        armor=[],
        weapons=[],
        base_class_level_features=ClassBuilder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: ClericLevel1(
                    cantrip_1=Spells.Guidance,
                    cantrip_2=Spells.SacredFlame,
                    cantrip_3=Spells.Mending,
                    spell_1=Spells.HealingWord,
                    spell_2=Spells.Bless,
                    spell_3=Spells.ShieldOfFaith,
                    spell_4=Spells.DetectMagic,
                    divine_order=DivineOrderProtectorChoice(),
                ),
                2: ClericLevel2(
                    spell=Spells.Command,
                ),
                3: ClericLevel3(
                    spell=Spells.Aid,
                ),
                4: ClericLevel4(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        [
                            (Ability.STRENGTH, 1),
                            (Ability.CONSTITUTION, 1),
                        ]
                    ),
                    cantrip=Spells.TollTheDead,
                    spell=Spells.EnhanceAbility,
                ),
                5: ClericLevel5(
                    spell_1=Spells.AuraOfVitality,
                    spell_2=Spells.BeaconOfHope,
                ),
                6: ClericLevel6(
                    spell=Spells.DispelMagic,
                ),
                7: ClericLevel7(
                    spell=Spells.LesserRestoration,
                    blessed_strikes=DivineStrikeChoice(),
                ),
                8: ClericLevel8(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        [
                            (Ability.WISDOM, 2),
                        ]
                    ),
                    spell=Spells.FreedomOfMovement,
                ),
                9: ClericLevel9(
                    spell_1=Spells.FlameStrike,
                    spell_2=Spells.GreaterRestoration,
                ),
                10: ClericLevel10(
                    cantrip=Spells.Resistance,
                    spell=Spells.MassCureWounds,
                ),
                11: ClericLevel11(
                    spell=Spells.Heal,
                ),
                12: ClericLevel12(
                    general_feat=GeneralFeats.AbilityScoreImprovement(
                        [
                            (Ability.CONSTITUTION, 1),
                            (Ability.WISDOM, 1),
                        ]
                    ),
                ),
                13: ClericLevel13(
                    spell=Spells.ConjureCelestial,
                ),
                14: ClericLevel14(),
                15: ClericLevel15(
                    spell=Spells.Earthquake,
                ),
                16: ClericLevel16(
                    general_feat=GeneralFeats.WarCaster(
                        character_level=16,
                        ability=Ability.WISDOM,
                    ),
                ),
                17: ClericLevel17(
                    spell=Spells.Gate,
                ),
            },
            subclass_features_by_level={
                3: ClericForgeLevel3(),
                6: ClericForgeLevel6(),
                17: ClericForgeLevel17(),
            },
        ),
        tool_proficiencies=[SmithsTools()],
        replace_spells={},
    )


class Y2014ClericForgeBrennaHearthforgeCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Brenna Hearthforge",
            starter_class_builder=get_starter_class_builder(),
            species_builder=Dwarf.DwarfSpeciesBuilder(),
        )
