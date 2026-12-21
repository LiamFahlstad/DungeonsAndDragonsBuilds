import attr
from rules.creatures import CreatureSize, Sense
from combat_effects.combat_effect import CombatCondition, CombatEffect
from combat_effects.gates import CreatureType
from combat_effects.modifiers import Movement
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
from engine.features.improvements import GrantSense
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph
from engine.items.unarmed_strike_effects import (
    SHOVE_PRONE,
    SHOVE_PUSH,
    unarmed_strike_rows,
)
from rules.sourcebooks import Sourcebook
from content.species.species_builder import SpeciesBuilder, SpeciesGrants

SPEED = 30  # Given by your species
SIZE = CreatureSize.MEDIUM  # Given by your species
# Draconic Flight: "When you reach character level 5".
DRACONIC_FLIGHT_LEVEL = 5


class Darkvision(Feature):
    def __init__(self):
        super().__init__(
            name="Darkvision", origin="Dracthyr Trait", trigger=FeatureTrigger.PASSIVE
        )
        self._sense = GrantSense(Sense.DARKVISION, 60)

    def apply(self, ledger_writer: LedgerWriter):
        self._sense.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Darkvision", "60 feet"),))]

    def get_description(self, character: CharacterView) -> str:
        return "You have Darkvision with a range of 60 feet."


class GlidingWings(Feature):
    def __init__(self):
        super().__init__(
            name="Gliding Wings",
            origin="Dracthyr Trait",
            usage_tags=["buff", "utility"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Requirement",
                        "You're in your natural form and don't have the Incapacitated condition",
                    ),
                    (
                        "Falling damage",
                        "Subtract up to 100 feet from the distance fallen",
                    ),
                    (
                        "Glide",
                        "Move up to 2 feet horizontally for every 1 foot you descend",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "While you're in your natural form and don't have the Incapacitated condition, when you fall, you subtract up to 100 feet from the distance fallen when calculating the fall's damage, and you can move up to 2 feet horizontally for every 1 foot you descend."

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # It lessens its owner's own falling damage, which is dealt by hand.
        return []


class NaturalWeaponry(Feature):
    def __init__(self):
        super().__init__(
            name="Natural Weaponry",
            origin="Dracthyr Trait",
            activation=FeatureActivation(action_type=ActionType.BONUS_ACTION),
            usage_tags=["control"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Action", "Bonus Action"),
                    (
                        "Effect",
                        "An Unarmed Strike with your wings or tail to Shove a creature",
                    ),
                    ("Requirement", "You're in your natural form"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "While you're in your natural form, your wings and tail are powerful weapons. As a Bonus Action, you can use your wings or tail to make an Unarmed Strike to Shove a creature."

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.CREATURE

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # The Unarmed Strike's Shove (unarmed_strike_effects.py), push or
        # Prone, as this feature's Bonus Action.
        dc = character.unarmed_strike_dc()
        if dc is None:  # a sheet without an Unarmed Strike has no Shove
            return []
        names = {
            SHOVE_PUSH: "Natural Weaponry: Shove (push)",
            SHOVE_PRONE: "Natural Weaponry: Shove (Prone)",
        }
        return [
            attr.evolve(row, name=names[row.name], spends_use=True)
            for row in unarmed_strike_rows(dc)
            if row.name in names
        ]


class Visage(Feature):
    # "Dracthyr Traits: Creature Type: Dragon" in species.txt (combat/fight/gates.py reads it; DI-163).
    creature_type = CreatureType.DRAGON

    def __init__(self):
        super().__init__(
            name="Visage",
            origin="Dracthyr Trait",
            activation=FeatureActivation(action_type=ActionType.ACTION),
            usage_tags=["utility"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Action", "Magic action"),
                    (
                        "Effect",
                        "Shape-shift into your humanoid visage, or back to your natural form",
                    ),
                    (
                        "Visage",
                        "Its coloration, height and weight, hair length and sex are chosen when you select this species",
                    ),
                    (
                        "Unchanged",
                        "Your clothing, equipment and game statistics",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "As a Magic action, you can shape-shift into a humanoid form called your visage, or back to your natural form. Your visage has a specific appearance that you choose when you select this species, including your coloration, height and weight, hair length, and sex. Changing shape with this trait doesn't change your clothing, equipment, or game statistics."

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Changing shape changes none of its owner's game statistics.
        return []


class DraconicFlight(Feature):
    def __init__(self):
        super().__init__(
            name="Draconic Flight",
            origin="Dracthyr Trait",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION,
                duration=FeatureDuration(10, TimeUnit.MINUTE),
            ),
            usage_tags=["buff", "utility"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-Long-Rest box is in the panel below.
        return [
            Paragraph(
                "From character level 5, your natural form's wings carry you short distances."
            ),
            Facts(
                (
                    ("Action", "Bonus Action: leap into the air"),
                    ("Effect", "Fly Speed equal to your Speed"),
                    ("Duration", "10 minutes"),
                    ("Limit", "Once per Long Rest"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "When you reach character level 5, you can use your natural form's wings to fly short distances. As a Bonus Action, you leap into the air and give yourself a Fly Speed equal to your Speed that lasts for 10 minutes. Once you use this trait, you can't use it again until you finish a Long Rest."

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Its own use, Bonus Action and 10 minutes (its activation); the
        # builder grants it from character level 5.
        return [
            CombatEffect(
                targets_self=True,
                conditions=(
                    CombatCondition(
                        "Draconic Flight", modifiers=(Movement(flies=True),)
                    ),
                ),
            )
        ]


class DracthyrSpeciesBuilder(SpeciesBuilder):
    def __init__(self):
        super().__init__(
            name="Dracthyr",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = SPEED  # Given by your species
        data.size = SIZE  # Given by your species

        data.add_feature(Darkvision())
        data.add_feature(GlidingWings())
        data.add_feature(NaturalWeaponry())
        data.add_feature(Visage())
        if data.character_level >= DRACONIC_FLIGHT_LEVEL:
            data.add_feature(DraconicFlight())
