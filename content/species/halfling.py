from rules.conditions import Condition
from rules.creatures import CreatureSize
from engine.features.feature import Feature, FeatureTrigger
from engine.character.view import CharacterView
from combat_effects.modifiers import D20Mode, D20Test, Modifier, Movement, RollMode
from engine.features.feature_text import Block, Facts
from rules.sourcebooks import Sourcebook
from engine.character.grants import Grants
from content.species.species_builder import SpeciesBuilder

SPEED = 30  # Given by your species
SIZE = CreatureSize.SMALL  # Given by your species


class Brave(Feature):
    def __init__(self):
        super().__init__(
            name="Brave",
            origin="Halfling Trait",
            trigger=FeatureTrigger.PASSIVE,
            usage_tags=["buff"],
        )

    def combat_modifiers(self, character: CharacterView | None) -> tuple[Modifier, ...]:
        # "Advantage on saving throws you make to avoid or end the Frightened
        # condition."
        return (
            D20Mode(
                (D20Test.SAVING_THROW,),
                RollMode.ADVANTAGE,
                against_conditions=(Condition.FRIGHTENED,),
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Advantage",
                        "On saving throws to avoid or end the Frightened condition",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "You have Advantage on saving throws you make to avoid or end the Frightened condition."


class HalflingNimbleness(Feature):
    def __init__(self):
        super().__init__(
            name="Halfling Nimbleness",
            origin="Halfling Trait",
            trigger=FeatureTrigger.PASSIVE,
        )

    def movement(self, character: CharacterView) -> Movement:
        return Movement(past_larger=True)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Movement",
                        "Move through the space of any creature that is a size larger than you",
                    ),
                    ("Limit", "You can't stop in the same space"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "You can move through the space of any creature that is a size larger than you, but you can't stop in the same space."


class Luck(Feature):
    untriggered = "Rerolling a 1 on the d20 is done at the table: the rolls made here don't reroll it."

    def __init__(self):
        super().__init__(
            name="Luck",
            origin="Halfling Trait",
            trigger=FeatureTrigger.PASSIVE,
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Trigger", "You roll a 1 on the d20 of a D20 Test"),
                    ("Effect", "Reroll the die; you must use the new roll"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        text = "When you roll a 1 on the d20 of a D20 Test, you can reroll the die, and you must use the new roll."
        return text


class NaturallyStealthy(Feature):
    def __init__(self):
        super().__init__(
            name="Naturally Stealthy",
            origin="Halfling Trait",
            trigger=FeatureTrigger.PASSIVE,
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Hide action",
                        "You can take it even when obscured only by a creature at least one size larger than you",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        text = "You can take the Hide action even when you are obscured only by a creature that is at least one size larger than you."
        return text


class HalflingSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
    ):
        super().__init__(
            name="Halfling",
            source=Sourcebook.PLAYERS_HANDBOOK,
        )

    def _grant(self, data: Grants) -> None:
        data.base_speed = SPEED  # Given by your species
        data.size = SIZE  # Given by your species

        data.add_feature(Brave())
        data.add_feature(Luck())
        data.add_feature(HalflingNimbleness())
        data.add_feature(NaturallyStealthy())
