from building.character_builder import CharacterBuilder
from content import backgrounds
from content.classes import class_builder
from content.classes.barbarian.barbarian import (
    BarbarianLevel1,
    BarbarianLevel2,
    BarbarianLevel3,
)
from content.classes.barbarian.subclasses.barbarian_path_of_the_berserker import (
    BarbarianBerserkerCustomStarterClassArgs,
    BarbarianBerserkerLevel3,
)
from content.classes.class_builder import StarterClassBuilder
from content.feats import origin_feats
from content.items import armor, gear, weapons
from content.species import human
from engine.character.ability_scores import PointBuyAbilityScores
from engine.items.item_improvements import Reskin
from rules.abilities import Ability, Skill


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
        origin_feat=origin_feats.SavageAttacker(),
        armor=[
            # No armor: Unarmored Defense. A Shield still adds its 2.
            armor.ShieldArmor(armor_improvements=[Reskin("Kitchen Tray")]),
        ],
        weapons=[
            weapons.Battleaxe(weapon_improvements=[Reskin("Wood Axe")]),
        ],
        items=[
            (gear.SidePack(), 1),  # the army rucksack he left home with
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
        # Things grabbed from home on Christmas Eve, not bought: they
        # don't come out of the starting gold.
        self.add_adventuring_gear(
            "Grabbed from home",
            items=[
                (gear.Rope(), 1),  # the tow rope from the kick-sled in the barn
                (gear.Chain(), 1),  # the car's snow chains
                (gear.Net(), 1),  # the fishing net from the boathouse
            ],
        )
