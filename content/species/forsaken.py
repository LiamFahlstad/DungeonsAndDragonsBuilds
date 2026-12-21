from rules.conditions import Condition
from rules.creatures import CreatureSize, Sense
from rules.damage import DamageType
from rules.dice import Die, Dice
from rules.numbers import proficiency_bonus
from combat_effects.combat_effect import CombatDamage, CombatEffect
from combat_effects.modifiers import D20Mode, D20Test, Modifier, RollMode
from combat_effects.triggers import CombatTrigger, TriggerEvent
from engine.features.feature import (
    Feature,
    FeatureDice,
    FeatureTarget,
    FeatureUses,
    RegainedOn,
    FeatureTrigger,
)
from engine.features.feature_text import Block, Facts
from engine.features.improvements import DamageResistance, GrantSense
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from combat_effects.gates import CreatureType
from rules.creatures import CreatureSize
from rules.sourcebooks import Sourcebook
from content.species.species_builder import SpeciesBuilder, SpeciesGrants

SPEED = 30  # Given by your species
# "Medium (about 4-7 feet tall) or Small (about 2-4 feet tall), chosen when
# you select this species".
SIZES = (CreatureSize.MEDIUM, CreatureSize.SMALL)


class Darkvision(Feature):
    def __init__(self):
        super().__init__(
            name="Darkvision", origin="Forsaken Trait", trigger=FeatureTrigger.PASSIVE
        )
        self._sense = GrantSense(Sense.DARKVISION, 60)

    def apply(self, ledger_writer: LedgerWriter):
        self._sense.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Darkvision", "60 feet"),))]

    def get_description(self, character: CharacterView) -> str:
        return "You have Darkvision with a range of 60 feet."


class DeathlyEndurance(Feature):
    def __init__(self):
        super().__init__(
            name="Deathly Endurance",
            origin="Forsaken Trait",
            trigger=FeatureTrigger.PASSIVE,
            usage_tags=["buff"],
        )
        self._resistance = DamageResistance(DamageType.NECROTIC)

    def apply(self, ledger_writer: LedgerWriter):
        self._resistance.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Resistance", "Necrotic damage"),))]

    def get_description(self, character: CharacterView) -> str:
        return "You have Resistance to Necrotic damage."


class Everlasting(Feature):
    # "Forsaken Traits: Creature Type: Undead" in species.txt (combat/fight/gates.py reads it; DI-163).
    creature_type = CreatureType.UNDEAD

    def __init__(self):
        super().__init__(name="Everlasting", origin="Forsaken Trait")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Exhaustion",
                        "None from dehydration, malnutrition or suffocation",
                    ),
                    (
                        "Sleep",
                        "You don't need to sleep, and magic can't put you to sleep",
                    ),
                    ("Long Rest", "4 hours, inactive and motionless but conscious"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "You don't gain Exhaustion levels from dehydration, malnutrition, or suffocation. You don't need to sleep, and magic can't put you to sleep. You can finish a Long Rest in 4 hours if you spend those hours in an inactive, motionless state, during which you retain consciousness."

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Nothing to apply in a fight.
        return []


TOUCH_OF_THE_GRAVE_DICE = FeatureDice.from_function(
    "Touch of the Grave Damage",
    lambda level: f"{proficiency_bonus(level)}d4",
    note="A number of d4s equal to your Proficiency Bonus",
)


class TouchOfTheGrave(Feature):
    def __init__(self):
        super().__init__(
            name="Touch of the Grave",
            origin="Forsaken Trait",
            usage_tags=["damage", "heal"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
            dice=TOUCH_OF_THE_GRAVE_DICE,
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-Long-Rest box and the dice are in the panel below.
        return [
            Facts(
                (
                    ("Trigger", "You deal damage to a creature"),
                    (
                        "Damage",
                        "Extra Necrotic damage: roll a number of d4s equal to your Proficiency Bonus",
                    ),
                    (
                        "Healing",
                        "You regain Hit Points equal to the extra damage dealt",
                    ),
                    ("Limit", "Once per Long Rest"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return (
            f"When you deal damage to a creature, you can roll a number of d4s equal to your Proficiency Bonus (right now {TOUCH_OF_THE_GRAVE_DICE.at(character)}). You deal extra Necrotic damage to the creature equal to the total rolled, and you regain a number of Hit Points equal to the extra damage dealt.\n"
            "Once you use this benefit, you can't use it again until you finish a Long Rest."
        )

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.CREATURE

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # "When you deal damage to a creature, you can ...": asked as an
        # attack roll hits and deals damage; after a spell's damage with no
        # attack roll, pick it by hand.
        return [
            CombatEffect(
                damage=(
                    CombatDamage(
                        Dice(character.get_proficiency_bonus(), Die.D4),
                        DamageType.NECROTIC,
                    ),
                ),
                trigger=CombatTrigger(TriggerEvent.HIT, needs_damage=True),
                notes=(
                    "You regain Hit Points equal to the Necrotic damage it"
                    " deals: heal yourself that much by hand.",
                ),
            )
        ]


class WillOfTheForsaken(Feature):
    def __init__(self):
        super().__init__(
            name="Will of the Forsaken",
            origin="Forsaken Trait",
            usage_tags=["buff"],
        )

    def combat_modifiers(self, character: CharacterView | None) -> tuple[Modifier, ...]:
        # "Advantage on saving throws to avoid or end the Charmed or
        # Frightened condition."
        return (
            D20Mode(
                (D20Test.SAVING_THROW,),
                RollMode.ADVANTAGE,
                against_conditions=(Condition.CHARMED, Condition.FRIGHTENED),
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Advantage",
                        "On saving throws to avoid or end the Charmed or Frightened condition",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "You have Advantage on saving throws to avoid or end the Charmed or Frightened condition."

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Its Advantage is its owner's own, always on.
        return []


class ForsakenSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
        size: CreatureSize,
    ):
        if size not in SIZES:
            raise ValueError(f"A Forsaken is Medium or Small, not {size.value}")
        self.size = size
        super().__init__(
            name="Forsaken",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = SPEED  # Given by your species
        data.size = self.size  # Chosen when you select this species

        data.add_feature(Darkvision())
        data.add_feature(DeathlyEndurance())
        data.add_feature(Everlasting())
        data.add_feature(TouchOfTheGrave())
        data.add_feature(WillOfTheForsaken())
