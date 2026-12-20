"""
Gabriel Gråskägg - Dwarf Cleric (level 4, Light Domain).

Mål: Hitta tillbaka till sin tro i den mörka tiden efter lichen! Vill få nog
kraft att göra sin egen ward så han kan lämna Stonehill.

Hemlis: Född Gabriel Gryningsljus, egentligen en high priest men som har
tappat delar av sin kraft för många år sedan när han började tvivla på sin
gud efter att han blev utkastad hemifrån.
"""

from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.cleric_base import (
    ClericLevel1,
    ClericLevel2,
    ClericLevel3,
    ClericLevel4,
    DivineOrderProtectorChoice,
)
from character_content.classes.subclasses_2024.cleric_light import (
    ClericLightCustomStarterClassArgs,
    ClericLightLevel3,
)
from character_content.features.character_feats import (
    backgrounds,
    general_feats,
    origin_feats,
)
from character_content.items import armor, weapons
from character_content.species import dwarf
from character_content.tool_proficiencies.proficiencies import CooksUtensils
from rules.abilities import Ability, Skill
from engine.character.ability_scores import PointBuyAbilityScores
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=ClericLightCustomStarterClassArgs(
            skills=[
                Skill.INSIGHT,
                Skill.PERSUASION,
            ],
        ),
        base_class_level=4,
        # Point buy (27 pts): WIS 15 (9) + CON 14 (7) + CHA 13 (5) + DEX 12 (4)
        # + INT 10 (2) + STR 8 (0) = 27. These are the pre-background scores;
        # the Sage background bonuses below bring WIS/CON to 16/16.
        abilities=PointBuyAbilityScores(
            strength=13,
            dexterity=10,
            constitution=14,
            intelligence=8,
            wisdom=15,
            charisma=12,
        ),
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.WISDOM, 1),
                (Ability.STRENGTH, 2),
            ]
        ),
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.ARCANA,
                Skill.HISTORY,
            ]
        ),
        add_default_equipment=True,
        origin_feat=origin_feats.Tough(),
        # RAW Sage's tool proficiency is Calligrapher's Supplies, but the
        # answers explicitly asked for Cook's Utensils, so that's what's used.
        tool_proficiencies=[CooksUtensils()],
        armor=[],
        weapons=[],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: ClericLevel1(
                    cantrip_1=Spells.Guidance,
                    cantrip_2=Spells.SacredFlame,
                    cantrip_3=Spells.Thaumaturgy,
                    spell_1=Spells.Bless,
                    spell_2=Spells.CureWounds,
                    spell_3=Spells.GuidingBolt,
                    spell_4=Spells.ShieldOfFaith,
                    divine_order=DivineOrderProtectorChoice(),
                ),
                2: ClericLevel2(
                    spell=Spells.HealingWord,
                ),
                3: ClericLevel3(
                    spell=Spells.ZoneOfTruth,
                ),
                4: ClericLevel4(
                    # Placeholder ASI pick - confirm with the player (could be a feat instead).
                    general_feat=general_feats.AbilityScoreImprovement(
                        [
                            (Ability.WISDOM, 2),
                        ]
                    ),
                    cantrip=Spells.Resistance,
                    spell=Spells.Silence,
                ),
            },
            subclass_features_by_level={
                3: ClericLightLevel3(),
            },
        ),
    )


class Y2024ClericLightGabrielGreybeardCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Gabriel Greybeard",
            starter_class_builder=get_starter_class_builder(),
            species_builder=dwarf.DwarfSpeciesBuilder(),
        )
        self.drop_item(armor.ChainShirtArmor)
        self.add_adventuring_gear(
            "Stonehill Armory Upgrade",
            armor=[armor.SplintArmor()],
            weapons=[weapons.Battleaxe(), weapons.LightCrossbow()],
        )
        self.add_adventuring_gear(
            "Adventure to Ashelm",
            weapons=[weapons.ModarinsWrath()],
        )
