from rules.classes import CharacterClass
from rules.abilities import Ability
from engine.features.feature import (
    RegainedOn,
    Feature,
    FeatureUses,
    FeatureActivation,
    ActionType,
    FeatureTarget,
    FeatureDuration,
    TimeUnit,
)
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph, Table, dc_formula
from rules.dice import Die, Dice
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.warlock.warlock import (
    WarlockMulticlassBuilder,
    WarlockCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import WarlockSubclass2014
from rules.abilities import Skill
from engine.spells.spell_list import SpellPick


class UndyingExpandedSpells(Feature):
    def __init__(self):
        super().__init__(
            name="Expanded Spell List", origin="The Undying Patron Warlock Level 3"
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "These spells are added to the Warlock spell list for you when you learn a Warlock spell."
            ),
            Table(
                ("Spell level", "Spells"),
                (
                    ("1", "False Life, Ray of Sickness"),
                    ("2", "Blindness/Deafness, Silence"),
                    ("3", "Feign Death, Speak with Dead"),
                    ("4", "Aura of Life, Death Ward"),
                    ("5", "Contagion, Legend Lore"),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "The Undying lets you choose from an expanded list of spells when you learn a warlock spell. The following spells are added to the warlock spell list for you.\n"
            "Undying Expanded Spells\n"
            "Spell Level\tSpells\n"
            "1st\tFalse Life, Ray of Sickness\n"
            "2nd\tBlindness/Deafness, Silence\n"
            "3rd\tFeign Death, Speak with Dead\n"
            "4th\tAura of Life, Death Ward\n"
            "5th\tContagion, Legend Lore"
        )
        return description


class AmongTheDead(Feature):
    def __init__(self):
        super().__init__(
            name="Among the Dead",
            origin="The Undying Patron Warlock Level 3",
            activation=FeatureActivation(duration=FeatureDuration(24, TimeUnit.HOUR)),
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Spare the Dying", "You learn it; it's a warlock cantrip for you"),
                    ("Disease", "Advantage on saving throws against disease"),
                    (
                        "Undead",
                        f"An undead that targets you directly with an attack or harmful spell makes a Wisdom save against your spell save DC ({dc_formula(Ability.CHARISMA)}); not for area effects",
                    ),
                    (
                        "Failed",
                        "It must choose a new target instead of you, or forfeit targeting anyone, possibly wasting the attack or spell",
                    ),
                    (
                        "Immunity",
                        "It's immune for 24 hours if it succeeds, or if you target it with an attack or harmful spell",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Starting at 1st level, you learn the Spare the Dying cantrip, which counts as a warlock cantrip for you. You also have advantage on saving throws against any disease.\n"
            "\n"
            "Additionally, undead have difficulty harming you. If an undead targets you directly with an attack or a harmful spell, that creature must make a Wisdom saving throw against your spell save DC (an undead needn't make the save when it includes you in an area effect, such as the explosion of Fireball). On a failed save, the creature must choose a new target or forfeit targeting someone instead of you, potentially wasting the attack or spell. On a successful save, the creature is immune to this effect for 24 hours. An undead is also immune to this effect for 24 hours if you target it with an attack or a harmful spell."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class DefyDeath(Feature):
    def __init__(self):
        super().__init__(
            name="Defy Death",
            origin="The Undying Patron Warlock Level 6",
            usage_tags=["heal"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-Long-Rest box is in the panel below.
        return [
            Paragraph(
                "Give yourself vitality when you cheat death or help someone else cheat it."
            ),
            Facts(
                (
                    (
                        "Trigger",
                        "You succeed on a Death Saving Throw, or stabilize a creature with Spare the Dying",
                    ),
                    ("Healing", "1d8 + Constitution modifier (minimum 1)"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Starting at 6th level, you can give yourself vitality when you cheat death or when you help someone else cheat it. You can regain hit points equal to 1d8 + your Constitution modifier (minimum of 1 hit point) when you succeed on a death saving throw or when you stabilize a creature with Spare the Dying.\n"
            "\n"
            "Once you use this feature, you can't use it again until you finish a long rest."
        )
        description += f"\nRight now: {Dice(1, Die.D8) + character.get_constitution_modifier()} hit points (minimum of 1)."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class UndyingNature(Feature):
    def __init__(self):
        super().__init__(
            name="Undying Nature",
            origin="The Undying Patron Warlock Level 10",
            usage_tags=["utility"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Breath", "You can hold your breath indefinitely"),
                    ("Needs", "You don't require food, water or sleep"),
                    (
                        "Rest",
                        "You still need rest to reduce Exhaustion, and still benefit from Short and Long Rests",
                    ),
                    (
                        "Aging",
                        "Your body ages 1 year for every 10 that pass, and you're immune to being magically aged",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Beginning at 10th level, you can hold your breath indefinitely, and you don't require food, water, or sleep, although you still require rest to reduce exhaustion and still benefit from finishing short and long rests.\n"
            "\n"
            "In addition, you age at a slower rate. For every 10 years that pass, your body ages only 1 year, and you are immune to being magically aged."
        )
        return description


class IndestructibleLife(Feature):
    def __init__(self):
        super().__init__(
            name="Indestructible Life",
            origin="The Undying Patron Warlock Level 14",
            activation=FeatureActivation(action_type=ActionType.BONUS_ACTION),
            usage_tags=["heal"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.SHORT_OR_LONG_REST),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-Short-or-Long-Rest box is in the panel below.
        return [
            Paragraph("Partake of some of the true secrets of the Undying."),
            Facts(
                (
                    ("Action", "Bonus Action on your turn"),
                    ("Healing", "1d8 + Warlock level"),
                    (
                        "Severed parts",
                        "A severed body part of yours held back in place reattaches",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "When you reach 14th level, you partake of some of the true secrets of the Undying. On your turn, you can use a bonus action to regain hit points equal to 1d8 + your warlock level. Additionally, if you put a severed body part of yours back in place when you use this feature, the part reattaches.\n"
            "\n"
            "Once you use this feature, you can't use it again until you finish a short or long rest."
        )
        level = character.get_class_level(CharacterClass.WARLOCK)
        description += f"\nRight now: 1d8 + {level} hit points."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


@attr.dataclass
class WarlockTheUndyingLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(UndyingExpandedSpells())
        data.add_feature(AmongTheDead())


@attr.dataclass
class WarlockTheUndyingLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(DefyDeath())


@attr.dataclass
class WarlockTheUndyingLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(UndyingNature())


@attr.dataclass
class WarlockTheUndyingLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(IndestructibleLife())


class WarlockTheUndyingCustomStarterClassArgs(WarlockCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=WarlockSubclass2014.THE_UNDYING.value,
            skills=skills,
        )


class WarlockTheUndyingMulticlassBuilder(WarlockMulticlassBuilder):

    def __init__(
        self,
        warlock_level_features: class_builder.BaseClassLevelFeatures,
        warlock_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            warlock_level_features=warlock_level_features,
            warlock_level=warlock_level,
            subclass=WarlockSubclass2014.THE_UNDYING.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=WarlockSubclass2014.THE_UNDYING,
    character_class=CharacterClass.WARLOCK,
    args_class=WarlockTheUndyingCustomStarterClassArgs,
    levels={
        3: WarlockTheUndyingLevel3,
        6: WarlockTheUndyingLevel6,
        10: WarlockTheUndyingLevel10,
        14: WarlockTheUndyingLevel14,
    },
)
