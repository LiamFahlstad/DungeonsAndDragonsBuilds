from rules.abilities import Ability
from engine.features.feature import (
    Feature,
    FeatureActivation,
    ActionType,
    FeatureTarget,
    FeatureDuration,
    TimeUnit,
)
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Option, Paragraph, dc_formula
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.monk.monk import MonkMulticlassBuilder, MonkCustomStarterClassArgs
from engine.character.grants import Grants
from rules.abilities import Ability, Skill
from rules.classes import MonkSubclass2014, CharacterClass
from engine.spells.spell_list import SpellPick


class ArmsOfTheAstralSelf(Feature):
    def __init__(self):
        super().__init__(
            name="Arms of the Astral Self",
            origin="Way of the Astral Self Monk Level 3",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION,
                duration=FeatureDuration(10, TimeUnit.MINUTE),
                range="10 Feet",
            ),
            usage_tags=["damage", "buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Summon the spectral arms of your astral self."),
            Facts(
                (
                    ("Action", "Bonus Action"),
                    ("Cost", "1 ki point"),
                    (
                        "When summoned",
                        f"Each creature of your choice you can see within 10 feet makes a Dexterity save ({dc_formula(Ability.WISDOM)}) or takes Force damage equal to two rolls of your Martial Arts die",
                    ),
                    (
                        "Duration",
                        "10 minutes; ends early if you're Incapacitated or die",
                    ),
                )
            ),
            Option(
                "While the arms are present",
                (
                    Facts(
                        (
                            (
                                "Strength",
                                "Use your Wisdom modifier instead of Strength for Strength checks and saving throws",
                            ),
                            (
                                "Unarmed strikes",
                                "Make them with the arms. On your turn their reach is 5 feet greater, they can use Wisdom instead of Strength or Dexterity for attack and damage rolls, and they deal Force damage.",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "At 3rd level, your mastery of your ki allows you to summon a portion of your astral self. As a bonus action, you can spend 1 ki point to summon the arms of your astral self. When you do so, each creature of your choice that you can see within 10 feet of you must succeed on a Dexterity saving throw or take force damage equal to two rolls of your Martial Arts die.\n"
            "\n"
            "For 10 minutes, these spectral arms hover near your shoulders or surround your arms (your choice). You determine the arms' appearance, and they vanish early if you are incapacitated or die.\n"
            "\n"
            "While the spectral arms are present, you gain the following benefits:\n"
            "    * You can use your Wisdom modifier in place of your Strength modifier when making Strength checks and Strength saving throws.\n"
            "    * You can use the spectral arms to make unarmed strikes.\n"
            "    * When you make an unarmed strike with the arms on your turn, your reach for it is 5 feet greater than normal.\n"
            "    * The unarmed strikes you make with the arms can use your Wisdom modifier in place of your Strength or Dexterity modifier for the attack and damage rolls, and their damage type is force."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.AREA


class VisageOfTheAstralSelf(Feature):
    def __init__(self):
        super().__init__(
            name="Visage of the Astral Self",
            origin="Way of the Astral Self Monk Level 6",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION,
                duration=FeatureDuration(10, TimeUnit.MINUTE),
            ),
            usage_tags=["buff", "utility"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("A spectral visage covers your face like a helmet or mask."),
            Facts(
                (
                    (
                        "Action",
                        "Bonus Action, or as part of the bonus action for Arms of the Astral Self",
                    ),
                    ("Cost", "1 ki point"),
                    (
                        "Duration",
                        "10 minutes; ends early if you're incapacitated or die",
                    ),
                    (
                        "Astral Sight",
                        "See normally in magical and nonmagical darkness to 120 feet",
                    ),
                    (
                        "Wisdom of the Spirit",
                        "Advantage on Wisdom (Insight) and Charisma (Intimidation) checks",
                    ),
                    (
                        "Word of the Spirit",
                        "Speak so only one creature you can see within 60 feet hears you, or amplify your voice to 600 feet",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "When you reach 6th level, you can summon the visage of your astral self. As a bonus action, or as part of the bonus action you take to activate Arms of the Astral Self, you can spend 1 ki point to summon this visage for 10 minutes. It vanishes early if you are incapacitated or die.\n"
            "\n"
            "The spectral visage covers your face like a helmet or mask. You determine its appearance.\n"
            "\n"
            "While the spectral visage is present, you gain the following benefits.\n"
            "\n"
            "Astral Sight. You can see normally in darkness, both magical and nonmagical, to a distance of 120 feet.\n"
            "\n"
            "Wisdom of the Spirit. You have advantage on Wisdom (Insight) and Charisma (Intimidation) checks.\n"
            "\n"
            "Word of the Spirit. When you speak, you can direct your words to a creature of your choice that you can see within 60 feet of you, making it so only that creature can hear you. Alternatively, you can amplify your voice so that all creatures within 600 feet can hear you."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class BodyOfTheAstralSelf(Feature):
    def __init__(self):
        super().__init__(
            name="Body of the Astral Self",
            origin="Way of the Astral Self Monk Level 11",
            usage_tags=["damage", "buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "With both your astral arms and visage summoned, your astral body can appear like a suit of armor (no action required)."
            ),
            Facts(
                (
                    (
                        "Deflect Energy",
                        "Reaction when you take acid, cold, fire, force, lightning or thunder damage: reduce it by 1d10 + Wisdom modifier (minimum 1)",
                    ),
                    (
                        "Empowered Arms",
                        "Once on each of your turns, when you hit with the Arms of the Astral Self, deal extra damage equal to your Martial Arts die",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Starting at 11th level, when you have both your astral arms and visage summoned, you can cause the body of your astral self to appear (no action required). This spectral body covers your physical form like a suit of armor, connecting with the arms and visage. You determine its appearance.\n"
            "\n"
            "While the spectral body is present, you gain the following benefits.\n"
            "\n"
            "Deflect Energy. When you take acid, cold, fire, force, lightning, or thunder damage, you can use your reaction to deflect it. When you do so, the damage you take is reduced by 1d10 + your Wisdom modifier (minimum reduction of 1).\n"
            "\n"
            "Empowered Arms. Once on each of your turns when you hit a target with the Arms of the Astral Self, you can deal extra damage to the target equal to your Martial Arts die."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class AwakenedAstralSelf(Feature):
    def __init__(self):
        super().__init__(
            name="Awakened Astral Self",
            origin="Way of the Astral Self Monk Level 17",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION,
                duration=FeatureDuration(10, TimeUnit.MINUTE),
            ),
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Action", "Bonus Action"),
                    (
                        "Cost",
                        "5 ki points: summon your astral arms, visage and body and awaken them",
                    ),
                    (
                        "Duration",
                        "10 minutes; ends early if you're incapacitated or die",
                    ),
                    ("Armor of the Spirit", "+2 to AC"),
                    (
                        "Astral Barrage",
                        "When Extra Attack lets you attack twice, attack three times instead if all the attacks use your astral arms",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Starting at 17th level, your connection to your astral self is complete, allowing you to unleash its full potential. As a bonus action, you can spend 5 ki points to summon the arms, visage, and body of your astral self and awaken it for 10 minutes. This awakening ends early if you are incapacitated or die.\n"
            "\n"
            "While your astral self is awakened, you gain the following benefits.\n"
            "\n"
            "Armor of the Spirit. You gain a +2 bonus to Armor Class.\n"
            "\n"
            "Astral Barrage. Whenever you use the Extra Attack feature to attack twice, you can instead attack three times if all the attacks are made with your astral arms."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


@attr.dataclass
class MonkAstralSelfLevel3(class_builder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ArmsOfTheAstralSelf())


@attr.dataclass
class MonkAstralSelfLevel6(class_builder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            VisageOfTheAstralSelf(),
            extends=ArmsOfTheAstralSelf,
        )


@attr.dataclass
class MonkAstralSelfLevel11(class_builder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(BodyOfTheAstralSelf())


@attr.dataclass
class MonkAstralSelfLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(AwakenedAstralSelf())


class MonkAstralSelfCustomStarterClassArgs(MonkCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
        monk_level: int,
        unarmed_strike: Ability,
    ):
        super().__init__(
            subclass=MonkSubclass2014.ASTRAL_SELF.value,
            skills=skills,
            monk_level=monk_level,
            unarmed_strike=unarmed_strike,
        )


class MonkAstralSelfMulticlassBuilder(MonkMulticlassBuilder):

    def __init__(
        self,
        monk_level_features: class_builder.BaseClassLevelFeatures,
        monk_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            monk_level_features=monk_level_features,
            monk_level=monk_level,
            subclass=MonkSubclass2014.ASTRAL_SELF.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=MonkSubclass2014.ASTRAL_SELF,
    character_class=CharacterClass.MONK,
    args_class=MonkAstralSelfCustomStarterClassArgs,
    levels={
        3: MonkAstralSelfLevel3,
        6: MonkAstralSelfLevel6,
        11: MonkAstralSelfLevel11,
        17: MonkAstralSelfLevel17,
    },
)
