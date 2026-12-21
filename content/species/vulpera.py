from rules.creatures import CreatureSize, Sense
from rules.damage import DamageType
from rules.dice import Dice
from combat_effects.combat_effect import CombatEffect
from combat_effects.modifiers import Movement
from combat_effects.triggers import CombatTrigger, TriggerEvent
from engine.features.feature import Feature, FeatureTrigger
from engine.features.improvements import DamageResistance, GrantSense
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts
from rules.sourcebooks import Sourcebook
from content.species.species_builder import SpeciesBuilder, SpeciesGrants

SPEED = 30  # Given by your species
SIZE = CreatureSize.SMALL  # Given by your species


class Darkvision(Feature):
    def __init__(self):
        super().__init__(
            name="Darkvision", origin="Vulpera Trait", trigger=FeatureTrigger.PASSIVE
        )
        self._sense = GrantSense(Sense.DARKVISION, 60)

    def apply(self, ledger_writer: LedgerWriter):
        self._sense.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Darkvision", "60 feet"),))]

    def get_description(self, character: CharacterView) -> str:
        return "You have Darkvision with a range of 60 feet."


class FireResistance(Feature):
    def __init__(self):
        super().__init__(
            name="Fire Resistance",
            origin="Vulpera Trait",
            trigger=FeatureTrigger.PASSIVE,
            usage_tags=["buff"],
        )
        self._resistance = DamageResistance(DamageType.FIRE)

    def apply(self, ledger_writer: LedgerWriter):
        self._resistance.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Resistance", "Fire damage"),))]

    def get_description(self, character: CharacterView) -> str:
        return "You have Resistance to Fire damage."


class NoseForTrouble(Feature):
    def __init__(self):
        super().__init__(
            name="Nose for Trouble",
            origin="Vulpera Trait",
            trigger=FeatureTrigger.PASSIVE,
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Trigger",
                        "The first time you take damage after you roll Initiative",
                    ),
                    (
                        "Effect",
                        f"Reduce that damage by your level (now {character.character_level}), to a minimum of 0",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "The first time you take damage after you roll Initiative, you reduce the damage you take by your level (to a minimum of 0 damage)."

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Taken off damage as it's about to be dealt. The fight doesn't count
        # which damage is the first since Initiative, so that's asked.
        return [
            CombatEffect(
                targets_self=True,
                trigger=CombatTrigger(
                    TriggerEvent.WOULD_TAKE_DAMAGE,
                    optional=False,
                    when="it's the first damage you take since you rolled Initiative",
                ),
                damage_reduction=Dice(bonus=character.character_level),
            )
        ]


class VulperaNimbleness(Feature):
    def __init__(self):
        super().__init__(
            name="Vulpera Nimbleness",
            origin="Vulpera Trait",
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


class VulperaSpeciesBuilder(SpeciesBuilder):
    def __init__(self):
        super().__init__(
            name="Vulpera",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = SPEED  # Given by your species
        data.size = SIZE  # Given by your species

        data.add_feature(Darkvision())
        data.add_feature(FireResistance())
        data.add_feature(NoseForTrouble())
        data.add_feature(VulperaNimbleness())
