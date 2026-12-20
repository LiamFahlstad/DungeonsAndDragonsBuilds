"""
Gabriel Gråskägg - Dwarf Cleric (level 4, Light Domain).

Mål: Hitta tillbaka till sin tro i den mörka tiden efter lichen! Vill få nog
kraft att göra sin egen ward så han kan lämna Stonehill.

Hemlis: Född Gabriel Gryningsljus, egentligen en high priest men som har
tappat delar av sin kraft för många år sedan när han började tvivla på sin
gud efter att han blev utkastad hemifrån.
"""

from Builds.CharacterBuilder import CharacterBuilder
from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.ClassBuilder import StarterClassBuilder
from CharacterContent.Classes.BaseClasses.ClericBase import (
    ClericLevel1,
    ClericLevel2,
    ClericLevel3,
    ClericLevel4,
    DivineOrderProtectorChoice,
)
from CharacterContent.Classes.SubClasses2024.ClericLight import (
    ClericLightCustomStarterClassArgs,
    ClericLightLevel3,
)
from CharacterContent.Features.CharacterFeats import (
    Backgrounds,
    GeneralFeats,
    OriginFeats,
)
from CharacterContent.Items import Armor, Weapons
from CharacterContent.Species import Dwarf
from CharacterContent.ToolProficiencies.Proficiencies import CooksUtensils
from core.definitions import Ability, Skill
from model.ability_scores import PointBuyAbilityScores
from CharacterContent.Spells import SpellClasses as Spells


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
        background_ability_bonuses=Backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.WISDOM, 1),
                (Ability.STRENGTH, 2),
            ]
        ),
        background_skill_proficiencies=Backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.ARCANA,
                Skill.HISTORY,
            ]
        ),
        add_default_equipment=True,
        origin_feat=OriginFeats.Tough(),
        # RAW Sage's tool proficiency is Calligrapher's Supplies, but the
        # answers explicitly asked for Cook's Utensils, so that's what's used.
        tool_proficiencies=[CooksUtensils()],
        armor=[],
        weapons=[],
        base_class_level_features=ClassBuilder.BaseClassLevelFeatures(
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
                    general_feat=GeneralFeats.AbilityScoreImprovement(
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
            species_builder=Dwarf.DwarfSpeciesBuilder(),
        )
        self.drop_item(Armor.ChainShirtArmor)
        self.add_adventuring_gear(
            "Stonehill Armory Upgrade",
            armor=[Armor.SplintArmor()],
            weapons=[Weapons.Battleaxe(), Weapons.LightCrossbow()],
        )
        self.add_adventuring_gear(
            "Adventure to Ashelm",
            weapons=[Weapons.ModarinsWrath()],
        )
