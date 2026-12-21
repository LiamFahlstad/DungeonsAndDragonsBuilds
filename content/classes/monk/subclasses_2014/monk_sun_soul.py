from engine.features.feature import (
    Feature,
    FeatureActivation,
    ActionType,
    FeatureTarget,
)
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Option, Paragraph, dc_formula
from rules.abilities import Ability
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.monk.monk import MonkMulticlassBuilder, MonkCustomStarterClassArgs
from engine.character.grants import Grants
from rules.abilities import Ability, Skill
from rules.classes import MonkSubclass2014, CharacterClass
from engine.spells.spell_list import SpellPick


class RadiantSunBolt(Feature):
    def __init__(self):
        super().__init__(
            name="Radiant Sun Bolt",
            origin="Way of the Sun Soul Monk Level 3",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION, range="30 Feet"
            ),
            usage_tags=["damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Hurl searing bolts of magical radiance."),
            Facts(
                (
                    (
                        "Attack",
                        "A ranged spell attack, range 30 feet, usable with the Attack action. You're proficient and add your Dexterity modifier to attack and damage.",
                    ),
                    ("Damage", "Martial Arts die + Dexterity modifier radiant damage"),
                    (
                        "Flurry",
                        "When you use it as part of the Attack action, spend 1 ki point to make it twice as a bonus action",
                    ),
                    (
                        "Extra Attack",
                        "Once you have Extra Attack, any of the Attack action's attacks can be this one",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You can hurl searing bolts of magical radiance.\n"
            "\n"
            "You gain a new attack option that you can use with the Attack action. This special attack is a ranged spell attack with a range of 30 feet. You are proficient with it, and you add your Dexterity modifier to its attack and damage rolls. Its damage is radiant, and its damage die is determined by your Martial Arts feature, as shown in the Martial Arts column of the Monk table.\n"
            "\n"
            "When you take the Attack action on your turn and use this special attack as part of it, you can spend 1 ki point to make the special attack twice as a bonus action.\n"
            "\n"
            "When you gain the Extra Attack feature, this special attack can be used for any of the attacks you make as part of the Attack action."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class SearingArcStrike(Feature):
    def __init__(self):
        super().__init__(
            name="Searing Arc Strike",
            origin="Way of the Sun Soul Monk Level 6",
            activation=FeatureActivation(action_type=ActionType.BONUS_ACTION),
            usage_tags=["damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Trigger", "Right after you take the Attack action on your turn"),
                    ("Cost", "2 ki points: cast Burning Hands as a bonus action"),
                    (
                        "Upcast",
                        "Each extra ki point raises its level by 1; spend at most half your Monk level in total",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You gain the ability to channel your ki into searing waves of energy. Immediately after you take the Attack action on your turn, you can spend 2 ki points to cast the Burning Hands spell as a bonus action.\n"
            "\n"
            "You can spend additional ki points to cast Burning Hands as a higher level spell. Each additional ki point you spend increases the spell's level by 1. The maximum number of ki points (2 plus any additional points) that you can spend on the spell equals half your monk level."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.AREA


class SearingSunburst(Feature):
    def __init__(self):
        super().__init__(
            name="Searing Sunburst",
            origin="Way of the Sun Soul Monk Level 11",
            activation=FeatureActivation(
                action_type=ActionType.ACTION, range="150 Feet (20-Foot-Radius Sphere)"
            ),
            usage_tags=["damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Hurl an orb that erupts into radiant light."),
            Facts(
                (
                    ("Action", "Action"),
                    ("Range", "A point within 150 feet"),
                    ("Area", "20-foot-radius sphere"),
                    (
                        "Save",
                        f"Constitution ({dc_formula(Ability.WISDOM)}); a creature behind opaque total cover doesn't need to save",
                    ),
                    ("Failed", "2d6 radiant damage"),
                    ("Empower", "Spend up to 3 ki points: +2d6 damage each"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You gain the ability to create an orb of light that erupts into a devastating explosion. As an action, you magically create an orb and hurl it at a point you choose within 150 feet, where it erupts into a sphere of radiant light for a brief but deadly instant.\n"
            "\n"
            "Each creature in that 20-foot-radius sphere must succeed on a Constitution saving throw or take 2d6 radiant damage. A creature doesn't need to make the save if the creature is behind total cover that is opaque.\n"
            "\n"
            "You can increase the sphere's damage by spending ki points. Each point you spend, up to a maximum of 3, increases the damage by 2d6."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.AREA


class SunShield(Feature):
    def __init__(self):
        super().__init__(
            name="Sun Shield",
            origin="Way of the Sun Soul Monk Level 17",
            activation=FeatureActivation(
                action_type=ActionType.REACTION, range="30 Feet"
            ),
            usage_tags=["damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("You become wreathed in a luminous, magical aura."),
            Facts(
                (
                    (
                        "Light",
                        "Bright light in a 30-foot radius and dim light for an additional 30 feet",
                    ),
                    ("Toggle", "Extinguish or restore the light as a Bonus Action"),
                )
            ),
            Option(
                "Retaliate",
                (
                    Facts(
                        (
                            ("Action", "Reaction"),
                            (
                                "Trigger",
                                "A creature hits you with a melee attack while the light shines",
                            ),
                            ("Radiant damage", "5 + Wisdom modifier, to that creature"),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You become wreathed in a luminous, magical aura. You shed bright light in a 30-foot radius and dim light for an additional 30 feet. You can extinguish or restore the light as a bonus action.\n"
            "\n"
            "If a creature hits you with a melee attack while this light shines, you can use your reaction to deal radiant damage to the creature. The radiant damage equals 5 + your Wisdom modifier."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


@attr.dataclass
class MonkSunSoulLevel3(class_builder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(RadiantSunBolt())


@attr.dataclass
class MonkSunSoulLevel6(class_builder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SearingArcStrike())


@attr.dataclass
class MonkSunSoulLevel11(class_builder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SearingSunburst())


@attr.dataclass
class MonkSunSoulLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SunShield())


class MonkSunSoulCustomStarterClassArgs(MonkCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
        monk_level: int,
        unarmed_strike: Ability,
    ):
        super().__init__(
            subclass=MonkSubclass2014.SUN_SOUL.value,
            skills=skills,
            monk_level=monk_level,
            unarmed_strike=unarmed_strike,
        )


class MonkSunSoulMulticlassBuilder(MonkMulticlassBuilder):

    def __init__(
        self,
        monk_level_features: class_builder.BaseClassLevelFeatures,
        monk_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            monk_level_features=monk_level_features,
            monk_level=monk_level,
            subclass=MonkSubclass2014.SUN_SOUL.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=MonkSubclass2014.SUN_SOUL,
    character_class=CharacterClass.MONK,
    args_class=MonkSunSoulCustomStarterClassArgs,
    levels={
        3: MonkSunSoulLevel3,
        6: MonkSunSoulLevel6,
        11: MonkSunSoulLevel11,
        17: MonkSunSoulLevel17,
    },
)
