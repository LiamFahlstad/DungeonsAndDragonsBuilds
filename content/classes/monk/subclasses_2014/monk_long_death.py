from engine.features.feature import (
    Feature,
    FeatureActivation,
    ActionType,
    FeatureTarget,
)
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph, Table
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.monk.monk import MonkMulticlassBuilder, MonkCustomStarterClassArgs
from engine.character.grants import Grants
from rules.abilities import Ability, Skill
from rules.classes import MonkSubclass2014, CharacterClass
from engine.spells.spell_list import SpellPick


class TouchOfDeath(Feature):
    def __init__(self):
        super().__init__(
            name="Touch of Death",
            origin="Way of the Long Death Monk Level 3",
            activation=FeatureActivation(range="5 Feet"),
            usage_tags=["heal"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Extract vitality from another creature as it nears its demise."),
            Facts(
                (
                    (
                        "Trigger",
                        "You reduce a creature within 5 feet of you to 0 Hit Points",
                    ),
                    (
                        "Temporary HP",
                        "Wisdom modifier + Monk level (minimum 1)",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Your study of death allows you to extract vitality from another creature as it nears its demise. When you reduce a creature within 5 feet of you to 0 hit points, you gain temporary hit points equal to your Wisdom modifier + your monk level (minimum of 1 temporary hit point)."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class HourOfReaping(Feature):
    def __init__(self):
        super().__init__(
            name="Hour of Reaping",
            origin="Way of the Long Death Monk Level 6",
            activation=FeatureActivation(
                action_type=ActionType.ACTION,
                duration="Until End of Next Turn",
                range="30 Feet",
            ),
            usage_tags=["control"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Your soul has been touched by the shadow of death, letting you unsettle or terrify those around you."
            ),
            Facts(
                (
                    ("Action", "Action"),
                    ("Target", "Each creature within 30 feet that can see you"),
                    ("Save", "Wisdom"),
                    (
                        "Failed save",
                        "Frightened of you until the end of your next turn",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You gain the ability to unsettle or terrify those around you as an action, for your soul has been touched by the shadow of death. When you take this action, each creature within 30 feet of you that can see you must succeed on a Wisdom saving throw or be frightened of you until the end of your next turn."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.AREA


class MasteryOfDeath(Feature):
    def __init__(self):
        super().__init__(
            name="Mastery of Death",
            origin="Way of the Long Death Monk Level 11",
            usage_tags=["heal"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Use your familiarity with death to escape its grasp."),
            Facts(
                (
                    ("Trigger", "You're reduced to 0 Hit Points"),
                    ("Cost", "1 ki point (no action required)"),
                    ("Effect", "You have 1 Hit Point instead"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You use your familiarity with death to escape its grasp. When you are reduced to 0 hit points, you can expend 1 ki point (no action required) to have 1 hit point instead."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class TouchOfTheLongDeath(Feature):
    def __init__(self):
        super().__init__(
            name="Touch of the Long Death",
            origin="Way of the Long Death Monk Level 17",
            activation=FeatureActivation(
                action_type=ActionType.ACTION, range="Touch (5 Feet)"
            ),
            usage_tags=["damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Channel the energy of death into a creature."),
            Facts(
                (
                    ("Action", "Action"),
                    ("Target", "One creature within 5 feet that you touch"),
                    ("Cost", "1 to 10 ki points"),
                    ("Save", "Constitution"),
                )
            ),
            Table(
                ("Failed save", "Successful save"),
                (("2d10 Necrotic damage per ki point spent", "Half as much damage"),),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Your touch can channel the energy of death into a creature. As an action, you touch one creature within 5 feet of you, and you expend 1 to 10 ki points. The target must make a Constitution saving throw, and it takes 2d10 necrotic damage per ki point spent on a failed save, or half as much damage on a successful one."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


@attr.dataclass
class MonkLongDeathLevel3(class_builder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(TouchOfDeath())


@attr.dataclass
class MonkLongDeathLevel6(class_builder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(HourOfReaping())


@attr.dataclass
class MonkLongDeathLevel11(class_builder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(MasteryOfDeath())


@attr.dataclass
class MonkLongDeathLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(TouchOfTheLongDeath())


class MonkLongDeathCustomStarterClassArgs(MonkCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
        monk_level: int,
        unarmed_strike: Ability,
    ):
        super().__init__(
            subclass=MonkSubclass2014.LONG_DEATH.value,
            skills=skills,
            monk_level=monk_level,
            unarmed_strike=unarmed_strike,
        )


class MonkLongDeathMulticlassBuilder(MonkMulticlassBuilder):

    def __init__(
        self,
        monk_level_features: class_builder.BaseClassLevelFeatures,
        monk_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            monk_level_features=monk_level_features,
            monk_level=monk_level,
            subclass=MonkSubclass2014.LONG_DEATH.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=MonkSubclass2014.LONG_DEATH,
    character_class=CharacterClass.MONK,
    args_class=MonkLongDeathCustomStarterClassArgs,
    levels={
        3: MonkLongDeathLevel3,
        6: MonkLongDeathLevel6,
        11: MonkLongDeathLevel11,
        17: MonkLongDeathLevel17,
    },
)
