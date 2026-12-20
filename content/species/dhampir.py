from engine.features.feature import Feature, FeatureUses, RegainedOn, FeatureTarget
from engine.features.improvements import DamageResistance, GrantSense
from rules.damage import DamageType
from rules.creatures import Sense
from engine.ledger.ledger_writer import LedgerWriter
from rules.numbers import PROFICIENCY_BONUS_GAINED_AT, MAX_PROFICIENCY_BONUS
from engine.character.view import CharacterView
from combat_effects.modifiers import Movement
from engine.features.feature_text import Block, Facts, Option, Paragraph
from rules.creatures import CreatureSize
from rules.sourcebooks import Sourcebook
from content.species.species_builder import SpeciesBuilder, SpeciesGrants


SPEED = 35  # Given by your species


class Darkvision(Feature):
    def __init__(self):
        super().__init__(name="Darkvision", origin="Dhampir Trait")
        self._sense = GrantSense(Sense.DARKVISION, 60)

    def apply(self, ledger_writer: LedgerWriter):
        self._sense.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Darkvision", "60 feet"),))]

    def get_description(self, character: CharacterView) -> str:
        return "You have Darkvision with a range of 60 feet."


class SpiderClimb(Feature):
    def __init__(self, character_level: int):
        self.character_level = character_level
        super().__init__(
            name="Spider Climb", origin="Dhampir Trait", usage_tags=["buff", "utility"]
        )

    def movement(self, character: CharacterView) -> Movement:
        return Movement(climbs=True)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Climb Speed", "Equal to your Speed"),
                    (
                        "From character level 3",
                        "Move up, down and across vertical surfaces and along ceilings, leaving your hands free",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        if self.character_level >= 3:
            return (
                "You have a Climb Speed equal to your Speed. "
                "You can move up, down, and across vertical surfaces and along ceilings while leaving your hands free."
            )
        return (
            "You have a Climb Speed equal to your Speed. "
            "When you reach character level 3, you can move up, down, and across vertical surfaces and along ceilings while leaving your hands free."
        )


class TraceOfUndeath(Feature):
    def __init__(self):
        super().__init__(
            name="Trace of Undeath", origin="Dhampir Trait", usage_tags=["buff"]
        )
        self._resistance = DamageResistance(DamageType.NECROTIC)

    def apply(self, ledger_writer: LedgerWriter):
        self._resistance.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Resistance", "Necrotic damage"),))]

    def get_description(self, character: CharacterView) -> str:
        return "You have Resistance to Necrotic damage."


class VampiricBite(Feature):
    def __init__(self):
        super().__init__(
            name="Vampiric Bite",
            origin="Dhampir Trait",
            usage_tags=["damage", "heal", "buff"],
            uses=FeatureUses(
                max_uses=MAX_PROFICIENCY_BONUS,
                current_formula="Current amount: equal to your proficiency bonus.",
                gained_at=PROFICIENCY_BONUS_GAINED_AT,
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Empowerment uses are in the panel below.
        return [
            Facts(
                (
                    (
                        "Bite",
                        "When you deal damage with an Unarmed Strike, bite instead: 1d4 + Constitution modifier Piercing damage, instead of the normal damage",
                    ),
                )
            ),
            Option(
                "Empower (choose one)",
                (
                    Paragraph(
                        "When the bite damages a creature that isn't a Construct or an Undead. Proficiency Bonus times per Long Rest."
                    ),
                    Facts(
                        (
                            (
                                "Drain",
                                "Regain Hit Points equal to the Piercing damage dealt",
                            ),
                            (
                                "Strengthen",
                                "Add the Piercing damage dealt to your next ability check or attack roll within 1 minute",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "When you use your Unarmed Strike and deal damage, you can choose to bite with your fangs. "
            "You deal Piercing damage equal to 1d4 plus your Constitution modifier instead of the normal damage of an Unarmed Strike.\n"
            "In addition, when you deal this damage to a creature that isn't a Construct or an Undead, you can empower yourself in one of the following ways:\n"
            "Drain. You regain Hit Points equal to the Piercing damage dealt.\n"
            "Strengthen. You gain a bonus to the next ability check or attack roll you make within the next minute; the bonus is equal to the Piercing damage dealt.\n"
            "You can empower yourself with this trait a number of times equal to your Proficiency Bonus, and you regain all expended uses when you finish a Long Rest."
        )
        return description

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY

    def number_of_uses(self, character: CharacterView) -> int:
        return character.get_proficiency_bonus()


class DhampirSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
        size: CreatureSize,
    ):
        super().__init__(
            name="Dhampir",
            source=Sourcebook.THE_HORRORS_WITHIN,
        )
        self.size = size

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = SPEED  # Given by your species
        data.size = self.size  # Given by your species

        data.add_feature(Darkvision())
        data.add_feature(SpiderClimb(data.character_level))
        data.add_feature(TraceOfUndeath())
        data.add_feature(VampiricBite())
