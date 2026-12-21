from rules.conditions import Condition
from rules.creatures import CreatureSize, Sense
from rules.damage import DamageType
from rules.dice import Dice
from rules.numbers import PROFICIENCY_BONUS_GAINED_AT, MAX_PROFICIENCY_BONUS
from combat_effects.combat_effect import CombatDamage, CombatEffect
from combat_effects.modifiers import D20Mode, D20Test, Modifier, RollMode
from combat_effects.triggers import CombatTrigger, TriggerEvent
from combat_effects.standard_action import StandardAction
from combat_effects.standard_action_effects import take_actions
from engine.features.feature import (
    ActionType,
    Feature,
    FeatureActivation,
    FeatureTarget,
    FeatureUses,
    RegainedOn,
    FeatureTrigger,
)
from engine.features.feature_text import Block, Facts
from engine.features.improvements import GrantSense
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from rules.sourcebooks import Sourcebook
from content.species.species_builder import SpeciesBuilder, SpeciesGrants

SPEED = 30  # Given by your species
SIZE = CreatureSize.SMALL  # Given by your species


class Darkvision(Feature):
    def __init__(self):
        super().__init__(
            name="Darkvision", origin="Goblin Trait", trigger=FeatureTrigger.PASSIVE
        )
        self._sense = GrantSense(Sense.DARKVISION, 60)

    def apply(self, ledger_writer: LedgerWriter):
        self._sense.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Darkvision", "60 feet"),))]

    def get_description(self, character: CharacterView) -> str:
        return "You have Darkvision with a range of 60 feet."


class FeyAncestry(Feature):
    def __init__(self):
        super().__init__(
            name="Fey Ancestry", origin="Goblin Trait", usage_tags=["buff"]
        )

    def combat_modifiers(self, character: CharacterView | None) -> tuple[Modifier, ...]:
        # "Advantage on saving throws you make to avoid or end the Charmed
        # condition."
        return (
            D20Mode(
                (D20Test.SAVING_THROW,),
                RollMode.ADVANTAGE,
                against_conditions=(Condition.CHARMED,),
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Advantage",
                        "On saving throws to avoid or end the Charmed condition",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "You have Advantage on saving throws you make to avoid or end the Charmed condition."

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Its Advantage is its owner's own, always on.
        return []


class FuryOfTheSmall(Feature):
    def __init__(self):
        super().__init__(
            name="Fury of the Small",
            origin="Goblin Trait",
            usage_tags=["damage"],
            uses=FeatureUses(
                max_uses=MAX_PROFICIENCY_BONUS,
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: equal to your proficiency bonus.",
                gained_at=PROFICIENCY_BONUS_GAINED_AT,
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Uses are in the panel below.
        return [
            Facts(
                (
                    (
                        "Trigger",
                        "You damage a creature larger than you with an attack or a spell",
                    ),
                    (
                        "Extra damage",
                        "Equal to your Proficiency Bonus, of the same type as the other damage dealt",
                    ),
                    ("Limit", "Once per turn"),
                    ("Uses", "Proficiency Bonus per Long Rest"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return (
            "When you damage a creature with an attack or a spell and the creature's size is larger than yours, you can cause the attack or spell to deal extra damage to the creature. The extra damage equals your Proficiency Bonus and is the same damage type as the other damage dealt.\n"
            "You can use this trait a number of times equal to your Proficiency Bonus, regaining all expended uses when you finish a Long Rest, and you can use it no more than once per turn."
        )

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.CREATURE

    def number_of_uses(self, character: CharacterView) -> int:
        return character.get_proficiency_bonus()

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Asked as an attack roll hits and deals damage, once per turn; after
        # a spell's damage with no attack roll, pick it by hand. No gate
        # checks a target larger than its owner, so that's asked. The type is
        # the hit's own: a weapon's is taken, any other is picked.
        return [
            CombatEffect(
                damage=(
                    CombatDamage(
                        Dice(bonus=character.get_proficiency_bonus()),
                        None,
                        tuple(DamageType),
                    ),
                ),
                trigger=CombatTrigger(
                    TriggerEvent.HIT,
                    needs_damage=True,
                    once_per_turn=True,
                    when="it's larger than you",
                ),
            )
        ]


class NimbleEscape(Feature):
    def __init__(self):
        super().__init__(
            name="Nimble Escape",
            origin="Goblin Trait",
            activation=FeatureActivation(action_type=ActionType.BONUS_ACTION),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Action", "Bonus Action, on each of your turns"),
                    ("Options", "Take the Disengage or Hide action"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "You can take the Disengage or Hide action as a Bonus Action on each of your turns."

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # The Disengage and Hide actions (standard_actions.py), as this
        # feature's Bonus Action (its activation).
        return [
            take_actions("Nimble Escape: Disengage", StandardAction.DISENGAGE),
            take_actions("Nimble Escape: Hide", StandardAction.HIDE),
        ]


class GoblinSpeciesBuilder(SpeciesBuilder):
    def __init__(self):
        super().__init__(
            name="Goblin",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = SPEED  # Given by your species
        data.size = SIZE  # Given by your species

        data.add_feature(Darkvision())
        data.add_feature(FeyAncestry())
        data.add_feature(FuryOfTheSmall())
        data.add_feature(NimbleEscape())
