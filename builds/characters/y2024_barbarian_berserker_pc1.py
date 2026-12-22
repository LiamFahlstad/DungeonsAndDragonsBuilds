"""
PC 1: template player character for the one-shot "A Christmas Guest"
(campaigns/a_christmas_guest). Level 3 Path of the Berserker Barbarian, a
simple class for a new player: Rage (a Bonus Action: extra damage, and
Resistance to Bludgeoning, Piercing and Slashing damage), Reckless Attack
(Advantage on his attacks, and on attacks against him), and Frenzy (while
raging and attacking recklessly, his first hit each turn deals extra
damage). No spells, nothing to choose in a fight but when to rage.

Concept: the older brother, home for Christmas for the first time in years.
He wants to apologize for leaving but doesn't dare to.

Role: the front line. Shoves, trips and grapples, so he is the one who
pushes Krampus down the stairs or into the fire (the Battleaxe's Topple
mastery, Tavern Brawler's push, Athletics with Advantage while raging).
Gear: no armor, since Unarmored Defense gives AC 10 + Dexterity +
Constitution, and the Shield adds 2 (AC 17); a one-handed Battleaxe (1d8)
leaves the Shield hand.

Items: the Christmas magic turned his everyday things into gear. His theme
is holding Krampus down: throw the Net (Restrained), or grapple him and bind
him with the Rope or the Chain. His Backpack (+8 slots) gives him 14 item
slots (3 + Strength modifier + 8); 6 are used: the tray (1), the two
axes (1 each), the rope (1), the chain (1) and the net (1).
"""

from building.character_builder import CharacterBuilder
from content.classes import class_builder
from content.classes.class_builder import StarterClassBuilder
from content.classes.barbarian.barbarian import (
    BarbarianLevel1,
    BarbarianLevel2,
    BarbarianLevel3,
)
from content.classes.barbarian.subclasses.barbarian_path_of_the_berserker import (
    BarbarianBerserkerCustomStarterClassArgs,
    BarbarianBerserkerLevel3,
)
from content import backgrounds
from content.feats import origin_feats
from content.items import armor, gear, weapons
from content.species import human
from rules.abilities import Ability, Skill
from engine.character.ability_scores import PointBuyAbilityScores
from engine.items.item_improvements import Reskin


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=BarbarianBerserkerCustomStarterClassArgs(
            skills=[
                Skill.ATHLETICS,
                Skill.PERCEPTION,
            ],
        ),
        base_class_level=3,
        abilities=PointBuyAbilityScores(
            strength=14,
            dexterity=14,
            constitution=15,
            intelligence=8,
            wisdom=12,
            charisma=8,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.STRENGTH, 2),
                (Ability.CONSTITUTION, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.INTIMIDATION,
                Skill.INSIGHT,
            ]
        ),
        add_default_equipment=False,
        # Unarmed hits push 5 feet, and furniture, pans and fire pokers are
        # proficient improvised weapons: made for fighting in the house.
        origin_feat=origin_feats.TavernBrawler(),
        armor=[
            # No armor: Unarmored Defense. A Shield still adds its 2.
            armor.ShieldArmor(
                armor_improvements=[
                    Reskin(
                        "Kitchen Tray",
                        "The big tray the Christmas ham was carried in on, dented "
                        "but now as hard as steel. Counts as a Shield.",
                    )
                ]
            ),
        ],
        weapons=[
            weapons.Battleaxe(
                weapon_improvements=[
                    Reskin(
                        "Wood Axe",
                        "The axe from the woodshed, humming with Christmas magic. "
                        "Counts as a Battleaxe.",
                    )
                ]
            ),
            weapons.Handaxe(
                weapon_improvements=[
                    Reskin(
                        "Hatchet",
                        "The small hatchet for splitting kindling by the fireplace, "
                        "balanced for throwing. Counts as a Handaxe.",
                    )
                ]
            ),
        ],
        items=[
            (gear.Backpack(), 1),  # the army rucksack he left home with
            (gear.Rope(), 1),  # the tow rope from the kick-sled in the barn
            (gear.Chain(), 1),  # the car's snow chains
            (gear.Net(), 1),  # the fishing net from the boathouse
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: BarbarianLevel1(
                    weapon_mastery_1=weapons.Battleaxe(),
                    weapon_mastery_2=weapons.Handaxe(),
                ),
                2: BarbarianLevel2(),
                # He grew up with the farm's horses.
                3: BarbarianLevel3(skill_proficiency=Skill.ANIMAL_HANDLING),
            },
            subclass_features_by_level={
                3: BarbarianBerserkerLevel3(),
            },
        ),
    )


class Y2024BarbarianBerserkerPC1CharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="PC 1",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.SURVIVAL,
                origin_feat=origin_feats.Tough(),
            ),
        )
