"""
PC 5: template player character for the one-shot "A Christmas Guest"
(campaigns/a_christmas_guest). Level 3 Fiend Warlock, the easiest caster
for a new player: Eldritch Blast every turn (Agonizing Blast adds his
Charisma to its damage, Repelling Blast pushes Krampus 10 feet), only two
spell slots that come back on a Short Rest, and Dark One's Blessing gives
him Temporary Hit Points when he drops an enemy. Eldritch Mind keeps Hex
going (Advantage on Concentration saves). No summons.

Concept: the grandfather, a retired watchmaker who has wound the family's
old clock every Christmas for fifty years. Fifty years ago, the night his
shop nearly burned down, a voice ticking inside the old clock offered him
a bargain, and he took it. When the clock stopped tonight, that old pact
woke. (GM: Krampus is a fiend too, and may know the voice in the clock.)

Role: the blaster and the family's voice. Eldritch Blast, Hex and the
Fiend's Scorching Ray and Burning Hands for damage, Command to make
Krampus drop or flee, Armor of Agathys and Misty Step when Krampus gets
close, Protection from Evil and Good against the fiend. Persuasion,
Deception and Insight for talking.

Items: his theme is the watchmaker's eye for magic: a Magnifying Glass (his
loupe) and two Spell Scrolls from the Warlock spell list (old Christmas
cards whose greetings turned into spells): Detect Magic to find the magic
Krampus hides in innocent things, and Comprehend Languages to read the
sigil around the house. His Backpack (+8 slots) gives him 10 item slots (3
+ Strength modifier + 8); 6 are used: the sweater (1), the broom (1), the
pocket watch (1, his arcane focus), the magnifying glass (1) and the two
scrolls (1 each).
"""

from building.character_builder import CharacterBuilder
from content.classes import class_builder
from content.classes.class_builder import StarterClassBuilder
from content.classes.warlock.invocations.invocation_names import (
    InvocationsLevel0,
    InvocationsLevel2,
)
from content.classes.warlock.warlock import (
    WarlockLevel1,
    WarlockLevel2,
    WarlockLevel3,
)
from content.classes.warlock.subclasses.warlock_fiend import (
    WarlockFiendCustomStarterClassArgs,
    WarlockFiendLevel3,
)
from content import backgrounds
from content.feats import origin_feats
from content.items import armor, gear, weapons
from content.species import human
from content.spells import spell_classes as Spells
from rules.abilities import Ability, Skill
from engine.character.ability_scores import PointBuyAbilityScores
from engine.items.item_improvements import Reskin


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=WarlockFiendCustomStarterClassArgs(
            skills=[
                Skill.ARCANA,
                Skill.DECEPTION,
            ],
        ),
        base_class_level=3,
        abilities=PointBuyAbilityScores(
            strength=8,
            dexterity=14,
            constitution=15,
            intelligence=10,
            wisdom=10,
            charisma=14,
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
        armor=[
            armor.StuddedLeatherArmor(
                armor_improvements=[
                    Reskin(
                        "Ugly Christmas Sweater",
                        "A brown Christmas sweater with a snowman on it, worn "
                        "every December for forty years. Counts as Studded Leather "
                        "Armor.",
                    )
                ]
            ),
        ],
        weapons=[
            weapons.Quarterstaff(
                weapon_improvements=[
                    Reskin(
                        "Broom",
                        "The stiff birch broom from the porch, good for leaning on "
                        "like a walking stick. Counts as a Quarterstaff.",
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
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: WarlockLevel1(
                    cantrip_1=Spells.EldritchBlast,
                    cantrip_2=Spells.Prestidigitation,
                    spell_1=Spells.Hex,
                    spell_2=Spells.ArmorOfAgathys,
                    eldritch_invocation=InvocationsLevel0.ELDRITCH_MIND,
                ),
                2: WarlockLevel2(
                    spell=Spells.ProtectionFromEvilAndGood,
                    eldritch_invocation_1=InvocationsLevel2.AGONIZING_BLAST,
                    eldritch_invocation_2=InvocationsLevel2.REPELLING_BLAST,
                ),
                3: WarlockLevel3(
                    spell=Spells.MistyStep,
                ),
            },
            subclass_features_by_level={
                3: WarlockFiendLevel3(),
            },
        ),
    )


class Y2024WarlockFiendPC5CharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="PC 5",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.PERSUASION,
                origin_feat=origin_feats.Lucky(),
            ),
        )
