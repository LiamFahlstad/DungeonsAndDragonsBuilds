from enum import Enum
from rules.damage import DamageType
from engine.features.feature import (
    Feature,
    FeatureUses,
    FeatureActivation,
    ActionType,
    RegainedOn,
    FeatureTarget,
    FeatureDice,
    FeatureDuration,
    TimeUnit,
    FeatureTrigger,
)
from engine.features.improvements import DamageResistance as DamageResistanceImprovement
from rules.creatures import CreatureSize
from rules.abilities import Ability
from engine.ledger.ledger_writer import LedgerWriter
from rules.numbers import PROFICIENCY_BONUS_GAINED_AT, MAX_PROFICIENCY_BONUS, save_dc
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph, dc_formula
from rules.sourcebooks import Sourcebook
from engine.character.grants import Grants
from content.species.species_builder import SpeciesBuilder

SPEED = 30  # Given by your species
SIZE = CreatureSize.MEDIUM  # Given by your species


class DragonColor(str, Enum):
    BLACK = "Black"
    BLUE = "Blue"
    BRASS = "Brass"
    BRONZE = "Bronze"
    COPPER = "Copper"
    GOLD = "Gold"
    GREEN = "Green"
    RED = "Red"
    SILVER = "Silver"
    WHITE = "White"


class DamageResistance(Feature):
    def __init__(self, dragon_color: DragonColor):
        self.color = dragon_color
        self.damage_type = get_damage_type_from_color(dragon_color)
        super().__init__(
            name="Damage Resistance",
            origin="Dragonborn Trait",
            trigger=FeatureTrigger.PASSIVE,
            usage_tags=["buff"],
        )
        self._resistance = DamageResistanceImprovement(self.damage_type)

    def apply(self, ledger_writer: LedgerWriter):
        self._resistance.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Resistance", f"{self.damage_type.value} damage"),
                    ("Draconic Ancestry", f"{self.color.value} dragon"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return f"You have Resistance against {self.damage_type.value} damage because your Draconic Ancestry is {self.color.value} dragon."


BREATH_WEAPON_DICE = FeatureDice(
    "Breath Weapon Damage",
    (
        (1, "1d10"),
        (5, "2d10"),
        (11, "3d10"),
        (17, "4d10"),
    ),
    None,
)


class BreathWeapon(Feature):
    def __init__(self, dragon_color: DragonColor):
        self.color = dragon_color
        self.damage_type = get_damage_type_from_color(dragon_color)
        super().__init__(
            name="Breath Weapon",
            origin="Dragonborn Trait",
            activation=FeatureActivation(range="15-Foot Cone or 30-Foot Line"),
            usage_tags=["damage"],
            uses=FeatureUses(
                max_uses=MAX_PROFICIENCY_BONUS,
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: equal to your proficiency bonus.",
                gained_at=PROFICIENCY_BONUS_GAINED_AT,
            ),
            dice=BREATH_WEAPON_DICE,
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Uses and damage dice are in the panel below.
        return [
            Paragraph("Exhale destructive energy instead of attacking."),
            Facts(
                (
                    (
                        "Action",
                        "Replaces one attack of your Attack action on your turn",
                    ),
                    (
                        "Area",
                        "15-foot Cone or 30-foot Line 5 feet wide (choose each time)",
                    ),
                    ("Save", f"Dexterity, DC {dc_formula(Ability.CONSTITUTION)}"),
                    (
                        "Failed",
                        f"Breath Weapon Damage dice (see Dice below) {self.damage_type.value} damage ({self.color.value} dragon ancestry)",
                    ),
                    ("Succeeded", "Half damage"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        text = (
            "When you take the Attack action on your turn, you can replace one of your attacks with an exhalation of magical energy in either a 15-foot Cone or a 30-foot Line that is 5 feet wide (choose the shape each time). Each creature in that area must make a Dexterity saving throw (DC 8 plus your Constitution modifier and Proficiency Bonus).\n"
            f"On a failed save, a creature takes 1d10 {self.damage_type.value} damage (your Draconic Ancestry is {self.color.value} dragon). On a successful save, a creature takes half as much damage. This damage increases by 1d10 when you reach character levels 5 (2d10), 11 (3d10), and 17 (4d10); right now it is {BREATH_WEAPON_DICE.at(character)}.\n"
            "You can use this Breath Weapon a number of times equal to your Proficiency Bonus, and you regain all expended uses when you finish a Long Rest."
        )
        return text

    def calculate_dc(self, character: CharacterView) -> int:
        constitution_modifier = character.get_constitution_modifier()
        proficiency_bonus = character.get_proficiency_bonus()
        return save_dc(constitution_modifier, proficiency_bonus)

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.AREA

    def number_of_uses(self, character: CharacterView) -> int:
        return character.get_proficiency_bonus()


class DraconicFlight(Feature):
    def __init__(self):
        super().__init__(
            name="Draconic Flight",
            origin="Dragonborn Trait",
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
                "From character level 5, sprout spectral wings made of your Breath Weapon's energy."
            ),
            Facts(
                (
                    ("Action", "Bonus Action"),
                    ("Effect", "Fly Speed equal to your Speed"),
                    (
                        "Duration",
                        "10 minutes, or until you retract the wings (no action required) or are Incapacitated",
                    ),
                    ("Limit", "Once per Long Rest"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        text = "When you reach character level 5, you can channel draconic magic to give yourself temporary flight. As a Bonus Action, you sprout spectral wings on your back that last for 10 minutes or until you retract the wings (no action required) or have the Incapacitated condition. During that time, you have a Fly Speed equal to your Speed. Your wings appear to be made of the same energy as your Breath Weapon. Once you use this trait, you can't use it again until you finish a Long Rest."
        return text

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


def get_damage_type_from_color(dragon_color: DragonColor) -> DamageType:
    dragon_damage_type = {
        DragonColor.BLACK: DamageType.ACID,
        DragonColor.BLUE: DamageType.LIGHTNING,
        DragonColor.BRASS: DamageType.FIRE,
        DragonColor.BRONZE: DamageType.LIGHTNING,
        DragonColor.COPPER: DamageType.ACID,
        DragonColor.GOLD: DamageType.FIRE,
        DragonColor.GREEN: DamageType.POISON,
        DragonColor.RED: DamageType.FIRE,
        DragonColor.SILVER: DamageType.COLD,
        DragonColor.WHITE: DamageType.COLD,
    }
    return dragon_damage_type[dragon_color]


class DragonbornSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
        dragon_ancestry_color: DragonColor,
    ):
        self.dragon_ancestry_color = dragon_ancestry_color
        super().__init__(
            name="Dragonborn",
            source=Sourcebook.PLAYERS_HANDBOOK,
        )

    def _grant(self, data: Grants) -> None:
        data.base_speed = SPEED  # Given by your species
        data.size = SIZE  # Given by your species

        data.add_feature(BreathWeapon(self.dragon_ancestry_color))
        data.add_feature(DamageResistance(self.dragon_ancestry_color))
        data.add_feature(DraconicFlight())
