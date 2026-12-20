"""Example build: Cleric Twilight Domain (2014 rules). Demonstrates the subclass up through level 17."""

from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.cleric_base import (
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
from character_content.classes.subclasses_2014.cleric_twilight import (
    ClericTwilightCustomStarterClassArgs,
    ClericTwilightLevel3,
    ClericTwilightLevel6,
    ClericTwilightLevel17,
)
from rules.abilities import Ability, Skill
from character_content.features.character_feats import (
    backgrounds,
    general_feats,
    origin_feats,
)
from character_content.species import human
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=ClericTwilightCustomStarterClassArgs(
            skills=[
                Skill.INSIGHT,
                Skill.RELIGION,
            ],
        ),
        base_class_level=17,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=14,
            dexterity=10,
            constitution=13,
            intelligence=8,
            wisdom=15,
            charisma=12,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.WISDOM, 2),
                (Ability.CONSTITUTION, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.HISTORY,
                Skill.INTIMIDATION,
            ]
        ),
        add_default_equipment=True,
        origin_feat=origin_feats.Tough(),
        armor=[],
        weapons=[],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: ClericLevel1(
                    cantrip_1=Spells.Guidance,
                    cantrip_2=Spells.SacredFlame,
                    cantrip_3=Spells.Light,
                    spell_1=Spells.Sanctuary,
                    spell_2=Spells.Bless,
                    spell_3=Spells.DetectEvilAndGood,
                    spell_4=Spells.ShieldOfFaith,
                    divine_order=DivineOrderProtectorChoice(),
                ),
                2: ClericLevel2(
                    spell=Spells.Ceremony,
                ),
                3: ClericLevel3(
                    spell=Spells.Silence,
                ),
                4: ClericLevel4(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.WISDOM, 2),
                        ]
                    ),
                    cantrip=Spells.SpareTheDying,
                    spell=Spells.HoldPerson,
                ),
                5: ClericLevel5(
                    spell_1=Spells.Clairvoyance,
                    spell_2=Spells.SpiritGuardians,
                ),
                6: ClericLevel6(
                    spell=Spells.Daylight,
                ),
                7: ClericLevel7(
                    spell=Spells.FreedomOfMovement,
                    blessed_strikes=DivineStrikeChoice(),
                ),
                8: ClericLevel8(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.WISDOM, 2),
                        ]
                    ),
                    spell=Spells.GuardianOfFaith,
                ),
                9: ClericLevel9(
                    spell_1=Spells.Dawn,
                    spell_2=Spells.MassCureWounds,
                ),
                10: ClericLevel10(
                    cantrip=Spells.Resistance,
                    spell=Spells.Hallow,
                ),
                11: ClericLevel11(
                    spell=Spells.Sunbeam,
                ),
                12: ClericLevel12(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.CONSTITUTION, 2),
                        ]
                    ),
                ),
                13: ClericLevel13(
                    spell=Spells.Resurrection,
                ),
                14: ClericLevel14(),
                15: ClericLevel15(
                    spell=Spells.HolyAura,
                ),
                16: ClericLevel16(
                    general_feat=general_feats.WarCaster(
                        character_level=16,
                        ability=Ability.WISDOM,
                    ),
                ),
                17: ClericLevel17(
                    spell=Spells.MassHeal,
                ),
            },
            subclass_features_by_level={
                3: ClericTwilightLevel3(),
                6: ClericTwilightLevel6(),
                17: ClericTwilightLevel17(),
            },
        ),
        replace_spells={},
    )


class Y2014ClericTwilightVesperNightsongCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Vesper Nightsong",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.PERCEPTION,
                origin_feat=origin_feats.Skilled(
                    [Skill.ANIMAL_HANDLING, Skill.MEDICINE, Skill.SURVIVAL]
                ),
            ),
        )
