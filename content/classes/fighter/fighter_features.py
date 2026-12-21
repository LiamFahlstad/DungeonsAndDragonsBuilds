from rules.dice import Dice, Die
from engine.features.feature import (
    ActionType,
    Feature,
    FeatureActivation,
    FeatureTarget,
    FeatureUses,
    RegainedOn,
    FeatureTrigger,
)
from rules.classes import CharacterClass
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph, Table
from combat_effects.combat_effect import (
    CombatCondition,
    CombatEffect,
    CombatHitPoints,
    TurnEdge,
    TurnOf,
)
from combat_effects.modifiers import Note
from combat_effects.triggers import CombatTrigger, TriggerEvent


class FightingStyle(Feature):
    def __init__(self):
        super().__init__(
            name="Fighting Style",
            origin="Fighter Level 1",
            trigger=FeatureTrigger.PASSIVE,
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Feat", "A Fighting Style feat of your choice (see chapter 5)"),
                    ("Recommended", "Defense"),
                    (
                        "Swap",
                        "Whenever you gain a Fighter level, replace it with a different Fighting Style feat",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You gain a Fighting Style feat of your choice (see chapter 5). Defense is recommended.\n"
            "Whenever you gain a Fighter level, you can replace the feat you chose with a different Fighting Style feat."
        )
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # The chosen Fighting Style is a feat of its own.
        return []


class SecondWind(Feature):
    def __init__(self):
        super().__init__(
            name="Second Wind",
            origin="Fighter Level 1",
            activation=FeatureActivation(action_type=ActionType.BONUS_ACTION),
            usage_tags=["heal"],
            uses=FeatureUses(
                max_uses=4,
                regain_some=(1, RegainedOn.SHORT_REST),
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: determined by your Fighter level — 2 uses at levels 1-3, 3 at 4-9, 4 at 10+.",
                gained_at=[1, 1, 4, 10],
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Uses and their recharge are in the panel below.
        return [
            Paragraph("Draw on a well of stamina to recover in the middle of a fight."),
            Facts(
                (
                    ("Action", "Bonus Action"),
                    ("Heal", "1d10 + Fighter level Hit Points"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        base_text = (
            "You have a limited well of physical and mental stamina that you can draw on. "
            "As a Bonus Action, you can use it to regain Hit Points equal to 1d10 plus your Fighter level.\n"
            "You can use this feature twice (three times from Fighter level 4, four times from level 10). "
            "You regain one expended use when you finish a Short Rest, "
            "and you regain all expended uses when you finish a Long Rest.\n"
            f"Right now: {self.number_of_uses(character)} uses, regaining 1d10 + {character.get_class_level(CharacterClass.FIGHTER)} Hit Points."
        )

        return base_text

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.SHORT_OR_LONG_REST

    def number_of_uses(self, character: CharacterView) -> int:
        fighter_level = character.get_class_level(CharacterClass.FIGHTER)
        uses = 2
        if fighter_level >= 4:
            uses = 3
        if fighter_level >= 10:
            uses = 4
        return uses

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        level = character.get_class_level(CharacterClass.FIGHTER)
        return [
            CombatEffect(
                healing=CombatHitPoints(Dice(1, Die.D10) + level),
                targets_self=True,
            )
        ]


class WeaponMastery(Feature):
    def __init__(self):
        super().__init__(
            name="Weapon Mastery",
            origin="Fighter Level 1",
            trigger=FeatureTrigger.PASSIVE,
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Use the mastery properties of your chosen kinds of Simple or Martial weapons."
            ),
            Facts(
                (
                    (
                        "Changing a choice",
                        "When you finish a Long Rest, practice weapon drills to swap one kind",
                    ),
                )
            ),
            Table(
                ("Fighter level", "Weapon kinds"),
                (("1", "3"), ("4", "4"), ("10", "5"), ("16", "6")),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your training with weapons allows you to use the mastery properties of three kinds of Simple or Martial weapons of your choice. Whenever you finish a Long Rest, you can practice weapon drills and change one of those weapon choices.\n"
            "When you reach certain Fighter levels, you gain the ability to use the mastery properties of more kinds of weapons, as shown in the Weapon Mastery column of the Fighter Features table."
        )
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Mastery properties ride on weapon attacks, which are weapon rows.
        return []


class ActionSurge(Feature):
    def __init__(self):
        super().__init__(
            name="Action Surge",
            origin="Fighter Level 2",
            activation=FeatureActivation(action_type=ActionType.NO_ACTION),
            uses=FeatureUses(
                max_uses=2,
                regain_all=RegainedOn.SHORT_OR_LONG_REST,
                current_formula="Current amount: 1 use below Fighter level 17, 2 uses at 17+.",
                gained_at=[2, 17],
            ),
        )

    # "On your turn, you can take one additional action": using it gives back
    # the turn's Action (combat/fight/attack_action.py).
    gives_actions = ("Action",)

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        return [
            CombatEffect(
                targets_self=True,
                conditions=(
                    CombatCondition(
                        "Action Surge",
                        until=(TurnEdge.END, TurnOf.CURRENT),
                        modifiers=(
                            Note("One more action this turn, except the Magic action"),
                        ),
                    ),
                ),
            )
        ]

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Uses and their recharge are in the panel below.
        return [
            Paragraph("Push yourself beyond your normal limits for a moment."),
            Facts(
                (
                    ("When", "On your turn"),
                    ("Effect", "Take one additional action, except the Magic action"),
                    (
                        "From Fighter level 17",
                        "Two uses before a rest, but only one on a turn",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You can push yourself beyond your normal limits for a moment. On your turn, you can take one additional action, except the Magic action.\n"
            "Once you use this feature, you can’t do so again until you finish a Short or Long Rest. Starting at level 17, you can use it twice before a rest but only once on a turn."
        )
        return description

    def number_of_uses(self, character: CharacterView) -> int:
        fighter_level = character.get_class_level(CharacterClass.FIGHTER)
        return 2 if fighter_level >= 17 else 1


class TacticalMind(Feature):
    def __init__(self):
        super().__init__(
            name="Tactical Mind",
            origin="Fighter Level 2",
            activation=FeatureActivation(action_type=ActionType.NO_ACTION),
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Trigger", "You fail an ability check"),
                    ("Cost", "One use of Second Wind (no Hit Points regained)"),
                    ("Effect", "Roll 1d10 and add it to the check"),
                    ("Still fails", "The use of Second Wind isn't expended"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You have a mind for tactics on and off the battlefield. When you fail an ability check, you can expend a use of your Second Wind to push yourself toward success. Rather than regaining Hit Points, you roll 1d10 and add the number rolled to the ability check, potentially turning it into a success. If the check still fails, this use of Second Wind isn’t expended."
        return description


class ExtraAttack(Feature):
    def __init__(self):
        super().__init__(name="Extra Attack", origin="Fighter Level 5")

    def attacks_per_attack_action(self, character: CharacterView | None) -> int:
        # "You can attack twice instead of once whenever you take the Attack
        # action on your turn."
        return 2

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Attack action", "Attack twice instead of once"),))]

    def get_description(self, character: CharacterView) -> str:
        description = "You can attack twice instead of once whenever you take the Attack action on your turn."
        return description


class TacticalShift(Feature):
    def __init__(self):
        super().__init__(name="Tactical Shift", origin="Fighter Level 5")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Trigger", "You activate Second Wind with a Bonus Action"),
                    (
                        "Effect",
                        "Move up to half your Speed without provoking Opportunity Attacks",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Whenever you activate your Second Wind with a Bonus Action, you can move up to half your Speed without provoking Opportunity Attacks."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class Indomitable(Feature):
    def __init__(self):
        super().__init__(
            name="Indomitable",
            origin="Fighter Level 9",
            usage_tags=["buff"],
            uses=FeatureUses(
                max_uses=3,
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: determined by your character level — 1 use below level 13, 2 at 13-16, 3 at 17+.",
                gained_at=[9, 13, 17],
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Uses and their recharge are in the panel below.
        return [
            Facts(
                (
                    ("Trigger", "You fail a saving throw"),
                    (
                        "Effect",
                        "Reroll it with a bonus equal to your Fighter level; you must use the new roll",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "If you fail a saving throw, you can reroll it with a bonus equal to your Fighter level. You must use the new roll, and you can’t use this feature again until you finish a Long Rest.\n"
            "You can use this feature twice before a Long Rest starting at level 13 and three times before a Long Rest starting at level 17."
        )
        return description

    def number_of_uses(self, character: CharacterView) -> int:
        fighter_level = character.get_class_level(CharacterClass.FIGHTER)
        if fighter_level >= 17:
            return 3
        elif fighter_level >= 13:
            return 2
        else:
            return 1

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        return [
            CombatEffect(
                targets_self=True,
                # Asked as a save the simulator rolls fails; one rolled at
                # the table is rerolled there.
                trigger=CombatTrigger(TriggerEvent.FAILS_SAVE),
                reroll_save=character.get_class_level(CharacterClass.FIGHTER),
            )
        ]

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class TacticalMaster(Feature):
    def __init__(self):
        super().__init__(name="Tactical Master", origin="Fighter Level 9")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Trigger",
                        "You attack with a weapon whose mastery property you can use",
                    ),
                    (
                        "Effect",
                        "Replace that property with Push, Sap or Slow for that attack",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "When you attack with a weapon whose mastery property you can use, you can replace that property with the Push, Sap, or Slow property for that attack."
        return description


class TwoExtraAttacks(Feature):
    def __init__(self):
        super().__init__(name="Two Extra Attacks", origin="Fighter Level 11")

    def attacks_per_attack_action(self, character: CharacterView | None) -> int:
        # "You can attack three times instead of once whenever you take the
        # Attack action on your turn."
        return 3

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Attack action", "Attack three times instead of once"),))]

    def get_description(self, character: CharacterView) -> str:
        description = "You can attack three times instead of once whenever you take the Attack action on your turn."
        return description


class StudiedAttacks(Feature):
    def __init__(self):
        super().__init__(
            name="Studied Attacks", origin="Fighter Level 13", usage_tags=["buff"]
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("You study your opponents and learn from each attack you make."),
            Facts(
                (
                    ("Trigger", "You make an attack roll against a creature and miss"),
                    (
                        "Effect",
                        "Advantage on your next attack roll against that creature before the end of your next turn",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You study your opponents and learn from each attack you make. If you make an attack roll against a creature and miss, you have Advantage on your next attack roll against that creature before the end of your next turn."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class EpicBoon(Feature):
    def __init__(self):
        super().__init__(name="Epic Boon", origin="Fighter Level 19")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Feat", "An Epic Boon feat or another feat you qualify for"),
                    ("Recommended", "Boon of Combat Prowess"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You gain an Epic Boon feat or another feat of your choice for which you qualify. Boon of Combat Prowess is recommended."
        return description


class ThreeExtraAttacks(Feature):
    def __init__(self):
        super().__init__(name="Three Extra Attacks", origin="Fighter Level 20")

    def attacks_per_attack_action(self, character: CharacterView | None) -> int:
        # "You can attack four times instead of once whenever you take the
        # Attack action on your turn."
        return 4

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Attack action", "Attack four times instead of once"),))]

    def get_description(self, character: CharacterView) -> str:
        description = "You can attack four times instead of once whenever you take the Attack action on your turn."
        return description
