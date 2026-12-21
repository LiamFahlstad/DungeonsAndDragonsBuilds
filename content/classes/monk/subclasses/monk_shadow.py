from rules.creatures import Sense
from engine.features.feature import (
    Feature,
    FeatureActivation,
    ActionType,
    FeatureTarget,
    FeatureDuration,
    TimeUnit,
)
from engine.features.improvements import GrantOrExtendSense
from content.items.weapons import WeaponDamageRolls
from engine.ledger.ledger_writer import LedgerWriter
from rules.abilities import Ability
from engine.character.known_spells import FeatureSpell
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph
from content.spells import spell_classes as Spells
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.monk.monk import MonkMulticlassBuilder, MonkCustomStarterClassArgs
from engine.character.grants import Grants
from rules.abilities import Ability, Skill
from rules.classes import MonkSubclass, CharacterClass
from content.classes.monk import monk_features
from engine.spells.spell_list import SpellPick

LEVEL_TO_MARTIAL_ARTS_DIE = {
    1: WeaponDamageRolls.D6,
    2: WeaponDamageRolls.D6,
    3: WeaponDamageRolls.D6,
    4: WeaponDamageRolls.D6,
    5: WeaponDamageRolls.D8,
    6: WeaponDamageRolls.D8,
    7: WeaponDamageRolls.D8,
    8: WeaponDamageRolls.D8,
    9: WeaponDamageRolls.D8,
    10: WeaponDamageRolls.D8,
    11: WeaponDamageRolls.D10,
    12: WeaponDamageRolls.D10,
    13: WeaponDamageRolls.D10,
    14: WeaponDamageRolls.D10,
    15: WeaponDamageRolls.D10,
    16: WeaponDamageRolls.D10,
    17: WeaponDamageRolls.D12,
    18: WeaponDamageRolls.D12,
    19: WeaponDamageRolls.D12,
    20: WeaponDamageRolls.D12,
}

LEVEL_TO_FOCUS_POINTS = {
    1: 0,
    2: 2,
    3: 3,
    4: 4,
    5: 5,
    6: 6,
    7: 7,
    8: 8,
    9: 9,
    10: 10,
    11: 11,
    12: 12,
    13: 13,
    14: 14,
    15: 15,
    16: 16,
    17: 17,
    18: 18,
    19: 19,
    20: 20,
}


class ShadowArts(Feature):
    def __init__(self):
        super().__init__(name="Shadow Arts", origin="Warrior of Shadow Monk Level 3")
        self._darkvision = GrantOrExtendSense(Sense.DARKVISION, 60)

    def granted_spells(self) -> list[FeatureSpell]:
        return [
            FeatureSpell(
                Spells.Darkness,
                Ability.WISDOM,
                "Cast by expending 1 Focus Point instead of a spell slot",
            ),
            FeatureSpell(Spells.MinorIllusion, Ability.WISDOM),
        ]

    def apply(self, ledger_writer: LedgerWriter):
        self._darkvision.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Darkness",
                        "Spend 1 Focus Point to cast Darkness without components. You can see within it, and at the start of each of your turns you can move its area to a space within 60 feet.",
                    ),
                    ("Darkvision", "60 feet, or +60 feet if you already have it"),
                    (
                        "Shadowy Figments",
                        "You know Minor Illusion; Wisdom is your spellcasting ability for it",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You have learned to draw on the power of the Shadowfell, gaining the following benefits.\n"
            "Darkness. You can expend 1 Focus Point to cast the Darkness spell without spell components. You can see within the spell's area when you cast it with this feature. While the spell persists, you can move its area of Darkness to a space within 60 feet of yourself at the start of each of your turns.\n"
            "Darkvision. You gain Darkvision with a range of 60 feet. If you already have Darkvision, its range increases by 60 feet.\n"
            "Shadowy Figments. You know the Minor Illusion spell. Wisdom is your spellcasting ability for it."
        )
        return description


