"""
Erik: template player character for the one-shot "A Christmas Guest"
(campaigns/a_christmas_guest). Level 3 Battle Master Fighter.

Concept: the older brother, home for Christmas for the first time in years.
He wants to apologize for leaving but doesn't dare to.

Role: the front line. Shoves, trips and grapples, so he is the one who
pushes Krampus down the stairs or into the fire (Pushing Attack, Trip
Attack, the Battleaxe's Topple mastery and Tavern Brawler's push). Rally
keeps the family on their feet.

Items: the Christmas magic turned his everyday things into gear. His theme
is holding Krampus down: throw the Net (Restrained), or grapple him and bind
him with the Rope or the Chain. His Backpack (+8 slots) gives him 14 item
slots (3 + Strength modifier + 8); 9 are used: the mail (3), the platter
(1), the two axes (1 each), the rope (1), the chain (1) and the net (1).
"""

from building.character_builder import CharacterBuilder
from content.classes import class_builder
from content.classes.class_builder import StarterClassBuilder
from content.classes.fighter.fighter import FighterLevel1, FighterLevel2, FighterLevel3
from content.classes.fighter.subclasses.fighter_battle_master import (
    FighterBattleMasterCustomStarterClassArgs,
    FighterBattleMasterLevel3,
)
from content import backgrounds
from content.feats import origin_feats
from content.feats import fighting_styles
from content.classes.fighter import maneuvers
from content.items import armor, gear, weapons
from content.species import human
from rules.abilities import Ability, Skill
from engine.character.ability_scores import StandardArrayAbilityScores
from engine.items.item_improvements import Reskin


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=FighterBattleMasterCustomStarterClassArgs(
            skills=[
                Skill.ATHLETICS,
                Skill.PERCEPTION,
            ],
        ),
        base_class_level=3,
        abilities=StandardArrayAbilityScores(
            strength=15,
            dexterity=13,
            constitution=14,
            intelligence=8,
            wisdom=12,
            charisma=10,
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
            armor.ChainMailArmor(
                armor_improvements=[
                    Reskin(
                        "Winter Coat of Mail",
                        "Erik's old winter coat, turned by the Christmas magic into "
                        "a coat of interlocking iron rings. Counts as Chain Mail.",
                    )
                ]
            ),
            armor.ShieldArmor(
                armor_improvements=[
                    Reskin(
                        "Christmas Ham Platter",
                        "The heavy silver platter the Christmas ham was served on, "
                        "now as hard as steel. Counts as a Shield.",
                    )
                ]
            ),
        ],
        weapons=[
            weapons.Battleaxe(
                weapon_improvements=[
                    Reskin(
                        "Woodshed Axe",
                        "The axe from the woodshed, humming with Christmas magic. "
                        "Counts as a Battleaxe.",
                    )
                ]
            ),
            weapons.Handaxe(
                weapon_improvements=[
                    Reskin(
                        "Kindling Hatchet",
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
                1: FighterLevel1(
                    weapon_mastery_1=weapons.Battleaxe(),
                    weapon_mastery_2=weapons.Handaxe(),
                    weapon_mastery_3=weapons.Longsword(),
                    fighting_style=fighting_styles.Protection(),
                ),
                2: FighterLevel2(),
                3: FighterLevel3(),
            },
            subclass_features_by_level={
                3: FighterBattleMasterLevel3(
                    maneuver_1=maneuvers.PushingAttack(),
                    maneuver_2=maneuvers.TripAttack(),
                    maneuver_3=maneuvers.Rally(),
                ),
            },
        ),
    )


class Y2024FighterBattleMasterErikCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Erik",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.SURVIVAL,
                origin_feat=origin_feats.Tough(),
            ),
        )
