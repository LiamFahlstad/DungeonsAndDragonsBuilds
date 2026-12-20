"""
Astrid: template player character for the one-shot "A Christmas Guest"
(combat/campaigns/a_christmas_guest). Level 3 Light Domain Cleric.

Concept: the daughter who was to walk as Lucia this year. She sings, smiles
and holds the family together, and she is the one pretending to smile.

Role: the healer, and the light against Krampus's darkness. Healing Word
and Cure Wounds keep the family up, Bless and Guiding Bolt help them hit,
Warding Flare blinds attackers, and Radiance of the Dawn burns away
magical darkness. Musician gives the family Heroic Inspiration after a
rest.

Items: the Christmas magic turned her Lucia costume into gear. Her item
slots are full: 4 of 4 (3 + Strength modifier, no bag) with the gown (2),
the candlestick (1) and the Lucia crown (1, her holy symbol).
"""

from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.cleric_base import (
    ClericLevel1,
    ClericLevel2,
    ClericLevel3,
    DivineOrderThaumaturgeChoice,
)
from character_content.classes.subclasses_2024.cleric_light import (
    ClericLightCustomStarterClassArgs,
    ClericLightLevel3,
)
from character_content.features.character_feats import backgrounds, origin_feats
from character_content.items import armor, items, weapons
from character_content.species import human
from character_content.spells import spell_classes as Spells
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
            (items.HolySymbol(), 1),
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
