"""Example build: Cleric Shadow Domain. Built to Cleric 20 to show every feature of this subclass."""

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
    DivineOrderThaumaturgeChoice,
    PotentSpellcastingChoice,
)
from character_content.classes.subclasses_2024.cleric_shadow import (
    ClericShadowCustomStarterClassArgs,
    ClericShadowLevel3,
    ClericShadowLevel5,
    ClericShadowLevel6,
    ClericShadowLevel7,
    ClericShadowLevel9,
    ClericShadowLevel17,
)
from rules.abilities import Ability, Skill
from character_content.features.character_feats import (
    backgrounds,
    epic_boon,
    general_feats,
    origin_feats,
)
from character_content.species import elf
from engine.character.ability_scores import StandardArrayAbilityScores
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=ClericShadowCustomStarterClassArgs(
            skills=[
                Skill.INSIGHT,
                Skill.RELIGION,
            ],
        ),
        base_class_level=20,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=8,
            dexterity=13,
            constitution=14,
            intelligence=10,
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
                Skill.STEALTH,
                Skill.DECEPTION,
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
                    cantrip_2=Spells.TollTheDead,
                    cantrip_3=Spells.SacredFlame,
                    spell_1=Spells.HealingWord,
                    spell_2=Spells.Bane,
                    spell_3=Spells.CreateOrDestroyWater,
                    spell_4=Spells.InflictWounds,
                    divine_order=DivineOrderThaumaturgeChoice(
                        extra_cantrip=Spells.Thaumaturgy,
                    ),
                ),
                2: ClericLevel2(
                    spell=Spells.Bless,
                ),
                3: ClericLevel3(
                    spell=Spells.EnhanceAbility,
                ),
                4: ClericLevel4(
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.WISDOM, 1),
                            (Ability.CONSTITUTION, 1),
                        ]
                    ),
                    cantrip=Spells.SpareTheDying,
                    spell=Spells.Aid,
                ),
                5: ClericLevel5(
                    spell_1=Spells.BestowCurse,
                    spell_2=Spells.AuraOfVitality,
                ),
                6: ClericLevel6(
                    spell=Spells.SpiritGuardians,
                ),
                7: ClericLevel7(
                    spell=Spells.LesserRestoration,
                    blessed_strikes=PotentSpellcastingChoice(),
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
                    spell_1=Spells.Contagion,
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
                    general_feat=general_feats.WarCaster(
                        character_level=16,
                        ability=Ability.WISDOM,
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
                3: ClericShadowLevel3(),
                5: ClericShadowLevel5(),
                6: ClericShadowLevel6(),
                7: ClericShadowLevel7(),
                9: ClericShadowLevel9(),
                17: ClericShadowLevel17(),
            },
        ),
        replace_spells={},
    )


class Y2024ClericShadowMorvaneDuskwhisperCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Morvane Duskwhisper",
            starter_class_builder=get_starter_class_builder(),
            species_builder=elf.ElfSpeciesBuilder(
                elven_lineage=elf.ElvenLineage.DROW,
                skill_proficiency=Skill.PERCEPTION,
            ),
        )
