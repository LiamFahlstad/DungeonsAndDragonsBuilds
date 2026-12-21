from engine.features.feature import (
    Feature,
    FeatureUses,
    FeatureActivation,
    ActionType,
    RegainedOn,
    FeatureTarget,
    FeatureDuration,
    TimeUnit,
    FeatureTrigger,
)
from engine.features.improvements import (
    DamageResistance,
    GrantSense,
    HitPointsPerLevelBonus,
)
from rules.conditions import Condition
from rules.creatures import CreatureSize, Sense
from rules.damage import DamageType
from combat_effects.modifiers import D20Mode, D20Test, Modifier, RollMode
from engine.ledger.ledger_writer import LedgerWriter
from rules.numbers import PROFICIENCY_BONUS_GAINED_AT, MAX_PROFICIENCY_BONUS
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts
from combat_effects.combat_effect import CombatEffect
from rules.sourcebooks import Sourcebook
from engine.character.grants import Grants
from content.species.species_builder import SpeciesBuilder

SPEED = 30  # Given by your species
SIZE = CreatureSize.MEDIUM  # Given by your species


class Darkvision(Feature):
    def __init__(self):
        super().__init__(
            name="Darkvision", origin="Dwarf Trait", trigger=FeatureTrigger.PASSIVE
        )
        self._sense = GrantSense(Sense.DARKVISION, 120)

    def apply(self, ledger_writer: LedgerWriter):
        self._sense.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Darkvision", "120 feet"),))]

    def get_description(self, character: CharacterView) -> str:
        return "You have Darkvision with a range of 120 feet."


class DwarvenResilience(Feature):
    def __init__(self):
        super().__init__(
            name="Dwarven Resilience", origin="Dwarf Trait", usage_tags=["buff"]
        )
        self._resistance = DamageResistance(DamageType.POISON)

    def apply(self, ledger_writer: LedgerWriter):
        self._resistance.apply(ledger_writer)

    def combat_modifiers(self, character: CharacterView | None) -> tuple[Modifier, ...]:
        # "Advantage on saving throws you make to avoid or end the Poisoned
        # condition." Its Resistance is on the sheet.
        return (
            D20Mode(
                (D20Test.SAVING_THROW,),
                RollMode.ADVANTAGE,
                against_conditions=(Condition.POISONED,),
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Resistance", "Poison damage"),
                    (
                        "Advantage",
                        "On saving throws to avoid or end the Poisoned condition",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "You have Resistance to Poison damage. You also have Advantage on saving throws you make to avoid or end the Poisoned condition."

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Its Resistance and Advantage are its owner's own.
        return []


class DwarvenToughness(Feature):
    def __init__(self):
        super().__init__(
            name="Dwarven Toughness",
            origin="Dwarf Trait",
            trigger=FeatureTrigger.PASSIVE,
            usage_tags=["heal"],
        )
        self._hp = HitPointsPerLevelBonus(1)

    def apply(self, ledger_writer: LedgerWriter):
        self._hp.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Hit Point maximum", "+1 for each level you gain"),))]

    def get_description(self, character: CharacterView) -> str:
        return "You gain an additional Hit Point for each level you gain."


class Stonecunning(Feature):
    def __init__(self):
        super().__init__(
            name="Stonecunning",
            origin="Dwarf Trait",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION,
                duration=FeatureDuration(10, TimeUnit.MINUTE),
                range="60 Feet",
            ),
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
                    ("Action", "Bonus Action"),
                    ("Effect", "Tremorsense 60 feet for 10 minutes"),
                    (
                        "Requirement",
                        "You must be on or touching stone, natural or worked",
                    ),
                    ("Uses", "Proficiency Bonus per Long Rest"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        text = (
            "As a Bonus Action, you gain Tremorsense with a range of 60 feet for 10 minutes. You must be on a stone surface or touching a stone surface to use this Tremorsense. The stone can be natural or worked.\n"
            "You can use this Bonus Action a number of times equal to your Proficiency Bonus, and you regain all expended uses when you finish a Long Rest."
        )
        return text

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def number_of_uses(self, character: CharacterView) -> int:
        return character.get_proficiency_bonus()

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # A sense (Tremorsense): nothing to put on a creature.
        return []


class DwarfSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
    ):
        super().__init__(
            name="Dwarf",
            source=Sourcebook.PLAYERS_HANDBOOK,
        )

    def _grant(self, data: Grants) -> None:
        data.base_speed = SPEED  # Given by your species
        data.size = SIZE  # Given by your species

        data.add_feature(Darkvision())
        data.add_feature(DwarvenResilience())
        data.add_feature(DwarvenToughness())
        data.add_feature(Stonecunning())
