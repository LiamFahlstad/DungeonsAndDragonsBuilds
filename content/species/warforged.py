from rules.creatures import CreatureSize
from rules.damage import DamageType
from rules.abilities import Skill
from engine.features.feature import Feature, FeatureTrigger
from engine.features.improvements import (
    ArmorClassBonus,
    DamageResistance,
    SkillProficiencyChoice,
)
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts
from combat_effects.gates import CreatureType
from engine.character.grants import Grants
from rules.sourcebooks import Sourcebook
from content.species.species_builder import SpeciesBuilder

SPEED = 30  # Given by your species
SIZE = CreatureSize.MEDIUM  # Given by your species


class ConstructResilience(Feature):
    # "Warforged Traits: Creature Type: Construct" in species.txt (combat/fight/gates.py reads it; DI-163).
    creature_type = CreatureType.CONSTRUCT

    def __init__(self):
        super().__init__(
            name="Construct Resilience",
            origin="Warforged Trait",
            trigger=FeatureTrigger.PASSIVE,
            usage_tags=["buff"],
        )
        self._resistance = DamageResistance(DamageType.POISON)

    def apply(self, ledger_writer: LedgerWriter):
        self._resistance.apply(ledger_writer)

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
        return "You have Resistance to Poison damage. You also have Advantage on saving throws to avoid or end the Poisoned condition."


class SentrysRest(Feature):
    def __init__(self):
        super().__init__(name="Sentry's Rest", origin="Warforged Trait")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Sleep",
                        "You don't need to sleep, and magic can't put you to sleep",
                    ),
                    (
                        "Long Rest",
                        "Finish one in 6 hours in an inactive, motionless state; you appear inert but stay conscious",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "You don’t need to sleep, and magic can’t put you to sleep. You can finish a Long Rest in 6 hours if you spend those hours in an inactive, motionless state. During this time, you appear inert but remain conscious."


class Tireless(Feature):
    def __init__(self):
        super().__init__(name="Tireless", origin="Warforged Trait", usage_tags=["buff"])

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Exhaustion",
                        "You don't gain Exhaustion levels from dehydration, malnutrition or suffocation",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "You don’t gain Exhaustion levels from dehydration, malnutrition, or suffocation."


class IntegratedProtection(Feature):
    def __init__(self):
        super().__init__(
            name="Integrated Protection",
            origin="Warforged Trait",
            trigger=FeatureTrigger.PASSIVE,
            usage_tags=["buff"],
        )
        self._bonus = ArmorClassBonus(1)

    def apply(self, ledger_writer: LedgerWriter):
        self._bonus.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Armor Class", "+1"),))]

    def get_description(self, character: CharacterView) -> str:
        return "Your Armor Class increases by 1."


class SpecializedDesign(Feature):
    def __init__(self, skill: Skill):
        self.skill = skill
        super().__init__(
            name="Specialized Design",
            origin="Warforged Trait",
            trigger=FeatureTrigger.PASSIVE,
        )
        self._choice = SkillProficiencyChoice(
            [skill], list(Skill), count=1, error_prefix="SpecializedDesign"
        )

    def apply(self, ledger_writer: LedgerWriter):
        self._choice.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Skill proficiency", self.skill.value),))]

    def get_description(self, character: CharacterView) -> str:
        return f"You gain proficiency in the {self.skill.value} skill."


class WarforgedSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
        skill: Skill,
    ):
        super().__init__(
            name="WarForged",
            source=Sourcebook.HEROES_OF_EBERRON,
        )
        self.skill = skill

    def _grant(self, data: Grants) -> None:
        data.base_speed = SPEED  # Given by your species
        data.size = SIZE  # Given by your species

        data.add_feature(ConstructResilience())
        data.add_feature(SentrysRest())
        data.add_feature(Tireless())
        data.add_feature(IntegratedProtection())
        data.add_feature(SpecializedDesign(self.skill))
