from rules.creatures import CreatureSize
from rules.damage import DamageType
from rules.dice import Dice
from rules.numbers import PROFICIENCY_BONUS_GAINED_AT, MAX_PROFICIENCY_BONUS
from combat_effects.combat_effect import CombatCondition, CombatEffect, CombatHitPoints
from combat_effects.triggers import CombatTrigger, TriggerEvent
from combat_effects.modifiers import Resistance, Speed, Vision
from engine.features.feature import (
    Feature,
    FeatureUses,
    FeatureActivation,
    ActionType,
    RegainedOn,
    FeatureTarget,
    FeatureDuration,
    TimeUnit,
)
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Option, Paragraph
from rules.sourcebooks import Sourcebook
from content.species.species_builder import SpeciesBuilder, SpeciesGrants


SPEED = 30  # Given by your species
SIZE = CreatureSize.MEDIUM  # Given by your species


class Darkflight(Feature):
    # Its Speed, Resistance and Darkvision last only while in bestial form,
    # so nothing goes on the sheet's stats.
    def __init__(self):
        super().__init__(
            name="Darkflight",
            origin="Worgen Trait",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION,
                duration=FeatureDuration(1, TimeUnit.MINUTE),
            ),
            usage_tags=["heal", "buff"],
            uses=FeatureUses(
                max_uses=MAX_PROFICIENCY_BONUS,
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: equal to your proficiency bonus.",
                gained_at=PROFICIENCY_BONUS_GAINED_AT,
            ),
        )

    def number_of_uses(self, character: CharacterView) -> int:
        return character.get_proficiency_bonus()

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Uses are in the panel below.
        temp_hp = 2 * character.get_proficiency_bonus()
        return [
            Paragraph("Shape-shift to assume a more bestial appearance."),
            Facts(
                (
                    ("Action", "Bonus Action"),
                    ("Duration", "1 minute, or until you revert as a Bonus Action"),
                    (
                        "When you shift",
                        f"Gain 2 x Proficiency Bonus Temporary Hit Points (now {temp_hp})",
                    ),
                )
            ),
            Option(
                "Bestial form",
                (
                    Facts(
                        (
                            ("Speed", "+10 feet"),
                            (
                                "Reaction",
                                "When a creature ends its turn within 5 feet of you, move up to 10 feet without provoking Opportunity Attacks",
                            ),
                            ("Resistance", "Necrotic damage"),
                            ("Darkvision", "60 feet"),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return (
            "As a Bonus Action, you can shape-shift to assume a more bestial appearance. This transformation lasts for 1 minute or until you revert to your normal appearance as a Bonus Action. "
            "When you enter your bestial form, you gain Temporary Hit Points equal to 2 times your Proficiency Bonus. "
            "You can enter this form a number of times equal to your Proficiency Bonus, and you regain all expended uses when you finish a Long Rest.\n"
            "In your bestial form, you gain the following benefits:\n"
            "- Increased Speed. Your Speed increases by 10 feet.\n"
            "- Reactive Movement. You can take a Reaction to move up to 10 feet when a creature ends its turn within 5 feet of you. This reactive movement doesn't provoke Opportunity Attacks.\n"
            "- Necrotic Resistance. You have Resistance to Necrotic damage.\n"
            "- Darkvision. You have Darkvision with a range of 60 feet."
        )

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Its own use, Bonus Action and minute (its activation): the bestial
        # form's badge, and its Temporary Hit Points as it's entered.
        return [
            CombatEffect(
                targets_self=True,
                temp_hp=CombatHitPoints(
                    Dice(bonus=2 * character.get_proficiency_bonus())
                ),
                conditions=(
                    CombatCondition(
                        "Darkflight",
                        modifiers=(
                            Speed(bonus=10),
                            Resistance((DamageType.NECROTIC,)),
                            Vision(darkvision_ft=60),
                        ),
                    ),
                ),
                notes=(
                    "Reactive Movement: when a creature ends its turn within 5"
                    " feet of you, you can take a Reaction to move up to 10 feet"
                    " without provoking Opportunity Attacks.",
                    "You can revert early as a Bonus Action: take the badge off.",
                ),
            )
        ]


class InstinctualShift(Feature):
    def __init__(self):
        super().__init__(
            name="Instinctual Shift",
            origin="Worgen Trait",
            activation=FeatureActivation(action_type=ActionType.NO_ACTION),
        )

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Darkflight's shape-shift as Initiative is rolled, spending one of
        # Darkflight's uses (an extension's uses are its parent's).
        return [
            CombatEffect(
                targets_self=True,
                action_type=ActionType.NO_ACTION,
                temp_hp=CombatHitPoints(
                    Dice(bonus=2 * character.get_proficiency_bonus())
                ),
                conditions=(
                    CombatCondition(
                        "Darkflight",
                        duration_seconds=60,  # Darkflight's 1 minute
                        modifiers=(
                            Speed(bonus=10),
                            Resistance((DamageType.NECROTIC,)),
                            Vision(darkvision_ft=60),
                        ),
                    ),
                ),
                notes=(
                    "Reactive Movement: when a creature ends its turn within 5"
                    " feet of you, you can take a Reaction to move up to 10 feet"
                    " without provoking Opportunity Attacks.",
                    "You can revert early as a Bonus Action: take the badge off.",
                ),
                trigger=CombatTrigger(TriggerEvent.ROLLS_INITIATIVE),
            )
        ]

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Trigger",
                        "You roll Initiative with at least one Darkflight use remaining",
                    ),
                    ("Effect", "Use Darkflight to shape-shift, no action required"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "When you roll Initiative while you have one or more uses of your Darkflight species trait remaining, you can immediately use that trait to shape-shift (no action required)."

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class WorgenSpeciesBuilder(SpeciesBuilder):
    def __init__(self):
        super().__init__(
            name="Worgen",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = SPEED  # Given by your species
        data.size = SIZE  # Given by your species

        data.add_feature(Darkflight())
        # It spends a use of Darkflight ("use that trait to shape-shift").
        data.add_feature(
            InstinctualShift(), extends=Darkflight
        )
