from rules.dice import DiceRollCondition
from rules.abilities import Skill
from combat_effects.combat_effect import CombatEffect
from engine.features.feature import Feature, FeatureTarget
from engine.features.improvements import InitiativeRollCondition, SkillRollCondition
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.fighter.fighter import (
    FighterMulticlassBuilder,
    FighterCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import FighterSubclass, CharacterClass
from content.classes.fighter import fighter_features
from engine.spells.spell_list import SpellPick


class ImprovedCritical(Feature):
    def __init__(self):
        super().__init__(name="Improved Critical", origin="Champion Fighter Level 3")

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Attacks", "Attack rolls with weapons and Unarmed Strikes"),
                    (
                        "Critical Hit",
                        "On a 19 or 20 on the d20 (18-20 from Fighter level 15, Superior Critical)",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Your attack rolls with weapons and Unarmed Strikes can score a Critical Hit on a roll of 19 or 20 on the d20."
        return description


class RemarkableAthlete(Feature):
    def __init__(self):
        super().__init__(
            name="Remarkable Athlete",
            origin="Champion Fighter Level 3",
            usage_tags=["buff"],
        )
        self._initiative = InitiativeRollCondition(DiceRollCondition.ADVANTAGE)
        self._athletics = SkillRollCondition(
            Skill.ATHLETICS, DiceRollCondition.ADVANTAGE
        )

    def apply(self, ledger_writer: LedgerWriter) -> None:
        self._initiative.apply(ledger_writer)
        self._athletics.apply(ledger_writer)

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Advantage",
                        "On Initiative rolls and Strength (Athletics) checks",
                    ),
                    (
                        "After a Critical Hit",
                        "Immediately move up to half your Speed without provoking Opportunity Attacks",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Thanks to your athleticism, you have Advantage on Initiative rolls and Strength (Athletics) checks.\n"
            "In addition, immediately after you score a Critical Hit, you can move up to half your Speed without provoking Opportunity Attacks."
        )
        return description


class AdditionalFightingStyle(Feature):
    def __init__(self):
        super().__init__(
            name="Additional Fighting Style", origin="Champion Fighter Level 7"
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Feat", "Another Fighting Style feat of your choice"),))]

    def get_description(self, character: CharacterView) -> str:
        description = "You gain another Fighting Style feat of your choice."
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # It grants a Fighting Style feat, which is a feature of its own.
        return []


class HeroicWarrior(Feature):
    def __init__(self):
        super().__init__(
            name="Heroic Warrior",
            origin="Champion Fighter Level 10",
            usage_tags=["buff"],
        )

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("The thrill of battle drives you toward victory."),
            Facts(
                (
                    (
                        "When",
                        "During combat, you start your turn without Heroic Inspiration",
                    ),
                    ("Effect", "Give yourself Heroic Inspiration"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "The thrill of battle drives you toward victory. During combat, you can give yourself Heroic Inspiration whenever you start your turn without it."
        return description


class SuperiorCritical(Feature):
    def __init__(self):
        super().__init__(name="Superior Critical", origin="Champion Fighter Level 15")

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Critical Hit", "On a roll of 18-20 on the d20"),
                    ("Applies to", "Attack rolls with weapons and Unarmed Strikes"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Your attack rolls with weapons and Unarmed Strikes can now score a Critical Hit on a roll of 18-20 on the d20."
        return description


class Survivor(Feature):
    def __init__(self):
        super().__init__(
            name="Survivor",
            origin="Champion Fighter Level 18",
            usage_tags=["buff", "heal"],
        )

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Defy Death",
                        "Advantage on Death Saving Throws, and a roll of 18-20 counts as a 20",
                    ),
                    (
                        "Heroic Rally",
                        "At the start of each of your turns, if you're Bloodied and have at least 1 Hit Point, regain 5 + Constitution modifier Hit Points",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You attain the pinnacle of resilience in battle, giving you these benefits.\n"
            "Defy Death. You have Advantage on Death Saving Throws. Moreover, when you roll 18-20 on a Death Saving Throw, you gain the benefit of rolling a 20 on it.\n"
            "Heroic Rally. At the start of each of your turns, you regain Hit Points equal to 5 plus your Constitution modifier if you are Bloodied and have at least 1 Hit Point."
        )
        return description


@attr.dataclass
class FighterChampionLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ImprovedCritical())
        data.add_feature(RemarkableAthlete())


@attr.dataclass
class FighterChampionLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            AdditionalFightingStyle(),
            extends=fighter_features.FightingStyle,
        )


@attr.dataclass
class FighterChampionLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(HeroicWarrior())


@attr.dataclass
class FighterChampionLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            SuperiorCritical(),
            extends=ImprovedCritical,
        )


@attr.dataclass
class FighterChampionLevel18(class_builder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(Survivor())


class FighterChampionCustomStarterClassArgs(FighterCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=FighterSubclass.CHAMPION.value,
            skills=skills,
        )


class FighterChampionMulticlassBuilder(FighterMulticlassBuilder):

    def __init__(
        self,
        fighter_level_features: class_builder.BaseClassLevelFeatures,
        fighter_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            fighter_level_features=fighter_level_features,
            fighter_level=fighter_level,
            subclass=FighterSubclass.CHAMPION.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=FighterSubclass.CHAMPION,
    character_class=CharacterClass.FIGHTER,
    args_class=FighterChampionCustomStarterClassArgs,
    levels={
        3: FighterChampionLevel3,
        7: FighterChampionLevel7,
        10: FighterChampionLevel10,
        15: FighterChampionLevel15,
        18: FighterChampionLevel18,
    },
)
