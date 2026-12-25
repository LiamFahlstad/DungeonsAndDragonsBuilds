"""
PC 4: template player character for the one-shot "A Christmas Guest"
(campaigns/a_christmas_guest). Level 3 Hunter Ranger, the simplest Ranger
for a new player: Colossus Slayer adds 1d8 damage once a turn to a
creature that is already hurt, and Hunter's Lore tells her Krampus's
immunities, resistances and vulnerabilities while he has her Hunter's Mark.

Concept: the aunt who would rather be out in the forest hunting than
inside with the family. At every Christmas she is the one standing alone.

Role: the archer and tracker. Expertise in Survival to follow the wet
footprints through the storm, and Hunter's Mark with Colossus Slayer for
steady damage. Fog Cloud covers the family's escape through the storm,
Goodberry feeds and heals the family, and Speak with Animals (Magic
Initiate) lets her ask the barn animals what they saw (they say animals
talk on Christmas Eve).
Her spells are simple: no summons, no reactions.

Items: her theme is the hunter's kit: a Spyglass, a Climber's Kit for the
icy roof and a second bundle of arrows. Her Side Pack (+4 slots) gives her
8 item slots (3 + Strength modifier + 4); all 8 are used: the sweater (1),
the Heavy longbow (2), the fireplace poker (1), the two bundles of arrows
(1), the spyglass (1) and the climber's kit (2). Gear: the best each under 100 GP.
The Longbow (1d8, 150 feet) and Studded Leather (AC 15; Scale Mail would
be AC 16, but with Disadvantage on Stealth for the scout).
"""

from building.character_builder import CharacterBuilder
from content import backgrounds
from content.classes import class_builder
from content.classes.class_builder import StarterClassBuilder
from content.classes.ranger.ranger import RangerLevel1, RangerLevel2, RangerLevel3
from content.classes.ranger.subclasses.ranger_hunter import (
    ColossusSlayerChoice,
    RangerHunterCustomStarterClassArgs,
    RangerHunterLevel3,
)
from content.feats import fighting_styles, origin_feats
from content.items import armor, gear, weapons
from content.species import human
from content.spells import spell_classes as Spells
from engine.character.ability_scores import PointBuyAbilityScores
from engine.items.item_improvements import Reskin
from rules.abilities import Ability, Skill


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=RangerHunterCustomStarterClassArgs(
            skills=[
                Skill.SURVIVAL,
                Skill.NATURE,
                Skill.PERCEPTION,
            ],
        ),
        base_class_level=3,
        abilities=PointBuyAbilityScores(
            strength=12,
            dexterity=14,
            constitution=14,
            intelligence=8,
            wisdom=15,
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
            cantrip_1=Spells.Message,
            cantrip_2=Spells.Guidance,
            spell=Spells.SpeakWithAnimals,
            spell_casting_ability=Ability.WISDOM,
        ),
        armor=[
            armor.StuddedLeatherArmor(
                armor_improvements=[Reskin("Ugly Christmas Sweater")]
            ),
        ],
        weapons=[
            weapons.Longbow(weapon_improvements=[Reskin("Hunting Bow")]),
            weapons.Shortsword(weapon_improvements=[Reskin("Fireplace Poker")]),
        ],
        items=[
            (gear.SidePack(), 1),  # her worn hunting backpack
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
                    spell=Spells.Goodberry,
                ),
                3: RangerLevel3(
                    spell=Spells.FogCloud,
                ),
            },
            subclass_features_by_level={
                # Krampus is the one big target (his two crows die fast): Colossus
                # Slayer, not Horde Breaker.
                3: RangerHunterLevel3(hunters_prey=ColossusSlayerChoice()),
            },
        ),
    )


class Y2024RangerHunterPC4CharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="PC 4",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.STEALTH,
                origin_feat=origin_feats.Lucky(),
            ),
        )
        # Things grabbed from home on Christmas Eve, not bought: they
        # don't come out of the starting gold.
        self.add_adventuring_gear(
            "Grabbed from home",
            items=[
                (gear.Arrows(), 2),  # two bundles of 20 arrows
                (gear.Spyglass(), 1),  # her hunting binoculars
                (gear.ClimbersKit(), 1),  # for the icy roof in the storm
            ],
        )
