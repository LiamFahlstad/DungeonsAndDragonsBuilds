"""
Astrid: template player character for the one-shot "A Christmas Guest"
(campaigns/a_christmas_guest). Level 3 Light Domain Cleric.

Concept: the daughter who was to walk as Lucia this year. She sings, smiles
and holds the family together, and she is the one pretending to smile.

Role: the healer, and the light against Krampus's darkness. Healing Word
and Cure Wounds keep the family up, Bless and Guiding Bolt help them hit,
Warding Flare blinds attackers, and Radiance of the Dawn burns away
magical darkness. Musician gives the family Heroic Inspiration after a
rest.

Items: the Christmas magic turned her Lucia costume into gear. Her theme is
Lucia's light and healing: Potions of Healing to hand out, Holy Water to
throw at Krampus (2d8 Radiant against a Fiend) and a Healer's Kit to
stabilize the fallen. Her Backpack (+8 slots) gives her 12 item slots (3 +
Strength modifier + 8); 10 are used: the gown (2), the candlestick (1),
the Lucia crown (1, her holy symbol), three potions, two flasks of Holy
Water and the kit (1 each).
"""

from building.character_builder import CharacterBuilder
from content.classes import class_builder
from content.classes.class_builder import StarterClassBuilder
from content.classes.cleric.cleric import (
    ClericLevel1,
    ClericLevel2,
    ClericLevel3,
    DivineOrderThaumaturgeChoice,
)
from content.classes.cleric.subclasses.cleric_light import (
    ClericLightCustomStarterClassArgs,
    ClericLightLevel3,
)
from content import backgrounds
from content.feats import origin_feats
from content.items import armor, gear, weapons
from content.species import human
from content.spells import spell_classes as Spells
from rules.abilities import Ability, Skill
from engine.character.ability_scores import StandardArrayAbilityScores
from engine.items.item_improvements import Reskin


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=ClericLightCustomStarterClassArgs(
            skills=[
                Skill.MEDICINE,
                Skill.INSIGHT,
            ],
        ),
        base_class_level=3,
        abilities=StandardArrayAbilityScores(
            strength=13,
            dexterity=12,
            constitution=14,
            intelligence=8,
            wisdom=15,
            charisma=10,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.WISDOM, 2),
                (Ability.CONSTITUTION, 1),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.PERFORMANCE,
                Skill.PERSUASION,
            ]
        ),
        add_default_equipment=False,
        # The Lucia songs: Heroic Inspiration for the family after a rest.
        origin_feat=origin_feats.Musician(),
        armor=[
            armor.BreastplateArmor(
                armor_improvements=[
                    Reskin(
                        "Lucia Gown",
                        "A white Lucia gown with a red sash. Since the Christmas "
                        "magic came, it turns blows like steel. Counts as a Breastplate.",
                    )
                ]
            ),
        ],
        weapons=[
            weapons.Mace(
                weapon_improvements=[
                    Reskin(
                        "Brass Candlestick",
                        "A heavy brass candlestick from the dinner table. Its candle "
                        "never goes out. Counts as a Mace.",
                    )
                ]
            ),
        ],
        items=[
            # The crown of candles she wears as Lucia is her holy symbol.
            (gear.HolySymbol(), 1),
            (gear.Backpack(), 1),  # the Lucia basket
            (gear.PotionOfHealing(), 3),
            (gear.HolyWater(), 2),  # from the church font; Krampus is a Fiend
            (gear.HealersKit(), 1),
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: ClericLevel1(
                    cantrip_1=Spells.Light,
                    cantrip_2=Spells.SacredFlame,
                    cantrip_3=Spells.Guidance,
                    spell_1=Spells.HealingWord,
                    spell_2=Spells.CureWounds,
                    spell_3=Spells.Bless,
                    spell_4=Spells.GuidingBolt,
                    divine_order=DivineOrderThaumaturgeChoice(
                        extra_cantrip=Spells.Thaumaturgy,
                    ),
                ),
                2: ClericLevel2(
                    spell=Spells.ShieldOfFaith,
                ),
                3: ClericLevel3(
                    spell=Spells.Aid,
                ),
            },
            subclass_features_by_level={
                3: ClericLightLevel3(),
            },
        ),
    )


class Y2024ClericLightAstridCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Astrid",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.PERCEPTION,
                origin_feat=origin_feats.Healer(),
            ),
        )
