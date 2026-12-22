"""
PC 2: template player character for the one-shot "A Christmas Guest"
(campaigns/a_christmas_guest). Level 3 Life Domain Cleric, the simplest
Cleric for a new player: Disciple of Life is passive (each healing spell
heals 2 + the spell's level more), and Preserve Life is one big group heal
(Channel Divinity: 15 Hit Points shared among Bloodied allies). Divine
Order: Protector (Heavy armor and Martial weapons), so she stands at the
front with Chain Mail and a Shield (AC 18) and needs no Dexterity.

Concept: the daughter who was to walk as Lucia this year. She sings, smiles
and holds the family together, and she is the one pretending to smile.

Role: the healer. Healing Word, Cure Wounds and Preserve Life keep the
family up, Prayer of Healing and Aid after a fight; Bless, Shield of Faith
and Sanctuary protect them, Guiding Bolt and Sacred Flame burn Krampus. The
Light cantrip (her Lucia candles) lights the darkness. Musician gives the
family Heroic Inspiration after a rest. Her spells are simple: no summons.

Items: the Christmas magic turned her Lucia costume into gear. Her theme is
Lucia's light and healing: Potions of Healing to hand out, Holy Water to
throw at Krampus (2d8 Radiant against a Fiend) and a Healer's Kit to
stabilize the fallen. Her Backpack (+8 slots) gives her 13 item slots (3 +
Strength modifier + 8); 12 are used: the coat (3), the tray (1), the
candlestick (1), the Lucia crown (1, her holy symbol), three potions, two
flasks of Holy Water and the kit (1 each).
"""

from building.character_builder import CharacterBuilder
from content.classes import class_builder
from content.classes.class_builder import StarterClassBuilder
from content.classes.cleric.cleric import (
    ClericLevel1,
    ClericLevel2,
    ClericLevel3,
    DivineOrderProtectorChoice,
)
from content.classes.cleric.subclasses.cleric_life import (
    ClericLifeCustomStarterClassArgs,
    ClericLifeLevel3,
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
        non_generic_arguments=ClericLifeCustomStarterClassArgs(
            skills=[
                Skill.MEDICINE,
                Skill.INSIGHT,
            ],
        ),
        base_class_level=3,
        abilities=PointBuyAbilityScores(
            strength=14,
            dexterity=8,
            constitution=15,
            intelligence=8,
            wisdom=14,
            charisma=12,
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
            armor.ChainMailArmor(
                armor_improvements=[
                    Reskin(
                        "Winter Coat",
                        "A long, heavy wool coat worn over a white Lucia gown. Since "
                        "the Christmas magic came, it turns blows like steel. Counts "
                        "as Chain Mail.",
                    )
                ]
            ),
            armor.ShieldArmor(
                armor_improvements=[
                    Reskin(
                        "Kitchen Tray",
                        "The round tray the Lucia buns and coffee are carried on, "
                        "still smelling of saffron. Counts as a Shield.",
                    )
                ]
            ),
        ],
        weapons=[
            weapons.Warhammer(
                weapon_improvements=[
                    Reskin(
                        "Candlestick",
                        "A heavy brass candlestick from the dinner table. Its candle "
                        "never goes out. Counts as a Warhammer.",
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
                    # Life Domain Spells are always prepared on top of
                    # these: Bless, Cure Wounds, Aid, Lesser Restoration.
                    spell_1=Spells.HealingWord,
                    spell_2=Spells.GuidingBolt,
                    spell_3=Spells.ShieldOfFaith,
                    spell_4=Spells.Sanctuary,
                    # Heavy armor and Martial weapons.
                    divine_order=DivineOrderProtectorChoice(),
                ),
                2: ClericLevel2(
                    # Krampus hides his magic in innocent things.
                    spell=Spells.DetectMagic,
                ),
                3: ClericLevel3(
                    spell=Spells.PrayerOfHealing,
                ),
            },
            subclass_features_by_level={
                3: ClericLifeLevel3(),
            },
        ),
    )


class Y2024ClericLifePC2CharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="PC 2",
            starter_class_builder=get_starter_class_builder(),
            species_builder=human.HumanSpeciesBuilder(
                skill_proficiency=Skill.PERCEPTION,
                origin_feat=origin_feats.Healer(),
            ),
        )
