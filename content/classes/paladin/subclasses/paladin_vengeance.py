from engine.features.feature import (
    RegainedOn,
    ActionType,
    Feature,
    FeatureActivation,
    FeatureTarget,
    FeatureUses,
    FeatureDuration,
    TimeUnit,
)
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph, Table
from rules.abilities import Ability
from rules.conditions import Condition
from combat_effects.combat_effect import CombatCondition, CombatEffect, EffectRoll
from combat_effects.modifiers import (
    AtTurnStart,
    AttacksAgainst,
    EndEvent,
    EndsWhen,
    Movement,
    RollMode,
    WhoseTurn,
)
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.paladin.paladin import (
    PaladinMulticlassBuilder,
    PaladinCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import PaladinSubclass, CharacterClass
from rules.abilities import Skill
from content.classes.paladin import paladin_features
from content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


class OathOfVengeanceSpells(Feature):
    def __init__(self):
        super().__init__(
            name="Oath of Vengeance Spells", origin="Oath of Vengeance Paladin Level 3"
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "From the Paladin level shown, you always have these spells prepared."
            ),
            Table(
                ("Paladin level", "Spells"),
                (
                    ("3", "Bane, Hunter's Mark"),
                    ("5", "Hold Person, Misty Step"),
                    ("9", "Haste, Protection from Energy"),
                    ("13", "Banishment, Dimension Door"),
                    ("17", "Hold Monster, Scrying"),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "The magic of your oath ensures you always have certain spells ready; when you reach a Paladin level specified in the Oath of Vengeance Spells table, you thereafter always have the listed spells prepared.\n"
            "Oath of Vengeance Spells\n"
            "Paladin Level	Spells\n"
            "3	Bane, Hunter's Mark\n"
            "5	Hold Person, Misty Step\n"
            "9	Haste, Protection from Energy\n"
            "13	Banishment, Dimension Door\n"
            "17	Hold Monster, Scrying"
        )
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # It only grants spells, which are in the picker as spells.
        return []


class VowOfEnmity(Feature):
    untriggered = "Taking the Attack action isn't an event the simulator sees: pick it as the action is taken."

    def __init__(self):
        super().__init__(
            name="Vow of Enmity",
            origin="Oath of Vengeance Paladin Level 3",
            activation=FeatureActivation(
                duration=FeatureDuration(
                    1, TimeUnit.MINUTE, or_until="Until Used Again"
                ),
                range="30 Feet",
            ),
            usage_tags=["buff"],
        )

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Trigger", "You take the Attack action"),
                    ("Cost", "One use of Channel Divinity"),
                    ("Target", "A creature you can see within 30 feet"),
                    ("Duration", "1 minute, or until you use this feature again"),
                    ("Effect", "Advantage on attack rolls against the target"),
                    (
                        "Transfer",
                        "If the target drops to 0 Hit Points before the vow ends, move the vow to another creature within 30 feet (no action required)",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "When you take the Attack action, you can expend one use of your Channel Divinity to utter a vow of enmity against a creature you can see within 30 feet of yourself. You have Advantage on attack rolls against the creature for 1 minute or until you use this feature again.\n"
            "If the creature drops to 0 Hit Points before the vow ends, you can transfer the vow to a different creature within 30 feet of yourself (no action required)."
        )
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # A use of Channel Divinity (its parent), as part of the Attack
        # action: Advantage on its owner's attack rolls against the target.
        return [
            CombatEffect(
                conditions=(
                    CombatCondition(
                        "Vow of Enmity",
                        duration_seconds=60,  # or until used again
                        modifiers=(AttacksAgainst(RollMode.ADVANTAGE, by_caster=True),),
                    ),
                ),
                notes=(
                    "Used as you take the Attack action, on a creature you can"
                    " see within 30 feet. It ends early if you use it again.",
                    "If the creature drops to 0 Hit Points before the vow ends,"
                    " you can move the vow to a different creature within 30"
                    " feet of you (no action required).",
                ),
            )
        ]


class RelentlessAvenger(Feature):
    def __init__(self):
        super().__init__(
            name="Relentless Avenger",
            origin="Oath of Vengeance Paladin Level 7",
            activation=FeatureActivation(
                action_type=ActionType.REACTION, duration="Until End of Current Turn"
            ),
            usage_tags=["control"],
        )

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Close off a foe's retreat."),
            Facts(
                (
                    ("Trigger", "You hit a creature with an Opportunity Attack"),
                    ("Effect", "Its Speed becomes 0 until the end of the current turn"),
                    (
                        "Pursue",
                        "Move up to half your Speed as part of the same Reaction, without provoking Opportunity Attacks",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Your supernatural focus helps you close off a foe's retreat. When you hit a creature with an Opportunity Attack, you can reduce the creature's Speed to 0 until the end of the current turn. You can then move up to half your Speed as part of the same Reaction. This movement doesn't provoke Opportunity Attacks."
        return description


class SoulOfVengeance(Feature):
    def __init__(self):
        super().__init__(
            name="Soul of Vengeance",
            origin="Oath of Vengeance Paladin Level 15",
            activation=FeatureActivation(action_type=ActionType.REACTION),
            usage_tags=["damage"],
        )

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Action", "Reaction"),
                    (
                        "Trigger",
                        "A creature under your Vow of Enmity hits or misses with an attack roll",
                    ),
                    ("Effect", "Make a melee attack against it, if it's within range"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Immediately after a creature under the effect of your Vow of Enmity hits or misses with an attack roll, you can take a Reaction to make a melee attack against that creature if it's within range."
        return description


class AvengingAngel(Feature):
    def __init__(self):
        super().__init__(
            name="Avenging Angel",
            origin="Oath of Vengeance Paladin Level 20",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION,
                duration=FeatureDuration(10, TimeUnit.MINUTE, or_until="Until Ended"),
            ),
            usage_tags=["buff", "control", "utility"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-Long-Rest box is in the panel below.
        return [
            Paragraph("Become an avenging angel."),
            Facts(
                (
                    ("Action", "Bonus Action"),
                    (
                        "Duration",
                        "10 minutes, or until you end it (no action required)",
                    ),
                    (
                        "Recharge",
                        "Once per Long Rest, or expend a level 5 spell slot (no action required) to restore it",
                    ),
                    ("Flight", "Spectral wings: Fly Speed 60 feet, and you can hover"),
                    (
                        "Frightful Aura",
                        "An enemy that starts its turn in your Aura of Protection makes a Wisdom save or is Frightened for 1 minute or until it takes damage. Attack rolls against it have Advantage.",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "As a Bonus Action, you gain the benefits below for 10 minutes or until you end them (no action required). Once you use this feature, you can't use it again until you finish a Long Rest. You can also restore your use of it by expending a level 5 spell slot (no action required).\n"
            "Flight. You sprout spectral wings on your back and have a Fly Speed of 60 feet, and can hover.\n"
            "Frightful Aura. Whenever an enemy starts its turn in your Aura of Protection, that creature must succeed on a Wisdom saving throw or have the Frightened condition for 1 minute or until it takes any damage. Attack rolls against the Frightened creature have Advantage."
        )
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Its own use and Bonus Action: wings and the Frightful Aura on its
        # owner. The aura's save, as each enemy starts its turn in the Aura
        # of Protection, is part of the feature already used: no action.
        # The text gives no DC: a Paladin's spell save DC (Charisma).
        aura = "Avenging Angel: Frightful Aura"
        dc = character.calculate_difficulty_class_for_ability(Ability.CHARISMA)
        return [
            CombatEffect(
                conditions=(
                    CombatCondition(
                        "Avenging Angel",
                        duration_seconds=10 * 60,
                        modifiers=(
                            Movement(fly_ft=60, hovers=True),
                            AtTurnStart(
                                aura,
                                WhoseTurn.ENEMY,
                                when="it starts its turn in your Aura of Protection",
                            ),
                        ),
                    ),
                ),
                targets_self=True,
                notes=(
                    "It ends early if you end it (no action required).",
                    "With no use left, you can expend a level 5 spell slot (no"
                    " action required) to restore it.",
                ),
            ),
            CombatEffect(
                name=aura,
                roll=EffectRoll.SAVE,
                save_ability=Ability.WISDOM,
                dc=dc,
                conditions=(
                    CombatCondition(Condition.FRIGHTENED, duration_seconds=60),
                    # "or until it takes any damage. Attack rolls against the
                    # Frightened creature have Advantage."
                    CombatCondition(
                        "Frightful Aura",
                        duration_seconds=60,
                        modifiers=(
                            AttacksAgainst(RollMode.ADVANTAGE),
                            EndsWhen((EndEvent.TAKES_DAMAGE,)),
                        ),
                    ),
                ),
                action_type=ActionType.NO_ACTION,
                spends_use=False,
            ),
        ]


@attr.dataclass
class PaladinVengeanceLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            VowOfEnmity(),
            extends=paladin_features.ChannelDivinity,
        )
        data.add_spell(Spells.Bane)
        data.add_spell(Spells.HuntersMark)


@attr.dataclass
class PaladinVengeanceLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.HoldPerson)
        data.add_spell(Spells.MistyStep)


@attr.dataclass
class PaladinVengeanceLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(RelentlessAvenger())


@attr.dataclass
class PaladinVengeanceLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Haste)
        data.add_spell(Spells.ProtectionFromEnergy)


@attr.dataclass
class PaladinVengeanceLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Banishment)
        data.add_spell(Spells.DimensionDoor)


@attr.dataclass
class PaladinVengeanceLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            SoulOfVengeance(),
            extends=VowOfEnmity,
        )


@attr.dataclass
class PaladinVengeanceLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.HoldMonster)
        data.add_spell(Spells.Scrying)


@attr.dataclass
class PaladinVengeanceLevel20(class_builder.SubclassLevel20):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(AvengingAngel())


class PaladinVengeanceCustomStarterClassArgs(PaladinCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=PaladinSubclass.OATH_OF_VENGEANCE.value,
            skills=skills,
        )


class PaladinVengeanceMulticlassBuilder(PaladinMulticlassBuilder):

    def __init__(
        self,
        paladin_level_features: class_builder.BaseClassLevelFeatures,
        paladin_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            paladin_level_features=paladin_level_features,
            paladin_level=paladin_level,
            subclass=PaladinSubclass.OATH_OF_VENGEANCE.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=PaladinSubclass.OATH_OF_VENGEANCE,
    character_class=CharacterClass.PALADIN,
    args_class=PaladinVengeanceCustomStarterClassArgs,
    levels={
        3: PaladinVengeanceLevel3,
        5: PaladinVengeanceLevel5,
        7: PaladinVengeanceLevel7,
        9: PaladinVengeanceLevel9,
        13: PaladinVengeanceLevel13,
        15: PaladinVengeanceLevel15,
        17: PaladinVengeanceLevel17,
        20: PaladinVengeanceLevel20,
    },
)
