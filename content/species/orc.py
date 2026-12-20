from rules.creatures import CreatureSize, Sense
from engine.features.feature import (
    Feature,
    FeatureUses,
    FeatureActivation,
    ActionType,
    RegainedOn,
    FeatureTarget,
)
from combat_effects.combat_effect import CombatEffect, CombatHitPoints
from combat_effects.standard_action_effects import take_actions
from combat_effects.standard_action import StandardAction
from combat_effects.triggers import CombatTrigger, TriggerEvent
from engine.features.improvements import GrantSense
from engine.ledger.ledger_writer import LedgerWriter
from rules.numbers import PROFICIENCY_BONUS_GAINED_AT, MAX_PROFICIENCY_BONUS
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts
from rules.dice import Dice
from rules.sourcebooks import Sourcebook
from engine.character.grants import Grants
from content.species.species_builder import SpeciesBuilder


SPEED = 30  # Given by your species
SIZE = CreatureSize.MEDIUM  # Given by your species


class Darkvision(Feature):
    def __init__(self):
        super().__init__(name="Darkvision", origin="Orc Trait")
        self._sense = GrantSense(Sense.DARKVISION, 120)

    def apply(self, ledger_writer: LedgerWriter):
        self._sense.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Darkvision", "120 feet"),))]

    def get_description(self, character: CharacterView) -> str:
        return "You have Darkvision with a range of 120 feet."


class AdrenalineRush(Feature):
    def __init__(self):
        super().__init__(
            name="Adrenaline Rush",
            origin="Orc Trait",
            activation=FeatureActivation(action_type=ActionType.BONUS_ACTION),
            usage_tags=["heal"],
            uses=FeatureUses(
                max_uses=MAX_PROFICIENCY_BONUS,
                current_formula="Current amount: equal to your proficiency bonus.",
                gained_at=PROFICIENCY_BONUS_GAINED_AT,
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Uses are in the panel below.
        return [
            Facts(
                (
                    ("Action", "Bonus Action: take the Dash action"),
                    (
                        "Effect",
                        "Gain Temporary Hit Points equal to your Proficiency Bonus",
                    ),
                    ("Uses", "Proficiency Bonus per Short or Long Rest"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        text = (
            "You can take the Dash action as a Bonus Action. When you do so, you gain a number of Temporary Hit Points equal to your Proficiency Bonus.\n"
            "You can use this trait a number of times equal to your Proficiency Bonus, and you regain all expended uses when you finish a Short or Long Rest."
        )
        return text

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.SHORT_OR_LONG_REST

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def number_of_uses(self, character: CharacterView) -> int:
        return character.get_proficiency_bonus()

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # The Dash action, as its Bonus Action (its activation).
        return [
            take_actions(
                "Adrenaline Rush: Dash",
                StandardAction.DASH,
                temp_hp=CombatHitPoints(Dice(bonus=character.get_proficiency_bonus())),
            )
        ]


class RelentlessEndurance(Feature):
    def __init__(self):
        super().__init__(
            name="Relentless Endurance",
            origin="Orc Trait",
            usage_tags=["heal"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Trigger",
                        "You're reduced to 0 Hit Points but not killed outright",
                    ),
                    ("Effect", "Drop to 1 Hit Point instead"),
                    ("Limit", "Once per Long Rest"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        text = "When you are reduced to 0 Hit Points but not killed outright, you can drop to 1 Hit Point instead. Once you use this trait, you can't do so again until you finish a Long Rest."
        return text

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Asked as damage would drop the Orc to 0, before it does; killed
        # outright (damage past 0 at least its Hit Point maximum), it isn't.
        return [
            CombatEffect(
                targets_self=True,
                trigger=CombatTrigger(TriggerEvent.DROPS_TO_ZERO),
                drops_to=1,
            )
        ]


class OrcSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
    ):
        super().__init__(
            name="Orc",
            source=Sourcebook.PLAYERS_HANDBOOK,
        )

    def _grant(self, data: Grants) -> None:
        data.base_speed = SPEED  # Given by your species
        data.size = SIZE  # Given by your species

        data.add_feature(Darkvision())
        data.add_feature(AdrenalineRush())
        data.add_feature(RelentlessEndurance())
