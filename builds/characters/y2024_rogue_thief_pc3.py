"""
PC 3: template player character for the one-shot "A Christmas Guest"
(campaigns/a_christmas_guest). Level 3 Thief Rogue.

Concept: the youngest, who peeks at the presents and notices everything,
but is always interrupted when she tries to say it.

Role: the scout and investigator. Expertise in Investigation and Stealth
for the wet footprints, the missing forks and the sigil around the house
(she also knows Arcana). Fast Hands lets her use an object as a Bonus
Action (spill the marbles, throw flour, splash hot water), and Second-Story
Work lets her climb up the chimney.

Items: her theme is toy-box tricks, things to spill, throw and open with
Fast Hands: the marbles (Ball Bearings), Caltrops, Alchemist's Fire and
Thieves' Tools for the locked present cupboard. Her Backpack (+8 slots)
gives her 10 item slots (3 + Strength modifier + 8); 9 are used: the
sweater (1), the poker (1), the bow (1), the arrows (1), the marbles (1),
the caltrops (1), two flasks of Alchemist's Fire (1 each) and the tools
(1). Gear: the best each under 100 GP. Studded Leather (AC 15), a Rapier
(1d8) and a Shortbow (1d6, 80 feet), both with Vex: a hit gives her
Advantage on her next attack, which turns on Sneak Attack.
"""

from building.character_builder import CharacterBuilder
from content import backgrounds
from content.classes import class_builder
from content.classes.class_builder import StarterClassBuilder
from content.classes.rogue.rogue import RogueLevel1, RogueLevel2, RogueLevel3
from content.classes.rogue.subclasses.rogue_thief import (
    RogueThiefCustomStarterClassArgs,
    RogueThiefLevel3,
)
from content.feats import origin_feats
from content.items import armor, gear, weapons
from content.species import human
from engine.character.ability_scores import PointBuyAbilityScores
from engine.items.item_improvements import Reskin
from rules.abilities import Ability, Skill


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=RogueThiefCustomStarterClassArgs(
            skills=[
                Skill.STEALTH,
                Skill.SLEIGHT_OF_HAND,
                Skill.INVESTIGATION,
                Skill.PERCEPTION,
            ],
        ),
        base_class_level=3,
        abilities=PointBuyAbilityScores(
            strength=8,
            dexterity=14,
            constitution=14,
            intelligence=15,
            wisdom=12,
            charisma=8,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.DEXTERITY, 2),
                (Ability.INTELLIGENCE, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.ACROBATICS,
                Skill.DECEPTION,
            ]
        ),
        add_default_equipment=False,
        origin_feat=origin_feats.Skilled(
            skills=[
                Skill.INSIGHT,
                Skill.ARCANA,
                Skill.HISTORY,
            ]
        ),
        armor=[
            armor.StuddedLeatherArmor(
                armor_improvements=[
                    Reskin(
                        "Ugly Christmas Sweater",
                        "A thick, itchy, hand-knitted Christmas sweater with a "
                        "reindeer on it. Said to be lucky. Counts as Studded "
                        "Leather Armor.",
                    )
                ]
            ),
        ],
        weapons=[
            weapons.Rapier(
                weapon_improvements=[
                    Reskin(
                        "Fireplace Poker",
                        "The long, thin iron poker from the fireplace, its tip as "
                        "sharp as a needle since the Christmas magic came. Counts "
                        "as a Rapier.",
                    )
                ]
            ),
            weapons.Shortbow(
                weapon_improvements=[
                    Reskin(
                        "Toy Bow",
                        "The toy bow from last year's Christmas presents, now a real one. "
                        "Counts as a Shortbow.",
                    )
                ]
            ),
        ],
        items=[
            # A bag of marbles to spill on the floor (Fast Hands: Bonus Action).
            (gear.BallBearings(), 1),
            (gear.Arrows(), 1),  # one bundle of 20 arrows for the toy bow
            (gear.Backpack(), 1),  # her Christmas stocking
            (gear.Caltrops(), 1),  # sharp tin gingerbread cookie cutters
            (gear.AlchemistsFire(), 2),  # lit Christmas sparklers
            (gear.ThievesTools(), 1),  # for the locked present cupboard
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: RogueLevel1(
                    skill_expertise_1=Skill.INVESTIGATION,
                    skill_expertise_2=Skill.STEALTH,
                    weapon_mastery_1=weapons.Rapier(),
                    weapon_mastery_2=weapons.Shortbow(),
                ),
                2: RogueLevel2(),
                3: RogueLevel3(),
            },
            subclass_features_by_level={
                3: RogueThiefLevel3(),
            },
        ),
    )


class Y2024RogueThiefPC3CharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="PC 3",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.ATHLETICS,
                origin_feat=origin_feats.Lucky(),
            ),
        )
