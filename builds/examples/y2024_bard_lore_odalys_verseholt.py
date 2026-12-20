"""Example build: Bard College of Lore. Adapted from an optimized reference build to demonstrate this subclass."""

from builds import character_builder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.bard_base import (
    BardLevel1,
    BardLevel2,
    BardLevel3,
    BardLevel4,
    BardLevel5,
    BardLevel6,
    BardLevel7,
    BardLevel8,
    BardLevel9,
    BardLevel10,
    BardLevel11,
    BardLevel12,
    BardLevel13,
    BardLevel14,
    BardLevel15,
    BardLevel16,
    BardLevel17,
    BardLevel18,
    BardLevel19,
    BardLevel20,
)
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.subclasses_2024.bard_lore import (
    BardLoreCustomStarterClassArgs,
    BardLoreLevel3,
    BardLoreLevel6,
    BardLoreLevel14,
)
from rules.abilities import Ability, Skill
from character_content.features.character_feats import (
    backgrounds,
    epic_boon,
    general_feats,
    origin_feats,
)
from character_content.species import gnome
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.tool_proficiencies.proficiencies import Dulcimer, Horn, Lute
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=BardLoreCustomStarterClassArgs(
            skills=[
                Skill.PERFORMANCE,
                Skill.PERSUASION,
                Skill.DECEPTION,
            ],
        ),
        base_class_level=20,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=8,
            dexterity=14,
            constitution=13,
            intelligence=10,
            wisdom=12,
            charisma=15,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.CHARISMA, 2),
                (Ability.DEXTERITY, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.INSIGHT,
                Skill.PERCEPTION,
            ]
        ),
        add_default_equipment=True,
        origin_feat=origin_feats.Tough(),
        armor=[],
        weapons=[],
        tool_proficiencies=[
            Lute(),
            Dulcimer(),
            Horn(),
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: BardLevel1(
                    cantrip_1=Spells.Thunderclap,
                    cantrip_2=Spells.MageHand,
                    spell_1=Spells.HealingWord,
                    spell_2=Spells.FaerieFire,
                    spell_3=Spells.AnimalFriendship,
                    spell_4=Spells.Heroism,
                ),
                2: BardLevel2(
                    spell=Spells.CharmPerson,
                    skill_expertise_1=Skill.PERFORMANCE,
                    skill_expertise_2=Skill.PERSUASION,
                ),
                3: BardLevel3(
                    spell=Spells.ComprehendLanguages,
                ),
                4: BardLevel4(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.CHARISMA, 1),
                            (Ability.DEXTERITY, 1),
                        ]
                    ),
                    cantrip=Spells.BladeWard,
                    spell=Spells.Aid,
                ),
                5: BardLevel5(
                    spell_1=Spells.BestowCurse,
                    spell_2=Spells.Fear,
                ),
                6: BardLevel6(
                    spell=Spells.DispelMagic,
                ),
                7: BardLevel7(
                    spell=Spells.LesserRestoration,
                ),
                8: BardLevel8(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.DEXTERITY, 2),
                        ]
                    ),
                    spell=Spells.FreedomOfMovement,
                ),
                9: BardLevel9(
                    spell_1=Spells.AlustrielsMooncloak,
                    spell_2=Spells.Geas,
                    skill_expertise_1=Skill.STEALTH,
                    skill_expertise_2=Skill.PERCEPTION,
                ),
                10: BardLevel10(
                    cantrip=Spells.ViciousMockery,
                    spell=Spells.LegendLore,
                ),
                11: BardLevel11(
                    spell=Spells.TrueSeeing,
                ),
                12: BardLevel12(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.CHARISMA, 1),
                            (Ability.CONSTITUTION, 1),
                        ]
                    ),
                ),
                13: BardLevel13(
                    spell=Spells.MordenkainensSword,
                ),
                14: BardLevel14(),
                15: BardLevel15(
                    spell=Spells.Regenerate,
                ),
                16: BardLevel16(
                    general_feat=general_feats.WarCaster(
                        character_level=16,
                        ability=Ability.CHARISMA,
                    ),
                ),
                17: BardLevel17(
                    spell=Spells.PrismaticWall,
                ),
                19: BardLevel19(
                    epic_boon=epic_boon.DummyEpicBoon(),
                    spell=Spells.Befuddlement,
                ),
                18: BardLevel18(
                    spell=Spells.TruePolymorph,
                ),
                20: BardLevel20(
                    spell=Spells.Foresight,
                ),
            },
            subclass_features_by_level={
                3: BardLoreLevel3(
                    skill_proficiency_1=Skill.STEALTH,
                    skill_proficiency_2=Skill.SLEIGHT_OF_HAND,
                    skill_proficiency_3=Skill.ACROBATICS,
                ),
                6: BardLoreLevel6(
                    spell_1=Spells.Fireball,
                    spell_2=Spells.Counterspell,
                ),
                14: BardLoreLevel14(),
            },
        ),
        replace_spells={},
    )


class Y2024BardLoreOdalysVerseholtCharacterBuilder(character_builder.CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Odalys Verseholt",
            starter_class_builder=get_starter_class_builder(),
            species_builder=gnome.ForestGnomeSpeciesBuilder(
                spell_casting_ability=Ability.CHARISMA
            ),
        )
