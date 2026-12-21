"""
Saga: template player character for the one-shot "A Christmas Guest"
(campaigns/a_christmas_guest). Level 3 Winter Walker Ranger.

Concept: the aunt who would rather be out in the forest hunting than
inside with the family. At every Christmas she is the one standing alone.

Role: the archer and tracker. Expertise in Survival to follow the wet
footprints through the storm, Frigid Explorer to shrug off the cold, and
Hunter's Mark with Hunter's Rime for steady damage and temporary hit
points. Faerie Fire (Magic Initiate) outlines Krampus in the dark, and Fog
Cloud fills a room with snow.

Items: her theme is the hunter's kit: a Hunting Trap to set on Krampus's
path, a Spyglass, a Climber's Kit for the icy roof and a second bundle of
arrows. Her Backpack (+8 slots) gives her 12 item slots (3 + Strength
modifier + 8); 11 are used: the jacket (1), the Heavy longbow (2), two
bundles of arrows (1 each), the trap (3), the spyglass (1) and the
climber's kit (2).
"""

from building.character_builder import CharacterBuilder
from content.classes import class_builder
from content.classes.class_builder import StarterClassBuilder
from content.classes.ranger.ranger import RangerLevel1, RangerLevel2, RangerLevel3
from content.classes.ranger.subclasses.ranger_winter_walker import (
    RangerWinterWalkerCustomStarterClassArgs,
    RangerWinterWalkerLevel3,
)
from content import backgrounds
from content.feats import origin_feats
from content.feats import fighting_styles
from content.items import armor, gear, weapons
from content.species import human
from content.spells import spell_classes as Spells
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
            (gear.Arrows(), 2),  # two bundles of 20 arrows
            (gear.Backpack(), 1),  # her worn hunting backpack
            (gear.HuntingTrap(), 1),  # the old fox trap from the barn wall
            (gear.Spyglass(), 1),  # her hunting binoculars
            (gear.ClimbersKit(), 1),  # for the icy roof in the storm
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