class ShadowStep(Feature):
    def __init__(self):
        super().__init__(
            name="Shadow Step",
            origin="Warrior of Shadow Monk Level 6",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION, range="60 Feet"
            ),
            usage_tags=["buff"],
        )

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Action", "Bonus Action"),
                    ("Requirement", "You're entirely within Dim Light or Darkness"),
                    (
                        "Teleport",
                        "Up to 60 feet to an unoccupied space you can see that's also in Dim Light or Darkness",
                    ),
                    (
                        "Then",
                        "Advantage on the next melee attack you make before the end of the turn",
                    ),
                    (
                        "From Monk level 11",
                        "Spend 1 Focus Point to drop the Dim Light or Darkness requirement, and make an Unarmed Strike right after teleporting (Improved Shadow Step)",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "While entirely within Dim Light or Darkness, you can use a Bonus Action to teleport up to 60 feet to an unoccupied space you can see that is also in Dim Light or Darkness. You then have Advantage on the next melee attack you make before the end of the current turn."
        return description


class ImprovedShadowStep(Feature):
    def __init__(self):
        super().__init__(
            name="Improved Shadow Step",
            origin="Warrior of Shadow Monk Level 11",
            usage_tags=["damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Cost", "1 Focus Point, when you use Shadow Step"),
                    (
                        "Effect",
                        "You needn't start and end in Dim Light or Darkness for that use",
                    ),
                    (
                        "Strike",
                        "As part of the Bonus Action, make an Unarmed Strike immediately after you teleport",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You can draw on your Shadowfell connection to empower your teleportation. When you use your Shadow Step, you can expend 1 Focus Point to remove the requirement that you must start and end in Dim Light or Darkness for that use of the feature. As part of this Bonus Action, you can make an Unarmed Strike immediately after you teleport."
        return description


class CloakOfShadows(Feature):
    def __init__(self):
        super().__init__(
            name="Cloak of Shadows",
            origin="Warrior of Shadow Monk Level 17",
            activation=FeatureActivation(
                action_type=ActionType.ACTION,
                duration=FeatureDuration(
                    1, TimeUnit.MINUTE, or_until="Until Incapacitated or Bright Light"
                ),
            ),
            usage_tags=["buff"],
        )

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Shroud yourself in shadows."),
            Facts(
                (
                    (
                        "Action",
                        "Magic action, while entirely within Dim Light or Darkness",
                    ),
                    ("Cost", "3 Focus Points"),
                    (
                        "Duration",
                        "1 minute; ends early if you're Incapacitated or end your turn in Bright Light",
                    ),
                    ("Invisibility", "You have the Invisible condition"),
                    (
                        "Partially Incorporeal",
                        "Move through occupied spaces as Difficult Terrain; end your turn in one and you're shunted to the last unoccupied space you were in",
                    ),
                    (
                        "Shadow Flurry",
                        "Use Flurry of Blows without spending Focus Points",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "As a Magic action while entirely within Dim Light or Darkness, you can expend 3 Focus Points to shroud yourself with shadows for 1 minute, until you have the Incapacitated condition, or until you end your turn in Bright Light. While shrouded by these shadows, you gain the following benefits.\n"
            "Invisibility. You have the Invisible condition.\n"
            "Partially Incorporeal. You can move through occupied spaces as if they were Difficult Terrain. If you end your turn in such a space, you are shunted to the last unoccupied space you were in.\n"
            "Shadow Flurry. You can use your Flurry of Blows without expending any Focus Points."
        )
        return description


@attr.dataclass
class MonkShadowLevel3(class_builder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ShadowArts(), extends=monk_features.MonksFocus)


@attr.dataclass
class MonkShadowLevel6(class_builder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ShadowStep())


@attr.dataclass
class MonkShadowLevel11(class_builder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ImprovedShadowStep(),
            extends=ShadowStep,
        )


@attr.dataclass
class MonkShadowLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(CloakOfShadows(), extends=monk_features.MonksFocus)


class MonkShadowCustomStarterClassArgs(MonkCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
        monk_level: int,
        unarmed_strike: Ability,
    ):
        super().__init__(
            subclass=MonkSubclass.SHADOW.value,
            skills=skills,
            monk_level=monk_level,
            unarmed_strike=unarmed_strike,
        )


class MonkShadowMulticlassBuilder(MonkMulticlassBuilder):

    def __init__(
        self,
        monk_level_features: class_builder.BaseClassLevelFeatures,
        monk_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            monk_level_features=monk_level_features,
            monk_level=monk_level,
            subclass=MonkSubclass.SHADOW.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=MonkSubclass.SHADOW,
    character_class=CharacterClass.MONK,
    args_class=MonkShadowCustomStarterClassArgs,
    levels={
        3: MonkShadowLevel3,
        6: MonkShadowLevel6,
        11: MonkShadowLevel11,
        17: MonkShadowLevel17,
    },
)
