from rules.creatures import CreatureSize, Sense
from rules.damage import DamageType
from rules.abilities import Ability
from engine.features.feature import (
    ActionType,
    Feature,
    FeatureActivation,
    FeatureTarget,
    FeatureUses,
    RegainedOn,
    FeatureDuration,
    TimeUnit,
    FeatureTrigger,
)
from engine.features.improvements import DamageResistance, GrantSense
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Option, Paragraph, dc_formula
from rules.numbers import save_dc
from rules.sourcebooks import Sourcebook
from content.species.species_builder import SpeciesBuilder, SpeciesGrants
from content.spells import spell_classes as Spells

SPEED = 30  # Given by your species
SIZE = CreatureSize.MEDIUM  # Given by your species


class CelestialResistance(Feature):
    def __init__(self):
        super().__init__(
            name="Celestial Resistance",
            origin="Aasimar Trait",
            trigger=FeatureTrigger.PASSIVE,
            usage_tags=["buff"],
        )
        self._resistances = [
            DamageResistance(DamageType.NECROTIC),
            DamageResistance(DamageType.RADIANT),
        ]

    def apply(self, ledger_writer: LedgerWriter):
        for resistance in self._resistances:
            resistance.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Resistance", "Necrotic and Radiant damage"),))]

    def get_description(self, character: CharacterView) -> str:
        return "You have Resistance to Necrotic damage and Radiant damage."


class Darkvision(Feature):
    def __init__(self):
        super().__init__(
            name="Darkvision", origin="Aasimar Trait", trigger=FeatureTrigger.PASSIVE
        )
        self._sense = GrantSense(Sense.DARKVISION, 60)

    def apply(self, ledger_writer: LedgerWriter):
        self._sense.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Darkvision", "60 feet"),))]

    def get_description(self, character: CharacterView) -> str:
        return "You have Darkvision with a range of 60 feet."


class LightBearer(Feature):
    def __init__(self):
        super().__init__(name="Light Bearer", origin="Aasimar Trait")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Cantrip", "Light"),
                    ("Spellcasting ability", "Charisma"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return (
            "You know the Light cantrip. Charisma is your spellcasting ability for it."
        )


class HealingHands(Feature):
    def __init__(self):
        super().__init__(
            name="Healing Hands",
            origin="Aasimar Trait",
            activation=FeatureActivation(action_type=ActionType.ACTION, range="Touch"),
            usage_tags=["heal"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-Long-Rest box is in the panel below.
        return [
            Facts(
                (
                    ("Action", "Magic action"),
                    ("Target", "A creature you touch"),
                    (
                        "Heal",
                        "Roll Proficiency Bonus d4s; it regains that many Hit Points",
                    ),
                    ("Limit", "Once per Long Rest"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "As a Magic action, you touch a creature and roll a number of d4s equal to your Proficiency Bonus. The creature regains a number of Hit Points equal to the total rolled. Once you use this trait, you can't use it again until you finish a Long Rest."

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY


class CelestialRevelation(Feature):
    def __init__(self):
        super().__init__(
            name="Celestial Revelation",
            origin="Aasimar Trait",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION,
                duration=FeatureDuration(1, TimeUnit.MINUTE),
            ),
            usage_tags=["damage", "buff", "control", "utility"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-Long-Rest box is in the panel below.
        return [
            Paragraph(
                "From character level 3, transform to reveal your celestial nature."
            ),
            Facts(
                (
                    ("Action", "Bonus Action"),
                    ("Duration", "1 minute, or until you end it (no action required)"),
                    (
                        "Extra damage",
                        "Once on each of your turns, + Proficiency Bonus damage to one target you damage with an attack or a spell: Necrotic for Necrotic Shroud, Radiant for the others",
                    ),
                )
            ),
            Option(
                "Transformations (choose one each time)",
                (
                    Facts(
                        (
                            (
                                "Heavenly Wings",
                                "Spectral wings give you a Fly Speed equal to your Speed",
                            ),
                            (
                                "Inner Radiance",
                                "You shed Bright Light in a 10-foot radius and Dim Light for 10 feet more. At the end of each of your turns, each creature within 10 feet of you takes Radiant damage equal to your Proficiency Bonus.",
                            ),
                            (
                                "Necrotic Shroud",
                                f"Creatures other than your allies within 10 feet of you make a Charisma save ({dc_formula(Ability.CHARISMA)}). Failed: Frightened until the end of your next turn.",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        text = (
            "Celestial Revelation. When you reach character level 3, you can transform as a Bonus Action using one of the options below (choose the option each time you transform). The transformation lasts for 1 minute or until you end it (no action required). Once you transform, you can’t do so again until you finish a Long Rest.\n"
            "Once on each of your turns before the transformation ends, you can deal extra damage to one target when you deal damage to it with an attack or a spell. The extra damage equals your Proficiency Bonus, and the extra damage’s type is either Necrotic for Necrotic Shroud or Radiant for Heavenly Wings and Inner Radiance.\n"
            "Here are the transformation options:\n"
            "    * Heavenly Wings. Two spectral wings sprout from your back temporarily. Until the transformation ends, you have a Fly Speed equal to your Speed.\n"
            "    * Inner Radiance. Searing light temporarily radiates from your eyes and mouth. For the duration, you shed Bright Light in a 10-foot radius and Dim Light for an additional 10 feet, and at the end of each of your turns, each creature within 10 feet of you takes Radiant damage equal to your Proficiency Bonus.\n"
            "    * Necrotic Shroud. Your eyes briefly become pools of darkness, and flightless wings sprout from your back temporarily. Creatures other than your allies within 10 feet of you must succeed on a Charisma saving throw (DC 8 plus your Charisma modifier and Proficiency Bonus) or have the Frightened condition until the end of your next turn.\n"
        )
        return text

    def calculate_dc(self, character: CharacterView) -> int:
        charisma_modifier = character.get_charisma_modifier()
        proficiency_bonus = character.get_proficiency_bonus()
        return save_dc(charisma_modifier, proficiency_bonus)


class AasimarSpeciesBuilder(SpeciesBuilder):
    def __init__(self):
        super().__init__(
            name="Aasimar",
            source=Sourcebook.PLAYERS_HANDBOOK,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = SPEED  # Given by your species
        data.size = SIZE  # Given by your species

        data.add_feature(Darkvision())
        data.add_feature(CelestialResistance())
        data.add_feature(LightBearer())
        data.add_cantrip(Spells.Light, Ability.CHARISMA)
        data.add_feature(HealingHands())
        if data.character_level >= 3:
            data.add_feature(CelestialRevelation())
