from rules.dice import DiceRollCondition
from rules.abilities import Skill
from engine.features.feature import (
    Feature,
    FeatureActivation,
    ActionType,
    FeatureTarget,
    FeatureTrigger,
)
from engine.features.improvements import (
    InitiativeRollCondition,
    SkillProficiency,
    SkillExpertise,
    SpeedBonus,
)
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.rogue.rogue import (
    RogueMulticlassBuilder,
    RogueCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import RogueSubclass2014, CharacterClass
from engine.spells.spell_list import SpellPick


class Skirmisher(Feature):
    def __init__(self):
        super().__init__(
            name="Skirmisher",
            origin="Scout Rogue Level 3",
            activation=FeatureActivation(
                action_type=ActionType.REACTION, range="5 Feet"
            ),
            usage_tags=["utility"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("You're difficult to pin down during a fight."),
            Facts(
                (
                    ("Action", "Reaction"),
                    ("Trigger", "An enemy ends its turn within 5 feet of you"),
                    (
                        "Effect",
                        "Move up to half your Speed without provoking Opportunity Attacks",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Starting at 3rd level, you are difficult to pin down during a fight. You can move up to half your speed as a reaction when an enemy ends its turn within 5 feet of you. This movement doesn't provoke opportunity attacks."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class Survivalist(Feature):
    def __init__(self):
        super().__init__(
            name="Survivalist",
            origin="Scout Rogue Level 3",
            trigger=FeatureTrigger.PASSIVE,
        )
        self._proficiency = SkillProficiency([Skill.NATURE, Skill.SURVIVAL])
        self._expertise = SkillExpertise([Skill.NATURE, Skill.SURVIVAL])

    def apply(self, ledger_writer: LedgerWriter):
        self._proficiency.apply(ledger_writer)
        self._expertise.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Skill proficiency",
                        "Nature and Survival, if you don't already have it",
                    ),
                    (
                        "Expertise",
                        "Double your Proficiency Bonus for ability checks using either",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "When you choose this archetype at 3rd level, you gain proficiency in the Nature and Survival skills if you don't already have it. Your proficiency bonus is doubled for any ability check you make that uses either of those proficiencies."
        return description


class SuperiorMobility(Feature):
    def __init__(self):
        super().__init__(
            name="Superior Mobility",
            origin="Scout Rogue Level 9",
            usage_tags=["utility"],
        )
        self._speed = SpeedBonus(10)

    def apply(self, ledger_writer: LedgerWriter):
        self._speed.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Walking speed", "+10 feet"),
                    (
                        "Climb and Swim",
                        "The increase also applies to these speeds, if you have them",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "At 9th level, your walking speed increases by 10 feet. If you have a climbing or swimming speed, this increase applies to that speed as well."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class AmbushMaster(Feature):
    def __init__(self):
        super().__init__(
            name="Ambush Master",
            origin="Scout Rogue Level 13",
            activation=FeatureActivation(duration="Until Start of Your Next Turn"),
            usage_tags=["buff"],
        )

    def apply(self, ledger_writer: LedgerWriter):
        # "You have advantage on initiative rolls."
        InitiativeRollCondition(DiceRollCondition.ADVANTAGE).apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("You excel at leading ambushes and acting first in a fight."),
            Facts(
                (
                    ("Advantage", "On Initiative rolls"),
                    (
                        "Marked",
                        "The first creature you hit in the first round of combat",
                    ),
                    (
                        "Effect",
                        "Attack rolls against it, yours and others', have Advantage until the start of your next turn",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Starting at 13th level, you excel at leading ambushes and acting first in a fight.\n"
            "\n"
            "You have advantage on initiative rolls. In addition, the first creature you hit during the first round of a combat becomes easier for you and others to strike; attack rolls against that target have advantage until the start of your next turn."
        )
        return description


class SuddenStrike(Feature):
    def __init__(self):
        super().__init__(
            name="Sudden Strike",
            origin="Scout Rogue Level 17",
            activation=FeatureActivation(action_type=ActionType.BONUS_ACTION),
            usage_tags=["damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Strike with deadly speed."),
            Facts(
                (
                    ("Action", "Bonus Action"),
                    ("Trigger", "You take the Attack action on your turn"),
                    ("Effect", "Make one additional attack"),
                    (
                        "Sneak Attack",
                        "It can apply even if you already used it this turn, but not against the same target more than once a turn",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Starting at 17th level, you can strike with deadly speed. If you take the Attack action on your turn, you can make one additional attack as a bonus action. This attack can benefit from your Sneak Attack even if you have already used it this turn, but you can't use your Sneak Attack against the same target more than once in a turn."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


@attr.dataclass
class RogueScoutLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(Skirmisher())
        data.add_feature(Survivalist())


@attr.dataclass
class RogueScoutLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SuperiorMobility())


@attr.dataclass
class RogueScoutLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(AmbushMaster())


@attr.dataclass
class RogueScoutLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SuddenStrike())


class RogueScoutCustomStarterClassArgs(RogueCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=RogueSubclass2014.SCOUT.value,
            skills=skills,
        )


class RogueScoutMulticlassBuilder(RogueMulticlassBuilder):

    def __init__(
        self,
        rogue_level_features: class_builder.BaseClassLevelFeatures,
        rogue_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            rogue_level_features=rogue_level_features,
            rogue_level=rogue_level,
            subclass=RogueSubclass2014.SCOUT.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=RogueSubclass2014.SCOUT,
    character_class=CharacterClass.ROGUE,
    args_class=RogueScoutCustomStarterClassArgs,
    levels={
        3: RogueScoutLevel3,
        9: RogueScoutLevel9,
        13: RogueScoutLevel13,
        17: RogueScoutLevel17,
    },
)
