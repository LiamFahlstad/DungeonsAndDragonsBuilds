from rules.dice import Dice, Die
from rules.classes import CharacterClass
from engine.features.feature import (
    FeatureUses,
    Feature,
    FeatureActivation,
    ActionType,
    FeatureTarget,
    RegainedOn,
    FeatureDuration,
    TimeUnit,
)
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph
from content.classes.barbarian.barbarian_features import get_rage_damage_bonus
from rules.damage import DamageType
from combat_effects.combat_effect import (
    CombatCondition,
    CombatDamage,
    CombatEffect,
    CombatHitPoints,
    CombatTargets,
    TurnEdge,
    TurnOf,
)
from combat_effects.modifiers import D20Mode, D20Test, RollMode
from combat_effects.triggers import CombatTrigger, TriggerEvent
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.barbarian.barbarian import (
    BarbarianMulticlassBuilder,
    BarbarianCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import BarbarianSubclass
from rules.abilities import Skill
from content.classes.barbarian import barbarian_features
from engine.spells.spell_list import SpellPick


class DivineFury(Feature):
    def __init__(self):
        super().__init__(
            name="Divine Fury",
            origin="Path Of The Zealot Barbarian Level 3",
            usage_tags=["damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Trigger",
                        "On each of your turns while raging, the first creature you hit with a weapon or an Unarmed Strike",
                    ),
                    (
                        "Damage",
                        "Extra 1d6 + half your Barbarian level (round down), Necrotic or Radiant (choose each time)",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You can channel divine power into your strikes. On each of your turns while your Rage is active, the first creature you hit with a weapon or an Unarmed Strike takes extra damage equal to 1d6 plus half your Barbarian level (round down). The extra damage is Necrotic or Radiant; you choose the type each time you deal the damage."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # "On each of your turns while your Rage is active, the first
        # creature you hit with a weapon or an Unarmed Strike takes extra
        # damage": it happens, spending no use of Rage and no action. The
        # type is chosen each time: a hit's weapon type isn't one of them,
        # so the GM gives it.
        level = character.get_class_level(CharacterClass.BARBARIAN)
        return [
            CombatEffect(
                damage=(
                    CombatDamage(
                        Dice(1, Die.D6) + level // 2,
                        None,
                        (DamageType.NECROTIC, DamageType.RADIANT),
                    ),
                ),
                spends_use=False,
                trigger=CombatTrigger(
                    TriggerEvent.HIT,
                    optional=False,
                    once_per_turn=True,
                    when=(
                        "it's your turn, your Rage is active and you hit with a"
                        " weapon or an Unarmed Strike"
                    ),
                ),
            )
        ]


class WarriorOfTheGods(Feature):
    def __init__(self):
        super().__init__(
            name="Warrior of the Gods",
            origin="Path Of The Zealot Barbarian Level 3",
            activation=FeatureActivation(action_type=ActionType.BONUS_ACTION),
            usage_tags=["heal"],
            # The pool of d12s: 4, then 5/6/7 at Barbarian levels 6/12/17.
            uses=FeatureUses(
                max_uses=7,
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: 4 d12s, 5 at Barbarian level 6, 6 at 12, 7 at 17.",
                gained_at=[3, 3, 3, 3, 6, 12, 17],
            ),
        )

    def number_of_uses(self, character: CharacterView) -> int:
        level = character.get_class_level(CharacterClass.BARBARIAN)
        return 4 + (level >= 6) + (level >= 12) + (level >= 17)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The pool of d12s and its recharge are in the panel below.
        return [
            Paragraph("A divine entity helps ensure you can continue the fight."),
            Facts(
                (
                    ("Action", "Bonus Action"),
                    (
                        "Heal",
                        "Expend and roll any number of d12s from the pool; regain Hit Points equal to the total",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "A divine entity helps ensure you can continue the fight. You have a pool of four d12s that you can spend to heal yourself. As a Bonus Action, you can expend dice from the pool, roll them, and regain a number of Hit Points equal to the roll’s total.\n"
            "Your pool regains all expended dice when you finish a Long Rest.\n"
            "The pool’s maximum number of dice increases by one when you reach Barbarian levels 6 (5 dice), 12 (6 dice), and 17 (7 dice)."
        )
        return description

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # "Expend dice from the pool, roll them, and regain a number of Hit
        # Points equal to the roll's total": a row per number of dice, each
        # spending that many of the pool's d12s (its uses).
        return [
            CombatEffect(
                name=f"Warrior of the Gods: {count}d12",
                healing=CombatHitPoints(Dice(count, Die.D12)),
                targets_self=True,
                uses_spent=count,
            )
            for count in range(1, self.number_of_uses(character) + 1)
        ]


class FanaticalFocus(Feature):
    def __init__(self):
        super().__init__(
            name="Fanatical Focus",
            origin="Path Of The Zealot Barbarian Level 6",
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Trigger", "You fail a saving throw"),
                    (
                        "Effect",
                        "Reroll it with a bonus equal to your Rage Damage bonus; you must use the new roll",
                    ),
                    ("Limit", "Once per active Rage"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Once per active Rage, if you fail a saving throw, you can reroll it with a bonus equal to your Rage Damage bonus, and you must use the new roll."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Asked as a save the simulator rolls fails; it spends no use of
        # Rage. Its once per active Rage isn't counted: it's asked.
        level = character.get_class_level(CharacterClass.BARBARIAN)
        return [
            CombatEffect(
                targets_self=True,
                spends_use=False,
                trigger=CombatTrigger(
                    TriggerEvent.FAILS_SAVE,
                    when=(
                        "your Rage is active and you haven't used Fanatical Focus"
                        " during it"
                    ),
                ),
                reroll_save=get_rage_damage_bonus(level),
            )
        ]


class ZealousPresence(Feature):
    def __init__(self):
        super().__init__(
            name="Zealous Presence",
            origin="Path Of The Zealot Barbarian Level 10",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION,
                duration="Until Start of Your Next Turn",
                range="60 Feet",
            ),
            usage_tags=["buff"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-Long-Rest box is in the panel below.
        return [
            Paragraph("Unleash a battle cry infused with divine energy."),
            Facts(
                (
                    ("Action", "Bonus Action"),
                    (
                        "Target",
                        "Up to ten other creatures of your choice within 60 feet",
                    ),
                    (
                        "Effect",
                        "Advantage on attack rolls and saving throws until the start of your next turn",
                    ),
                    (
                        "Restore",
                        "Expend a use of Rage (no action required) to regain the use",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "As a Bonus Action, you unleash a battle cry infused with divine energy. Up to ten other creatures of your choice within 60 feet of you gain Advantage on attack rolls and saving throws until the start of your next turn.\n"
            "Once you use this feature, you can’t use it again until you finish a Long Rest unless you expend a use of your Rage (no action required) to restore your use of it."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Its own use and Bonus Action, on up to ten others within 60 feet.
        return [
            CombatEffect(
                conditions=(
                    CombatCondition(
                        "Zealous Presence",
                        until=(TurnEdge.START, TurnOf.SOURCE),
                        modifiers=(
                            D20Mode(
                                (D20Test.ATTACK_ROLL, D20Test.SAVING_THROW),
                                RollMode.ADVANTAGE,
                            ),
                        ),
                    ),
                ),
                targets=CombatTargets(10),
                notes=(
                    "Other creatures of your choice within 60 feet: not you.",
                    "With no use left, you can expend a use of Rage (no"
                    " action required) to restore it.",
                ),
            )
        ]


class RageOfTheGods(Feature):
    def __init__(self):
        super().__init__(
            name="Rage of the Gods",
            origin="Path Of The Zealot Barbarian Level 14",
            activation=FeatureActivation(
                duration=FeatureDuration(
                    1, TimeUnit.MINUTE, or_until="Until You Drop to 0 Hit Points"
                ),
                range="30 Feet",
            ),
            usage_tags=["buff", "heal", "utility"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-Long-Rest box is in the panel below.
        return [
            Paragraph("Take the form of a divine warrior when you Rage."),
            Facts(
                (
                    ("Trigger", "You activate your Rage"),
                    ("Duration", "1 minute, or until you drop to 0 Hit Points"),
                    ("Limit", "Once per Long Rest"),
                    ("Flight", "Fly Speed equal to your Speed, and you can hover"),
                    ("Resistance", "Necrotic, Psychic and Radiant damage"),
                    (
                        "Revivification",
                        "Reaction when a creature within 30 feet would drop to 0 Hit Points: expend a use of Rage to set its Hit Points to your Barbarian level instead",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "When you activate your Rage, you can assume the form of a divine warrior. This form lasts for 1 minute or until you drop to 0 Hit Points. Once you use this feature, you can’t do so again until you finish a Long Rest.\n"
            "While in this form, you gain the benefits below.\n"
            "Flight. You have a Fly Speed equal to your Speed and can hover.\n"
            "Resistance. You have Resistance to Necrotic, Psychic, and Radiant damage.\n"
            "Revivification. When a creature within 30 feet of you would drop to 0 Hit Points, you can take a Reaction to expend a use of your Rage to instead change the target’s Hit Points to a number equal to your Barbarian level."
        )
        return description


@attr.dataclass
class BarbarianZealotLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            DivineFury(),
            extends=barbarian_features.Rage,
        )
        data.add_feature(WarriorOfTheGods())


@attr.dataclass
class BarbarianZealotLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            FanaticalFocus(),
            extends=barbarian_features.Rage,
        )


@attr.dataclass
class BarbarianZealotLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ZealousPresence())


@attr.dataclass
class BarbarianZealotLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            RageOfTheGods(),
            extends=barbarian_features.Rage,
        )


class BarbarianZealotCustomStarterClassArgs(BarbarianCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=BarbarianSubclass.PATH_OF_THE_ZEALOT.value,
            skills=skills,
        )


class BarbarianZealotMulticlassBuilder(BarbarianMulticlassBuilder):

    def __init__(
        self,
        barbarian_level_features: class_builder.BaseClassLevelFeatures,
        barbarian_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            barbarian_level_features=barbarian_level_features,
            barbarian_level=barbarian_level,
            subclass=BarbarianSubclass.PATH_OF_THE_ZEALOT.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=BarbarianSubclass.PATH_OF_THE_ZEALOT,
    character_class=CharacterClass.BARBARIAN,
    args_class=BarbarianZealotCustomStarterClassArgs,
    levels={
        3: BarbarianZealotLevel3,
        6: BarbarianZealotLevel6,
        10: BarbarianZealotLevel10,
        14: BarbarianZealotLevel14,
    },
)
