from engine.features.feature import (
    Feature,
    FeatureActivation,
    ActionType,
    FeatureTarget,
    FeatureDuration,
    TimeUnit,
    FeatureTrigger,
)
from engine.features.improvements import DamageImmunity, DamageResistance, GrantLanguage
from rules.abilities import Ability
from rules.classes import CharacterClass
from rules.damage import DamageType
from rules.creatures import Language
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Option, Paragraph, dc_formula
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.sorcerer.sorcerer import (
    SorcererMulticlassBuilder,
    SorcererCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import SorcererSubclass2014
from rules.abilities import Skill
from engine.spells.spell_list import SpellPick


class WindSpeaker(Feature):
    def __init__(self):
        super().__init__(
            name="Wind Speaker",
            origin="Storm Sorcery Sorcerer Level 3",
            trigger=FeatureTrigger.PASSIVE,
        )
        self._language = GrantLanguage(Language.PRIMORDIAL)

    def apply(self, ledger_writer: LedgerWriter):
        self._language.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("The arcane magic you command is infused with elemental air."),
            Facts(
                (
                    ("Language", "Speak, read and write Primordial"),
                    (
                        "Dialects",
                        "You understand and are understood by speakers of Aquan, Auran, Ignan and Terran",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "The arcane magic you command is infused with elemental air. You can speak, read, and write Primordial. Knowing this language allows you to understand and be understood by those who speak its dialects: Aquan, Auran, Ignan, and Terran."
        return description


class TempestuousMagic(Feature):
    def __init__(self):
        super().__init__(
            name="Tempestuous Magic",
            origin="Storm Sorcery Sorcerer Level 3",
            activation=FeatureActivation(action_type=ActionType.BONUS_ACTION),
            usage_tags=["utility"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Action", "Bonus Action on your turn"),
                    (
                        "Timing",
                        "Immediately before or after you cast a level 1+ spell",
                    ),
                    (
                        "Effect",
                        "Whirling gusts surround you; fly up to 10 feet without provoking Opportunity Attacks",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You can use a bonus action on your turn to cause whirling gusts of elemental air to briefly surround you, immediately before or after you cast a spell of 1st level or higher. Doing so allows you to fly up to 10 feet without provoking opportunity attacks."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class HeartOfTheStorm(Feature):
    def __init__(self):
        super().__init__(
            name="Heart of the Storm",
            origin="Storm Sorcery Sorcerer Level 6",
            activation=FeatureActivation(range="10 Feet"),
            usage_tags=["damage", "buff"],
        )
        self._resistances = [
            DamageResistance(DamageType.LIGHTNING),
            DamageResistance(DamageType.THUNDER),
        ]

    def apply(self, ledger_writer: LedgerWriter):
        for resistance in self._resistances:
            resistance.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts((("Resistance", "Lightning and Thunder damage"),)),
            Option(
                "Stormy eruption",
                (
                    Facts(
                        (
                            (
                                "Trigger",
                                "You start casting a level 1+ spell that deals Lightning or Thunder damage",
                            ),
                            (
                                "Target",
                                "Creatures of your choice you can see within 10 feet",
                            ),
                            (
                                "Damage",
                                "Half your Sorcerer level, Lightning or Thunder (choose each time)",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You gain resistance to lightning and thunder damage. In addition, whenever you start casting a spell of 1st level or higher that deals lightning or thunder damage, stormy magic erupts from you. This eruption causes creatures of your choice that you can see within 10 feet of you to take lightning or thunder damage (choose each time this ability activates) equal to half your sorcerer level."
        level = character.get_class_level(CharacterClass.SORCERER)
        description += f"\nRight now: {level // 2} lightning or thunder damage."
        return description


class StormGuide(Feature):
    def __init__(self):
        super().__init__(
            name="Storm Guide",
            origin="Storm Sorcery Sorcerer Level 6",
            activation=FeatureActivation(
                action_type=ActionType.ACTION, range="100 Feet", range_shape="Radius"
            ),
            usage_tags=["utility"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Rain",
                        "Action: stop rain falling in a 20-foot-radius sphere centered on you; end it as a bonus action",
                    ),
                    (
                        "Wind",
                        "Bonus action each round: choose the wind's direction in a 100-foot-radius sphere around you until the end of your next turn (not its speed)",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You gain the ability to subtly control the weather around you.\n"
            "If it is raining, you can use an action to cause the rain to stop falling in a 20-foot-radius sphere centered on you. You can end this effect as a bonus action.\n"
            "If it is windy, you can use a bonus action each round to choose the direction that the wind blows in a 100-foot-radius sphere centered on you. The wind blows in that direction until the end of your next turn. This feature doesn't alter the speed of the wind."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.AREA


class StormsFury(Feature):
    def __init__(self):
        super().__init__(
            name="Storm's Fury",
            origin="Storm Sorcery Sorcerer Level 14",
            activation=FeatureActivation(
                action_type=ActionType.REACTION, range="20 Feet"
            ),
            usage_tags=["damage", "control"],
        )

    def calculate_dc(self, character: CharacterView) -> int:
        return character.calculate_difficulty_class_for_ability(Ability.CHARISMA)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Action", "Reaction"),
                    ("Trigger", "You're hit by a melee attack"),
                    ("Lightning damage", "Your Sorcerer level, to the attacker"),
                    ("Save", f"Strength, DC {dc_formula(Ability.CHARISMA)}"),
                    (
                        "Failed save",
                        "The attacker is pushed in a straight line up to 20 feet away from you",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "When you are hit by a melee attack, you can use your reaction to deal lightning damage to the attacker. The damage equals your sorcerer level. The attacker must also make a Strength saving throw against your sorcerer spell save DC. On a failed save, the attacker is pushed in a straight line up to 20 feet away from you."
        level = character.get_class_level(CharacterClass.SORCERER)
        description += f"\nRight now: {level} lightning damage, save DC {self.calculate_dc(character)}."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class WindSoul(Feature):
    def __init__(self):
        super().__init__(
            name="Wind Soul",
            origin="Storm Sorcery Sorcerer Level 18",
            activation=FeatureActivation(
                action_type=ActionType.ACTION,
                duration=FeatureDuration(1, TimeUnit.HOUR),
                range="30 Feet",
            ),
            usage_tags=["utility", "buff"],
        )
        self._immunities = [
            DamageImmunity(DamageType.LIGHTNING),
            DamageImmunity(DamageType.THUNDER),
        ]

    def apply(self, ledger_writer: LedgerWriter):
        for immunity in self._immunities:
            immunity.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Immunity", "Lightning and Thunder damage"),
                    ("Fly Speed", "60 feet (magical)"),
                )
            ),
            Option(
                "Share flight",
                (
                    Facts(
                        (
                            ("Action", "Action"),
                            (
                                "Target",
                                "Up to 3 + Charisma modifier creatures within 30 feet",
                            ),
                            (
                                "Effect",
                                "They gain a magical Fly Speed of 30 feet; yours drops to 30 feet",
                            ),
                            ("Duration", "1 hour"),
                            ("Recharge", "Once per Short or Long Rest"),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You gain immunity to lightning and thunder damage.\n"
            "You also gain a magical flying speed of 60 feet. As an action, you can reduce your flying speed to 30 feet for 1 hour and choose a number of creatures within 30 feet of you equal to 3 + your Charisma modifier. The chosen creatures gain a magical flying speed of 30 feet for 1 hour. Once you reduce your flying speed in this way, you can't do so again until you finish a short or long rest."
        )
        description += (
            f"\nRight now: up to {3 + character.get_charisma_modifier()} creatures."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY


@attr.dataclass
class SorcererStormSorceryLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WindSpeaker())
        data.add_feature(TempestuousMagic())


@attr.dataclass
class SorcererStormSorceryLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(HeartOfTheStorm())
        data.add_feature(StormGuide())


@attr.dataclass
class SorcererStormSorceryLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(StormsFury())


@attr.dataclass
class SorcererStormSorceryLevel18(class_builder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WindSoul())


class SorcererStormSorceryCustomStarterClassArgs(SorcererCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=SorcererSubclass2014.STORM.value,
            skills=skills,
        )


class SorcererStormSorceryMulticlassBuilder(SorcererMulticlassBuilder):

    def __init__(
        self,
        sorcerer_level_features: class_builder.BaseClassLevelFeatures,
        sorcerer_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            sorcerer_level_features=sorcerer_level_features,
            sorcerer_level=sorcerer_level,
            subclass=SorcererSubclass2014.STORM.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=SorcererSubclass2014.STORM,
    character_class=CharacterClass.SORCERER,
    args_class=SorcererStormSorceryCustomStarterClassArgs,
    levels={
        3: SorcererStormSorceryLevel3,
        6: SorcererStormSorceryLevel6,
        14: SorcererStormSorceryLevel14,
        18: SorcererStormSorceryLevel18,
    },
)
