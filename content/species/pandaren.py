from rules.creatures import CreatureSize, Sense
from engine.features.feature import Feature, FeatureTrigger
from engine.features.improvements import GrantSense
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts
from rules.sourcebooks import Sourcebook
from content.species.species_builder import SpeciesBuilder, SpeciesGrants

SPEED = 30  # Given by your species
SIZE = CreatureSize.MEDIUM  # Given by your species


class Bouncy(Feature):
    # Only falling damage, which the ledger's Bludgeoning resistance can't
    # tell apart, so it is on the card only.
    def __init__(self):
        super().__init__(
            name="Bouncy",
            origin="Pandaren Trait",
            trigger=FeatureTrigger.PASSIVE,
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Resistance", "Bludgeoning damage from falling"),))]

    def get_description(self, character: CharacterView) -> str:
        return "You have Resistance to Bludgeoning damage from falling."


class Darkvision(Feature):
    def __init__(self):
        super().__init__(
            name="Darkvision", origin="Pandaren Trait", trigger=FeatureTrigger.PASSIVE
        )
        self._sense = GrantSense(Sense.DARKVISION, 60)

    def apply(self, ledger_writer: LedgerWriter):
        self._sense.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Darkvision", "60 feet"),))]

    def get_description(self, character: CharacterView) -> str:
        return "You have Darkvision with a range of 60 feet."


class InnerPeace(Feature):
    untriggered = "Hit Point Dice are spent on a Short Rest, outside the fight: the rest window asks for what they heal."

    def __init__(self):
        super().__init__(
            name="Inner Peace",
            origin="Pandaren Trait",
            trigger=FeatureTrigger.PASSIVE,
            usage_tags=["heal"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Trigger", "You spend Hit Point Dice after a Short Rest"),
                    ("Effect", "Regain 1 extra Hit Point per Hit Point Die spent"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "When you spend Hit Point Dice to regain Hit Points after a Short Rest, you regain 1 additional Hit Point per Hit Point Die you expend."


class QuakingPalm(Feature):
    untriggered = "No modifier stops one creature's Opportunity Attacks against another (Disengage's badge stops every creature's): the GM skips that creature's Opportunity Attack."

    def __init__(self):
        super().__init__(
            name="Quaking Palm",
            origin="Pandaren Trait",
            trigger=FeatureTrigger.PASSIVE,
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Trigger", "You hit a creature with a melee attack on your turn"),
                    (
                        "Effect",
                        "Your movement doesn't provoke Opportunity Attacks from that creature until the end of your turn",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "When you hit a creature with a melee attack on your turn, your movement doesn't provoke Opportunity Attacks from that creature until the end of your turn."


class PandarenSpeciesBuilder(SpeciesBuilder):
    def __init__(self):
        super().__init__(
            name="Pandaren",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = SPEED  # Given by your species
        data.size = SIZE  # Given by your species

        data.add_feature(Bouncy())
        data.add_feature(Darkvision())
        data.add_feature(InnerPeace())
        data.add_feature(QuakingPalm())
