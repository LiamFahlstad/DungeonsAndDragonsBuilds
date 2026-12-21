from rules.abilities import Ability
from rules.conditions import Condition
from rules.creatures import CreatureSize, Sense
from rules.damage import DamageType
from rules.numbers import PROFICIENCY_BONUS_GAINED_AT, MAX_PROFICIENCY_BONUS, save_dc
from combat_effects.combat_effect import CombatEffect
from combat_effects.modifiers import D20Mode, D20Test, Modifier, RollMode
from engine.features.feature import (
    Feature,
    FeatureActivation,
    FeatureDice,
    FeatureTarget,
    FeatureUses,
    RegainedOn,
    FeatureTrigger,
)
from engine.features.feature_text import Block, Facts, Paragraph, dc_formula
from engine.features.improvements import DamageResistance, GrantSense
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from rules.sourcebooks import Sourcebook
from content.species.species_builder import SpeciesBuilder, SpeciesGrants

SPEED = 30  # Given by your species
SIZE = CreatureSize.MEDIUM  # Given by your species


class Darkvision(Feature):
    def __init__(self):
        super().__init__(
            name="Darkvision", origin="Earthen Trait", trigger=FeatureTrigger.PASSIVE
        )
        self._sense = GrantSense(Sense.DARKVISION, 120)

    def apply(self, ledger_writer: LedgerWriter):
        self._sense.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Darkvision", "120 feet"),))]

    def get_description(self, character: CharacterView) -> str:
        return "You have Darkvision with a range of 120 feet."


AZERITE_SURGE_DICE = FeatureDice(
    "Azerite Surge Damage and Healing",
    (
        (1, "1d10"),
        (5, "2d10"),
        (11, "3d10"),
        (17, "4d10"),
    ),
    None,
)


class AzeriteSurge(Feature):
    def __init__(self):
        super().__init__(
            name="Azerite Surge",
            origin="Earthen Trait",
            activation=FeatureActivation(range="15 Feet", range_shape="Cone"),
            usage_tags=["damage", "heal"],
            uses=FeatureUses(
                max_uses=MAX_PROFICIENCY_BONUS,
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: equal to your proficiency bonus.",
                gained_at=PROFICIENCY_BONUS_GAINED_AT,
            ),
            dice=AZERITE_SURGE_DICE,
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Uses and dice are in the panel below.
        return [
            Paragraph("Release a blast of Azerite energy instead of attacking."),
            Facts(
                (
                    (
                        "Action",
                        "Replaces one attack of your Attack action on your turn",
                    ),
                    ("Area", "15-foot Cone"),
                    (
                        "Healing",
                        "Each creature of your choice in the Cone regains Azerite Surge dice (see Dice below) Hit Points",
                    ),
                    (
                        "Save",
                        f"Each other creature: Dexterity, DC {dc_formula(Ability.CONSTITUTION)}",
                    ),
                    ("Failed", "Azerite Surge dice Radiant damage"),
                    ("Succeeded", "Half damage"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return (
            "When you take the Attack action on your turn, you can replace one of the attacks with a blast of Azerite energy in a 15-foot Cone. Each creature of your choice in the Cone regains 1d10 Hit Points. Each other creature in the Cone makes a Dexterity saving throw (DC 8 plus your Constitution modifier and your Proficiency Bonus), taking 1d10 Radiant damage on a failed save or half as much damage on a successful one.\n"
            f"Both the damage and the healing increase by 1d10 when you reach character levels 5 (2d10), 11 (3d10), and 17 (4d10); right now they are {AZERITE_SURGE_DICE.at(character)}.\n"
            "You can use this ability a number of times equal to your Proficiency Bonus, and you regain all expended uses when you finish a Long Rest."
        )

    def calculate_dc(self, character: CharacterView) -> int:
        return save_dc(
            character.get_constitution_modifier(), character.get_proficiency_bonus()
        )

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.AREA

    def number_of_uses(self, character: CharacterView) -> int:
        return character.get_proficiency_bonus()


class EarthenResilience(Feature):
    def __init__(self):
        super().__init__(
            name="Earthen Resilience", origin="Earthen Trait", usage_tags=["buff"]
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
        # Its Resistance and Advantage are its owner's own, always on.
        return []


class IngestMinerals(Feature):
    def __init__(self):
        super().__init__(name="Ingest Minerals", origin="Earthen Trait")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Exhaustion", "None from malnutrition"),))]

    def get_description(self, character: CharacterView) -> str:
        return "You don't gain Exhaustion levels from malnutrition."

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Nothing to apply in a fight.
        return []


class QuietContemplation(Feature):
    def __init__(self):
        super().__init__(
            name="Quiet Contemplation", origin="Earthen Trait", usage_tags=["heal"]
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Short Rest",
                        "Regain 1 extra Hit Point for each Hit Point Die you spend",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "When you spend Hit Point Dice when you finish a Short Rest, you regain 1 additional Hit Point per Hit Point Die you spend."

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Hit Point Dice spent on a Short Rest, outside the fight: the rest
        # window asks for what they heal.
        return []


class EarthenSpeciesBuilder(SpeciesBuilder):
    def __init__(self):
        super().__init__(
            name="Earthen",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = SPEED  # Given by your species
        data.size = SIZE  # Given by your species

        data.add_feature(AzeriteSurge())
        data.add_feature(Darkvision())
        data.add_feature(EarthenResilience())
        data.add_feature(IngestMinerals())
        data.add_feature(QuietContemplation())
