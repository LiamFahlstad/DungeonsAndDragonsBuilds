"""
Linnea: template player character for the one-shot "A Christmas Guest"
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
gives her 12 item slots (3 + Strength modifier + 8); 8 are used: the
sweater (1), the knife (1), the darts (1), the marbles (1), the caltrops
(1), two flasks of Alchemist's Fire (1 each) and the tools (1).
"""

from building.character_builder import CharacterBuilder
from content.classes import class_builder
from content.classes.class_builder import StarterClassBuilder
from content.classes.rogue.rogue import RogueLevel1, RogueLevel2, RogueLevel3
from content.classes.rogue.subclasses.rogue_thief import (
    RogueThiefCustomStarterClassArgs,
    RogueThiefLevel3,
)
from content import backgrounds
from content.feats import origin_feats
from content.items import armor, gear, weapons
from content.species import human
from rules.abilities import Ability, Skill
from engine.character.ability_scores import StandardArrayAbilityScores
from engine.items.item_improvements import Reskin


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
        abilities=StandardArrayAbilityScores(
            strength=12,
            dexterity=15,
            constitution=13,
            intelligence=14,
            wisdom=10,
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
            armor.LeatherArmor(
                armor_improvements=[
                    Reskin(
                        "Lucky Christmas Sweater",
                        "A thick, itchy, hand-knitted Christmas sweater with a "
                        "reindeer on it. Counts as Leather Armor.",
                    )
                ]
            ),
        ],
        weapons=[
            weapons.Dagger(
                weapon_improvements=[
                    Reskin(
                        "Gingerbread Knife",
                        "The sharp little knife for cutting gingerbread dough. "
                        "Counts as a Dagger.",
                    )
                ]
            ),
            weapons.Dart(
                weapon_improvements=[
                    Reskin(
                        "Game Room Darts",
                        "A fistful of darts from the dartboard in the game room. "
                        "Counts as Darts.",
                    )
                ]
            ),
        ],
        items=[
            # A bag of marbles to spill on the floor (Fast Hands: Bonus Action).
            (gear.BallBearings(), 1),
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
                    weapon_mastery_1=weapons.Dagger(),
                    weapon_mastery_2=weapons.Dart(),
                ),
                2: RogueLevel2(),
                3: RogueLevel3(),
            },
            subclass_features_by_level={
                3: RogueThiefLevel3(),
            },
        ),
    )


class Y2024RogueThiefLinneaCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Linnea",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.ATHLETICS,
                origin_feat=origin_feats.Lucky(),
            ),
        )
