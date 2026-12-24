"""
PC 3: template player character for the one-shot "A Christmas Guest"
(campaigns/a_christmas_guest). Level 3 Assassin Rogue.

Concept: the youngest, who peeks at the presents and notices everything,
but is always interrupted when she tries to say it.

Role: the scout and ambusher, burst damage and then away. Expertise in
Investigation and Stealth for the wet footprints, the missing forks and
the sigil around the house. She is the family's only high Intelligence,
so she also knows Arcana (the sigil), History (the heirlooms) and
Religion (the Krampus legends), and with Dexterity Acrobatics and Sleight
of Hand. Assassinate gives her Advantage on Initiative,
and in the first round Advantage on attacks against anyone who hasn't
taken a turn yet, with her Sneak Attack dealing 3 extra damage. Assassin's
Tools gives her a Disguise Kit and a Poisoner's Kit, and proficiency with
both.

Origin feat: Portal Jumper. She spends 15 feet of movement to teleport 15
feet to a space she can see, once per turn and twice per Long Rest
(Proficiency Bonus): strike, then blink away without provoking an
Opportunity Attack and without spending her Bonus Action. She also has
Resistance to Necrotic damage.

Items: her theme is toy-box tricks, things to spill, throw and open: the
marbles (Ball Bearings), Alchemist's Fire and Thieves' Tools for the
locked present cupboard, plus the dressing-up box (Disguise Kit) and the
cellar's rat poison (Poisoner's Kit). Her Side Pack (+4 slots) gives her 6
item slots (3 + Strength modifier + 4) for 8 slots of things: the sweater
(1), the poker (1), the kitchen knife (1), the marbles (1), the two flasks
of Alchemist's Fire (1), the tools (1) and the two kits (1 each), so she
leaves two behind. Gear: the best each under 100 GP. Studded Leather (AC 15) and two
Light weapons to fight with both: a Shortsword (1d6) with Vex, whose hit
gives her Advantage on her next attack (which turns on Sneak Attack), and
a Dagger (1d4, thrown 20/60 feet) with Nick, which makes the second
weapon's extra attack part of her Attack action, leaving her Bonus Action
free for Cunning Action.
"""

from building.character_builder import CharacterBuilder
from content import backgrounds
from content.classes import class_builder
from content.classes.class_builder import StarterClassBuilder
from content.classes.rogue.rogue import RogueLevel1, RogueLevel2, RogueLevel3
from content.classes.rogue.subclasses.rogue_assassin import (
    RogueAssassinCustomStarterClassArgs,
    RogueAssassinLevel3,
)
from content.feats import origin_feats
from content.items import armor, gear, weapons
from content.species import human
from content.tool_proficiencies import (
    DisguiseKit as DisguiseKitProficiency,
    PoisonersKit as PoisonersKitProficiency,
    ThievesTools as ThievesToolsProficiency,
)
from engine.character.ability_scores import PointBuyAbilityScores
from engine.items.item_improvements import Reskin
from rules.abilities import Ability, Skill
from rules.damage import DamageType


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=RogueAssassinCustomStarterClassArgs(
            skills=[
                Skill.STEALTH,
                Skill.SLEIGHT_OF_HAND,
                Skill.INVESTIGATION,
                Skill.ACROBATICS,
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
        # The Intelligence skills off the Rogue list: she is the only one in
        # the family with a high Intelligence.
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.ARCANA,
                Skill.HISTORY,
            ]
        ),
        add_default_equipment=False,
        # Strike, then teleport out of reach without an Opportunity Attack.
        origin_feat=origin_feats.PortalJumper(DamageType.NECROTIC),
        armor=[
            armor.StuddedLeatherArmor(
                armor_improvements=[Reskin("Ugly Christmas Sweater")]
            ),
        ],
        weapons=[
            weapons.Shortsword(weapon_improvements=[Reskin("Fireplace Poker")]),
            weapons.Dagger(weapon_improvements=[Reskin("Kitchen Knife")]),
        ],
        items=[
            (gear.SidePack(), 1),  # her Christmas stocking
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: RogueLevel1(
                    skill_expertise_1=Skill.INVESTIGATION,
                    skill_expertise_2=Skill.STEALTH,
                    weapon_mastery_1=weapons.Shortsword(),
                    weapon_mastery_2=weapons.Dagger(),
                ),
                2: RogueLevel2(),
                3: RogueLevel3(),
            },
            subclass_features_by_level={
                3: RogueAssassinLevel3(),
            },
        ),
        # The Rogue's Thieves' Tools, and Assassin's Tools' two kits.
        tool_proficiencies=[
            ThievesToolsProficiency(),
            DisguiseKitProficiency(),
            PoisonersKitProficiency(),
        ],
    )


class Y2024RogueAssassinPC3CharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="PC 3",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.RELIGION,
                origin_feat=origin_feats.Alert(),
            ),
        )
        # Things grabbed from home on Christmas Eve, not bought: they
        # don't come out of the starting gold.
        self.add_adventuring_gear(
            "Grabbed from home",
            items=[
                (gear.BallBearings(), 1),  # a bag of marbles to spill on the floor
                (gear.AlchemistsFire(), 2),  # lit Christmas sparklers
                (gear.ThievesTools(), 1),  # for the locked present cupboard
            ],
        )
        # Assassin's Tools gives her these two kits.
        self.add_adventuring_gear(
            "Assassin's Tools",
            items=[
                (
                    gear.DisguiseKit(),
                    1,
                ),  # the dressing-up box: beards, wigs, face paint
                (gear.PoisonersKit(), 1),  # the cellar's rat poison
            ],
        )
