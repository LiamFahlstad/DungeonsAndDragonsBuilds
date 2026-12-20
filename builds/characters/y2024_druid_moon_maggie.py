from builds.character_builder import CharacterBuilder
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.class_builder import StarterClassBuilder
from character_content.classes.base_classes.druid_base import (
    DruidLevel1,
    DruidLevel2,
    DruidLevel3,
)
from character_content.classes.subclasses_2024.druid_moon import (
    DruidMoonCustomStarterClassArgs,
    DruidMoonLevel3,
)
from character_content.features.character_feats import backgrounds, origin_feats
from character_content.items import armor, items, weapons
from character_content.species import halfling
from character_content.tool_proficiencies.proficiencies import CartographersTools
from combat.monsters.cr_0.monsters import Cat
from combat.monsters.cr_1.monsters import BrownBear, DireWolf, GiantSpider
from rules.abilities import Ability, Skill
from engine.character.ability_scores import PointBuyAbilityScores
from character_content.spells import spell_classes as Spells


def get_starter_class_builder():
    return StarterClassBuilder(
        non_generic_arguments=DruidMoonCustomStarterClassArgs(
            skills=[
                Skill.PERCEPTION,
                Skill.ARCANA,
            ],
        ),
        base_class_level=3,
        # Point buy 27: STR 8, DEX 14, CON 15, INT 10, WIS 15, CHA 8.
        # Guide background: +2 WIS, +1 CON -> final 8 / 14 / 16 / 10 / 17 / 8.
        abilities=PointBuyAbilityScores(
            strength=8,
            dexterity=14,
            constitution=15,
            intelligence=10,
            wisdom=14,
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
                Skill.STEALTH,
                Skill.SURVIVAL,
            ]
        ),
        add_default_equipment=False,
        origin_feat=origin_feats.Alert(),
        armor=[
            armor.LeatherArmor(),
            armor.ShieldArmor(),
        ],
        weapons=[
            weapons.Sickle(),
        ],
        # One-shot party role: healer and mapmaker. Only gear that can matter
        # on the adventure; climbing gear is left to Hanna, light and tools to
        # Dessie. She carries the oil and tinderbox for Dessie's lantern and
        # Dessie's crowbar, since Dessie and Hanna have no slots left.
        items=[
            (items.Backpack(), 1),
            (items.DruidicFocus(), 1),
            (items.HealersKit(), 1),
            (items.FlasksOfOil(), 1),
            (items.Tinderbox(), 1),
            (items.Crowbar(), 1),
        ],
        tool_proficiencies=[CartographersTools()],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: DruidLevel1(
                    cantrip_1=Spells.Guidance,
                    cantrip_2=Spells.ProduceFlame,
                    spell_1=Spells.Entangle,
                    spell_2=Spells.FaerieFire,
                    spell_3=Spells.HealingWord,
                    spell_4=Spells.Thunderwave,
                ),
                2: DruidLevel2(
                    # Placeholder 1st-level pick (level 2 slot only allows 1st
                    # level); swapped for Pass without Trace via replace_spells.
                    spell=Spells.FogCloud,
                    known_forms=[BrownBear, DireWolf, GiantSpider, Cat],
                ),
                3: DruidLevel3(
                    spell=Spells.SpikeGrowth,
                ),
            },
            subclass_features_by_level={
                3: DruidMoonLevel3(),
            },
        ),
    )


class Y2024DruidMoonMaggieCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Maggie",
            starter_class_builder=get_starter_class_builder(),
            species_builder=halfling.HalflingSpeciesBuilder(),
        )
        # Kingdom Saving Agency mission issue (the agency that recruited the
        # party): Maggie is the party's healer and guide. The agency's map of
        # the mission area.
        self.add_adventuring_gear(
            "Kingdom Saving Agency",
            items=[
                (items.Map(), 1),
            ],
            gold=10,  # travel expenses
        )
