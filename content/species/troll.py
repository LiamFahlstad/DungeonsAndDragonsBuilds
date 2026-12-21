from rules.creatures import CreatureSize, Sense
from combat_effects.combat_effect import CombatEffect
from combat_effects.modifiers import D20Mode, D20Test, Modifier, RollMode
from engine.features.feature import Feature, FeatureTrigger
from engine.features.improvements import GrantSense
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts
from enum import Enum
from rules.sourcebooks import Sourcebook
from content.species.species_builder import SpeciesBuilder, SpeciesGrants

SPEED = 30  # Given by your species
SIZE = CreatureSize.MEDIUM  # Given by your species


class BloodiedFrenzy(Feature):
    def __init__(self):
        super().__init__(
            name="Bloodied Frenzy",
            origin="Troll Trait",
            trigger=FeatureTrigger.PASSIVE,
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("While Bloodied", "Advantage on attack rolls"),))]

    def get_description(self, character: CharacterView) -> str:
        return "While Bloodied, you have Advantage on attack rolls."

    def combat_modifiers(self, character: CharacterView | None) -> tuple[Modifier, ...]:
        # "While Bloodied, you have Advantage on attack rolls." The GM is
        # asked whether you're Bloodied.
        return (
            D20Mode((D20Test.ATTACK_ROLL,), RollMode.ADVANTAGE, when="you're Bloodied"),
        )

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Its Advantage is its owner's own (combat_modifiers).
        return []


class Darkvision(Feature):
    def __init__(self):
        super().__init__(
            name="Darkvision", origin="Troll Trait", trigger=FeatureTrigger.PASSIVE
        )
        self._sense = GrantSense(Sense.DARKVISION, 60)

    def apply(self, ledger_writer: LedgerWriter):
        self._sense.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Darkvision", "60 feet"),))]

    def get_description(self, character: CharacterView) -> str:
        return "You have Darkvision with a range of 60 feet."


class TrollHealing(Feature):
    untriggered = "Hit Point Dice are spent on a Short Rest, outside the fight: the rest window asks for what they heal."

    def __init__(self):
        super().__init__(
            name="Troll Healing",
            origin="Troll Trait",
            trigger=FeatureTrigger.PASSIVE,
            usage_tags=["heal"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Trigger", "You expend Hit Point Dice after a Short Rest"),
                    (
                        "Effect",
                        "Regain the maximum roll of the dice + your Constitution modifier, instead of rolling",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "When you expend Hit Point Dice to regain Hit Points after a Short Rest, you regain Hit Points equal to the maximum roll of the dice plus your Constitution modifier."


class AmaniTroll(Feature):
    """Troll Lineage: Amani Troll."""

    untriggered = "Heroic Inspiration and Hit Point Dice aren't tracked in the fight."

    def __init__(self):
        super().__init__(
            name="Troll Lineage (Amani Troll)",
            origin="Troll Trait",
            trigger=FeatureTrigger.PASSIVE,
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Trigger", "You spend Heroic Inspiration"),
                    ("Effect", "Regain 1 expended Hit Point Die"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "Whenever you spend Heroic Inspiration, you regain 1 expended Hit Point Die."


class DarkspearTroll(Feature):
    """Troll Lineage: Darkspear Troll."""

    untriggered = "Taking the Dash action isn't an event a row can come with, and the battle map's Difficult Terrain doesn't say what it's made of (ice, rubble, snow or undergrowth): the GM counts the movement."

    def __init__(self):
        super().__init__(
            name="Troll Lineage (Darkspear Troll)",
            origin="Troll Trait",
            trigger=FeatureTrigger.PASSIVE,
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Trigger", "You take the Dash action"),
                    (
                        "Effect",
                        "Until the end of your turn, Difficult Terrain of ice, rubble, snow, or undergrowth doesn't cost you extra movement",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "When you take the Dash action, Difficult Terrain composed of ice, rubble, snow, or undergrowth doesn't cost you extra movement until the end of your turn."


class ZandalariTroll(Feature):
    """Troll Lineage: Zandalari Troll."""

    untriggered = "A d20 showing 1 isn't an event a row can come with, and Heroic Inspiration isn't tracked in the fight."

    def __init__(self):
        super().__init__(
            name="Troll Lineage (Zandalari Troll)",
            origin="Troll Trait",
            trigger=FeatureTrigger.PASSIVE,
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Trigger", "You roll a 1 on the d20 for a D20 Test"),
                    (
                        "Effect",
                        "Gain Heroic Inspiration at the end of the current turn",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "If you roll a 1 on the d20 for a D20 Test, you gain Heroic Inspiration at the end of the current turn."


class TrollLineage(str, Enum):
    AMANI_TROLL = "Amani Troll"
    DARKSPEAR_TROLL = "Darkspear Troll"
    ZANDALARI_TROLL = "Zandalari Troll"


class TrollSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
        troll_lineage: TrollLineage,
    ):
        self.troll_lineage = troll_lineage
        super().__init__(
            name="Troll",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = SPEED  # Given by your species
        data.size = SIZE  # Given by your species

        data.add_feature(BloodiedFrenzy())
        data.add_feature(Darkvision())
        data.add_feature(TrollHealing())
        data.add_feature(self._lineage_feature())

    def _lineage_feature(self) -> Feature:
        if self.troll_lineage == TrollLineage.AMANI_TROLL:
            return AmaniTroll()
        if self.troll_lineage == TrollLineage.DARKSPEAR_TROLL:
            return DarkspearTroll()
        if self.troll_lineage == TrollLineage.ZANDALARI_TROLL:
            return ZandalariTroll()
        raise ValueError(f"Invalid troll lineage: {self.troll_lineage}")
