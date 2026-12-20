"""Example build: Rogue Assassin. Adapted from an optimized reference build to demonstrate this subclass."""

import core.definitions as Definitions
from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.rogue_base import (
    RogueLevel1,
    RogueLevel2,
    RogueLevel3,
    RogueLevel4,
    RogueLevel5,
    RogueLevel6,
)
from character_content.classes.subclasses_2024.rogue_assassin import (
    RogueAssassinCustomStarterClassArgs,
    RogueAssassinLevel3,
)
from core.definitions import Ability, Skill
from character_content.features.character_feats import (
    backgrounds,
    general_feats,
    origin_feats,
)
from character_content.items import armor, weapons
from character_content.items import items
from character_content.tool_proficiencies.proficiencies import (
    ThievesTools as ThievesToolsProficiency,
    DisguiseKit as DisguiseKitProficiency,
    PoisonersKit as PoisonersKitProficiency,
)
from character_content.species import elf
from model.ability_scores import StandardArrayAbilityScores


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=RogueAssassinCustomStarterClassArgs(
            skills=[
                Skill.ACROBATICS,
                Skill.INVESTIGATION,
                Skill.SLEIGHT_OF_HAND,
                Skill.STEALTH,
            ],
        ),
        base_class_level=4,
        # Distribute 15, 14, 13, 12, 10, 8 among your abilities.
        abilities=StandardArrayAbilityScores(
            strength=8,
            dexterity=15,
            constitution=14,
            intelligence=13,
            wisdom=12,
            charisma=10,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.INTELLIGENCE, 1),
                (Ability.DEXTERITY, 2),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.ARCANA,
                Skill.DECEPTION,
            ]
        ),
        add_default_equipment=False,
        origin_feat=origin_feats.Alert(),
        armor=[
            armor.LeatherArmor(),
        ],
        weapons=[
            weapons.Shortsword(),
            weapons.Scimitar(),
        ],
        items=[
            (items.Makarov(), 1),
            (items.NightVisionGoggles(), 2),
            (items.ButterflyKnife(), 2),
            (items.Arrows(), 1),  # one bundle of 20 arrows
            (items.Quiver(), 1),
            (items.ThievesTools(), 1),
            (items.DisguiseKit(), 1),
            (items.PoisonersKit(), 1),
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: RogueLevel1(
                    skill_expertise_1=Definitions.Skill.STEALTH,
                    skill_expertise_2=Definitions.Skill.SLEIGHT_OF_HAND,
                    weapon_mastery_1=weapons.Shortsword(),
                    weapon_mastery_2=weapons.Scimitar(),
                ),
                2: RogueLevel2(),
                3: RogueLevel3(),
                4: RogueLevel4(
                    general_feat=general_feats.DualWielder(
                        character_level=4, ability=Ability.DEXTERITY
                    ),
                ),
                5: RogueLevel5(),
                6: RogueLevel6(
                    skill_expertise_1=Definitions.Skill.ACROBATICS,
                    skill_expertise_2=Definitions.Skill.INVESTIGATION,
                ),
            },
            subclass_features_by_level={
                3: RogueAssassinLevel3(),
            },
        ),
        tool_proficiencies=[
            ThievesToolsProficiency(),
            DisguiseKitProficiency(),
            PoisonersKitProficiency(),
        ],
    )


class Y2024RogueAssassinVexShadowmarkCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Vex Shadowmark",
            starter_class_builder=get_starter_class_builder(),
            species_builder=elf.ElfSpeciesBuilder(
                elven_lineage=elf.ElvenLineage.WOOD_ELF,
                skill_proficiency=Definitions.Skill.PERCEPTION,
            ),
        )
