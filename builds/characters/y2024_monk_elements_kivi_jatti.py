"""
Skeleton build for Kivi Jätti's Monk (level 4, Way of the Four Elements).

This is a minimal starting point, not a finished build. Every line marked
TODO is a placeholder value you should replace with your own choice. See
y2024_monk_elements_krag_stormfist.py in this same folder for a fully worked
out example of the same subclass.
"""

from builds.character_builder import CharacterBuilder
from content.classes.base_classes import class_builder
from content.classes.base_classes.class_builder import StarterClassBuilder
from content.classes.base_classes.monk_base import (
    MonkLevel1,
    MonkLevel2,
    MonkLevel3,
    MonkLevel4,
)
from content.classes.subclasses_2024.monk_elements import (
    MonkElementsCustomStarterClassArgs,
    MonkElementsLevel3,
)
from content.features.character_feats import backgrounds, general_feats, origin_feats
from content.features.class_features.monk import monk_features
from content.features.species_features import goliath_features
from content.items import gear, weapons
from content.species import goliath
from content.tool_proficiencies import Drum, NavigatorsTools
from rules.abilities import Ability, Skill
from engine.character.ability_scores import PointBuyAbilityScores
from content.spells import spell_classes as Spells


def get_starter_class_builder():
    monk_level = 4
    martial_arts_die = monk_features.LEVEL_TO_MARTIAL_ARTS_DIE[monk_level]
    return StarterClassBuilder(
        non_generic_arguments=MonkElementsCustomStarterClassArgs(
            skills=[
                Skill.ACROBATICS,
                Skill.STEALTH,
            ],
            monk_level=monk_level,
            unarmed_strike=Ability.DEXTERITY,
        ),
        base_class_level=monk_level,
        # TODO: Point Buy - spend exactly 27 points across your six abilities.
        # Each score must be between 8 and 15. Costs per score:
        #   8 -> 0 pts   10 -> 2 pts   12 -> 4 pts   14 -> 7 pts
        #   9 -> 1 pt    11 -> 3 pts   13 -> 5 pts   15 -> 9 pts
        abilities=PointBuyAbilityScores(
            strength=12,  # 4 pts
            dexterity=15,  # 9 pts
            constitution=13,  # 5 pts
            intelligence=8,  # 0 pts
            wisdom=15,  # 9 pts
            charisma=8,  # 0 pts
        ),
        # TODO: replace with your actual background's ability bonuses (PHB background list).
        background_ability_bonuses=backgrounds.FreeBackgroundAbilityBonus(
            [
                (Ability.DEXTERITY, 2),
                (Ability.WISDOM, 1),
            ]
        ),
        # TODO: replace with your actual background's skill proficiencies.
        background_skill_proficiencies=backgrounds.FreeBackgroundSkillProficiency(
            [
                Skill.PERCEPTION,
                Skill.ATHLETICS,
            ]
        ),
        add_default_equipment=False,
        origin_feat=origin_feats.TavernBrawler(),
        armor=[],
        weapons=[
            weapons.UnarmedStrike(
                player_is_proficient=True,
                ability=Ability.DEXTERITY,
                damage_roll=martial_arts_die,
            ),
            weapons.Dagger(),
        ],
        tool_proficiencies=[
            NavigatorsTools(),
            Drum(),
        ],
        # Explorer's Pack contents, listed explicitly.
        items=[
            (gear.Backpack(), 1),
            (gear.Bedroll(), 1),
            (gear.FlasksOfOil(), 2),
            (gear.Rations(), 10),
            (gear.Rope(), 1),
            (gear.Tinderbox(), 1),
            (gear.Torch(), 10),
            (gear.Waterskin(), 1),
            (gear.Drum(), 1),
        ],
        base_class_level_features=class_builder.BaseClassLevelFeatures(
            base_class_features_by_level={
                1: MonkLevel1(),
                2: MonkLevel2(),
                3: MonkLevel3(),
                4: MonkLevel4(
                    # Placeholder ASI pick - confirm with the player (could be a feat instead).
                    general_feat=general_feats.Grappler(
                        character_level=4,
                        ability=Ability.DEXTERITY,
                    ),
                ),
            },
            subclass_features_by_level={
                3: MonkElementsLevel3(),
            },
        ),
    )


class Y2024MonkElementsKiviJattiCharacterBuilder(CharacterBuilder):
    def __init__(self):
        super().__init__(
            name="Kivi Jätti",
            starter_class_builder=get_starter_class_builder(),
            # TODO: choose your species. Goliath is used here as a simple
            # placeholder with no extra sub-choices required.
            species_builder=goliath.GoliathSpeciesBuilder(
                giant_ancestry_type=goliath_features.GiantAncestryType.HILL_GIANT
            ),
        )
        # Stonehill Armory upgrade (gifted, not purchased): no armor or
        # weapons - he's not offered any. Unarmored Defense (10 + Dex +
        # Wis) beats any armor he could wear (and armor would cost him
        # Unarmored Movement/Martial Arts), and his Unarmed Strike already
        # matches or beats any weapon he could carry, melee or ranged - a
        # Monk really doesn't need weapons. Given a stock of good potions
        # instead: healing to keep him standing, Speed for extra mobility
        # on top of Unarmored Movement, and Resistance for whatever damage
        # type a fight throws at him.
        self.add_adventuring_gear(
            "Stonehill Armory Upgrade",
            items=[
                (gear.PotionOfHealing(), 2),
                (gear.PotionOfInvisibility(), 1),
                (gear.PotionOfSpeed(), 1),
                (gear.PotionOfResistance(), 1),
                (gear.Scroll(Spells.HealingWord), 1),
                (gear.Scroll(Spells.MistyStep), 1),
            ],
        )
        # Adventure to Ashelm: a Curse-Energy Bandage, infused bindings that
        # empower his Unarmed Strikes with necrotic damage.
        self.add_adventuring_gear(
            "Adventure to Ashelm",
            items=[(gear.CurseEnergyBandage(), 1)],
        )
        # Wrath of Durmor: Durmor's Broken Heart, the ember-like ore the
        # Manifestation of Durmor left behind (+10 to one ability check per
        # Long Rest).
        self.add_adventuring_gear(
            "Wrath of Durmor",
            items=[(gear.DurmorsBrokenHeart(), 1)],
        )
