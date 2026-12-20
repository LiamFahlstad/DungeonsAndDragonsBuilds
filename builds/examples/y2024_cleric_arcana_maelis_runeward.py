"""Example build: Cleric Arcana Domain. Built to character level 17 to exercise every subclass feature."""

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
    ClericLevel18,
    ClericLevel19,
    ClericLevel20,
    DivineOrderProtectorChoice,
    DivineStrikeChoice,
)
from character_content.classes.subclasses_2024.cleric_arcana import (
    ClericArcanaCustomStarterClassArgs,
    ClericArcanaLevel3,
    ClericArcanaLevel5,
    ClericArcanaLevel6,
    ClericArcanaLevel7,
    ClericArcanaLevel9,
    ClericArcanaLevel17,
)
from rules.abilities import Ability, Skill
from character_content.features.character_feats import (
    backgrounds,
    epic_boon,
    general_feats,
    origin_feats,
)
from character_content.items import armor, weapons
from character_content.species import warforged
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=ClericArcanaCustomStarterClassArgs(
            skills=[
                Skill.HISTORY,
                Skill.INSIGHT,
            ],
        ),
        base_class_level=17,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=13,
            dexterity=8,
            constitution=14,
            intelligence=10,
            wisdom=15,
            charisma=12,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.WISDOM, 2),
                (Ability.STRENGTH, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.SURVIVAL,
                Skill.PERCEPTION,
            ]
        ),
        add_default_equipment=True,
        origin_feat=origin_feats.Tough(),
        armor=[
            armor.ChainMailArmor(),
        ],
        weapons=[
            weapons.Warhammer(player_has_mastery=False),
            weapons.Maul(player_has_mastery=False),
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: ClericLevel1(
                    cantrip_1=Spells.Guidance,
                    cantrip_2=Spells.TollTheDead,
                    cantrip_3=Spells.SacredFlame,
                    spell_1=Spells.HealingWord,
                    spell_2=Spells.Bless,
                    spell_3=Spells.CureWounds,
                    spell_4=Spells.GuidingBolt,
                    divine_order=DivineOrderProtectorChoice(),
                ),
                2: ClericLevel2(
                    spell=Spells.Sanctuary,
                ),
                3: ClericLevel3(
                    spell=Spells.SpiritualWeapon,
                ),
                4: ClericLevel4(
                    general_feat=general_feats.WarCaster(
                        character_level=4,
                        ability=Ability.WISDOM,
                    ),
                    cantrip=Spells.SpareTheDying,
                    spell=Spells.Aid,
                ),
                5: ClericLevel5(
                    spell_1=Spells.BestowCurse,
                    spell_2=Spells.AuraOfVitality,
                ),
                6: ClericLevel6(
                    spell=Spells.Revivify,
                ),
                7: ClericLevel7(
                    spell=Spells.LesserRestoration,
                    blessed_strikes=DivineStrikeChoice(),
                ),
                8: ClericLevel8(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.CONSTITUTION, 2),
                        ]
                    ),
                    spell=Spells.FreedomOfMovement,
                ),
                9: ClericLevel9(
                    spell_1=Spells.FlameStrike,
                    spell_2=Spells.Geas,
                ),
                10: ClericLevel10(
                    cantrip=Spells.Mending,
                    spell=Spells.CircleOfPower,
                ),
                11: ClericLevel11(
                    spell=Spells.TrueSeeing,
                ),
                12: ClericLevel12(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.WISDOM, 1),
                            (Ability.CONSTITUTION, 1),
                        ]
                    ),
                ),
                13: ClericLevel13(
                    spell=Spells.ConjureCelestial,
                ),
                14: ClericLevel14(),
                15: ClericLevel15(
                    spell=Spells.Regenerate,
                ),
                16: ClericLevel16(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.WISDOM, 2),
                        ]
                    ),
                ),
                17: ClericLevel17(
                    spell=Spells.Gate,
                ),
                19: ClericLevel19(
                    epic_boon=epic_boon.DummyEpicBoon(),
                    spell=Spells.MassHeal,
                ),
                18: ClericLevel18(
                    spell=Spells.PowerWordHeal,
                ),
                20: ClericLevel20(
                    spell=Spells.AstralProjection,
                ),
            },
            subclass_features_by_level={
                3: ClericArcanaLevel3(
                    skill=Skill.ARCANA,
                    cantrip_1=Spells.FireBolt,
                    cantrip_2=Spells.MageHand,
                ),
                5: ClericArcanaLevel5(),
                6: ClericArcanaLevel6(),
                7: ClericArcanaLevel7(),
                9: ClericArcanaLevel9(),
                17: ClericArcanaLevel17(
                    spell_6=Spells.GlobeOfInvulnerability,
                    spell_7=Spells.PrismaticSpray,
                    spell_8=Spells.MindBlank,
                    spell_9=Spells.TimeStop,
                ),
            },
        ),
        replace_spells={Spells.HealingWord: Spells.Augury},
    )


class Y2024ClericArcanaMaelisRunewardCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Maelis Runeward",
            starter_class_builder=get_starter_class_builder(),
            species_builder=warforged.WarforgedSpeciesBuilder(
                skill=Skill.MEDICINE,
            ),
        )
