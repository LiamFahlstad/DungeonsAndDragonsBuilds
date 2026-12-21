"""
Olle: template player character for the one-shot "A Christmas Guest"
(campaigns/a_christmas_guest). Level 3 Clockwork Sorcerer.

Concept: the grandfather, a retired watchmaker who has wound the family's
old clock every Christmas for fifty years. When it stopped, his magic woke.

Role: the blaster and the family's voice. Fire Bolt, Scorching Ray and
Magic Missile for damage, Web and Sleep for control, Shield when Krampus
gets close. Restore Balance cancels Advantage or Disadvantage on a roll:
the Naughty List's Advantage or the darkness's Disadvantage. Mending fixes
the Christmas tree's cord. Persuasion, Deception and Insight for talking.

Items: his theme is the watchmaker's eye for magic: a Magnifying Glass (his
loupe) and three Spell Scrolls (old Christmas cards whose greetings turned
into spells): Detect Magic to find the magic Krampus hides in innocent
things, Comprehend Languages to read the sigil around the house, and
Feather Fall. His Backpack (+8 slots) gives him 10 item slots (3 +
Strength modifier + 8); 6 are used: the cane (1), the pocket watch (1, his
arcane focus), the magnifying glass (1) and the three scrolls (1 each).
No armor.
"""

from building.character_builder import CharacterBuilder
from content.classes import class_builder
from content.classes.class_builder import StarterClassBuilder
from content.classes.sorcerer.sorcerer import (
    SorcererLevel1,
    SorcererLevel2,
    SorcererLevel3,
)
from content.classes.sorcerer.subclasses.sorcerer_clockwork import (
    SorcererClockworkCustomStarterClassArgs,
    SorcererClockworkLevel3,
)
from content import backgrounds
from content.feats import origin_feats
from content.items import gear, weapons
from content.species import human
from content.spells import spell_classes as Spells
from rules.abilities import Ability, Skill
from engine.character.ability_scores import StandardArrayAbilityScores
from engine.items.item_improvements import Reskin


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=SorcererClockworkCustomStarterClassArgs(
            skills=[
                Skill.ARCANA,
                Skill.PERSUASION,
            ],
        ),
        base_class_level=3,
        abilities=StandardArrayAbilityScores(
            strength=8,
            dexterity=13,
            constitution=14,
            intelligence=10,
            wisdom=12,
            charisma=15,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.CHARISMA, 2),
                (Ability.CONSTITUTION, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.INSIGHT,
                Skill.HISTORY,
            ]
        ),
        add_default_equipment=False,
        # The watchmaker's trade.
        origin_feat=origin_feats.Crafter(
            artisans_tools=["Tinker", "Woodcarver", "Smith"]
        ),
        armor=[],
        weapons=[
            weapons.Quarterstaff(
                weapon_improvements=[
                    Reskin(
                        "Walking Cane",
                        "Olle's sturdy oak walking cane with a brass knob. "
                        "Counts as a Quarterstaff.",
                    )
                ]
            ),
        ],
        items=[
            # His father's pocket watch, ticking again: his arcane focus.
            (gear.ArcaneFocus(), 1),
            (gear.Backpack(), 1),  # his old leather bag from the watch shop
            (gear.MagnifyingGlass(), 1),  # his watchmaker's loupe
            # Old Christmas cards whose greetings turned into spells. Krampus
            # hides his magic in innocent things; Detect Magic finds it.
            (gear.Scroll(Spells.DetectMagic), 1),
            # Reads the sigil drawn around the house.
            (gear.Scroll(Spells.ComprehendLanguages), 1),
            (gear.Scroll(Spells.FeatherFall), 1),
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: SorcererLevel1(
                    cantrip_1=Spells.FireBolt,
                    cantrip_2=Spells.ShockingGrasp,
                    cantrip_3=Spells.Mending,
                    cantrip_4=Spells.Prestidigitation,
                    spell_1=Spells.MagicMissile,
                    spell_2=Spells.Shield,
                ),
                2: SorcererLevel2(
                    spell_1=Spells.Sleep,
                    spell_2=Spells.Thunderwave,
                ),
                3: SorcererLevel3(
                    spell_1=Spells.ScorchingRay,
                    spell_2=Spells.Web,
                ),
            },
            subclass_features_by_level={
                3: SorcererClockworkLevel3(),
            },
        ),
    )


class Y2024SorcererClockworkOlleCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Olle",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.DECEPTION,
                origin_feat=origin_feats.Lucky(),
            ),
        )
