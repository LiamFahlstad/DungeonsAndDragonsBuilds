"""
Saga: template player character for the one-shot "A Christmas Guest"
(combat/campaigns/a_christmas_guest). Level 3 Winter Walker Ranger.

Concept: the aunt who would rather be out in the forest hunting than
inside with the family. At every Christmas she is the one standing alone.

Role: the archer and tracker. Expertise in Survival to follow the wet
footprints through the storm, Frigid Explorer to shrug off the cold, and
Hunter's Mark with Hunter's Rime for steady damage and temporary hit
points. Faerie Fire (Magic Initiate) outlines Krampus in the dark, and Fog
Cloud fills a room with snow.

Items: her item slots are full: 4 of 4 (3 + Strength modifier, no bag)
with the jacket (1), the Heavy longbow (2) and the arrows (1).
"""

from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.ranger_base import (
    RangerLevel1,
    RangerLevel2,
    RangerLevel3,
)
from character_content.classes.subclasses_2024.ranger_winter_walker import (
    RangerWinterWalkerCustomStarterClassArgs,
    RangerWinterWalkerLevel3,
)
from character_content.features.character_feats import backgrounds, origin_feats
from character_content.features.combat_features import fighting_styles
from character_content.items import armor, items, weapons
from character_content.species import human
from character_content.spells import spell_classes as Spells
from rules.abilities import Ability, Skill
from engine.character.ability_scores import StandardArrayAbilityScores
from engine.items.item_improvements import Reskin


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=RangerWinterWalkerCustomStarterClassArgs(
            skills=[
                Skill.SURVIVAL,
                Skill.NATURE,
                Skill.PERCEPTION,
            ],
        ),
        base_class_level=3,
        abilities=StandardArrayAbilityScores(
            strength=12,
            dexterity=15,
            constitution=13,
            intelligence=10,
            wisdom=14,
            charisma=8,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.DEXTERITY, 2),
                (Ability.WISDOM, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.ANIMAL_HANDLING,
                Skill.ATHLETICS,
            ]
        ),
        add_default_equipment=False,
        origin_feat=origin_feats.MagicInitiateDruid(
            cantrip_1=Spells.Druidcraft,
            cantrip_2=Spells.Guidance,
            spell=Spells.FaerieFire,
            spell_casting_ability=Ability.WISDOM,
        ),
        armor=[
            armor.StuddedLeatherArmor(
                armor_improvements=[
                    Reskin(
                        "Fur-Lined Hunting Jacket",
                        "Saga's worn hunting jacket, now stiff with frost-hard "
                        "studs. Counts as Studded Leather Armor.",
                    )
                ]
            ),
        ],
        weapons=[
            weapons.Longbow(
                weapon_improvements=[
                    Reskin(
                        "Elk Hunter's Bow",
                        "Her hunting rifle from the gun cabinet, turned by the "
                        "Christmas magic into a tall bow of birch. Counts as a Longbow.",
                    )
                ]
            ),
        ],
        items=[
            (items.Arrows(), 1),  # one bundle of 20 arrows
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: RangerLevel1(
                    weapon_mastery_1=weapons.Longbow(),
                    weapon_mastery_2=weapons.Shortsword(),
                    spell_1=Spells.EnsnaringStrike,
                    spell_2=Spells.CureWounds,
                ),
                2: RangerLevel2(
                    skill_expertise=Skill.SURVIVAL,
                    fighting_style=fighting_styles.Archery(),
                    spell=Spells.FogCloud,
                ),
                3: RangerLevel3(
                    spell=Spells.AbsorbElements,
                ),
            },
            subclass_features_by_level={
                3: RangerWinterWalkerLevel3(),
            },
        ),
    )


class Y2024RangerWinterWalkerSagaCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Saga",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.STEALTH,
                origin_feat=origin_feats.Alert(),
            ),
        )
