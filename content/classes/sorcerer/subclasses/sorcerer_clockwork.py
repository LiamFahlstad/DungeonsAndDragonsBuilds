from engine.features.feature import (
    Feature,
    FeatureUses,
    FeatureActivation,
    ActionType,
    RegainedOn,
    FeatureTarget,
    FeatureDuration,
    TimeUnit,
    FeatureTrigger,
)
from rules.numbers import MAX_ABILITY_MODIFIER
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Option, Paragraph, Table
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.sorcerer.sorcerer import (
    SorcererMulticlassBuilder,
    SorcererCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import SorcererSubclass, CharacterClass
from rules.abilities import Skill
from content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


class ClockworkSpells(Feature):
    def __init__(self):
        super().__init__(
            name="Clockwork Spells",
            origin="Clockwork Sorcerer Level 3",
            trigger=FeatureTrigger.PASSIVE,
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "From the Sorcerer level shown, you always have these spells prepared."
            ),
            Table(
                ("Sorcerer level", "Spells"),
                (
                    (
                        "3",
                        "Aid, Alarm, Lesser Restoration, Protection from Evil and Good",
                    ),
                    ("5", "Dispel Magic, Protection from Energy"),
                    ("7", "Freedom of Movement, Summon Construct"),
                    ("9", "Greater Restoration, Wall of Force"),
                ),
            ),
            Paragraph(
                "Choose or roll how your connection to order manifests while you cast your Sorcerer spells."
            ),
            Table(
                ("1d6", "Manifestation of Order"),
                (
                    ("1", "Spectral cogwheels hover behind you."),
                    ("2", "The hands of a clock spin in your eyes."),
                    ("3", "Your skin glows with a brassy sheen."),
                    (
                        "4",
                        "Floating equations and geometric objects overlay your body.",
                    ),
                    (
                        "5",
                        "Your Spellcasting Focus temporarily takes the form of a Tiny clockwork mechanism.",
                    ),
                    (
                        "6",
                        "The ticking of gears or ringing of a clock can be heard by you and those affected by your magic.",
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "When you reach a Sorcerer level specified in the Clockwork Spells table, you thereafter always have the listed spells prepared.\n"
            "Clockwork Spells\n"
            "Sorcerer Level	Spells\n"
            "3	Aid, Alarm, Lesser Restoration, Protection from Evil and Good\n"
            "5	Dispel Magic, Protection from Energy\n"
            "7	Freedom of Movement, Summon Construct\n"
            "9	Greater Restoration, Wall of Force\n"
            "In addition, consult the Manifestations of Order table and choose or randomly determine a way your connection to order manifests while you are casting any of your Sorcerer spells.\n"
            "Manifestations of Order\n"
            "1d6	Manifestation\n"
            "1	Spectral cogwheels hover behind you.\n"
            "2	The hands of a clock spin in your eyes.\n"
            "3	Your skin glows with a brassy sheen.\n"
            "4	Floating equations and geometric objects overlay your body.\n"
            "5	Your Spellcasting Focus temporarily takes the form of a Tiny clockwork mechanism.\n"
            "6	The ticking of gears or ringing of a clock can be heard by you and those affected by your magic."
        )
        return description


class RestoreBalance(Feature):
    def __init__(self):
        super().__init__(
            name="Restore Balance",
            origin="Clockwork Sorcerer Level 3",
            activation=FeatureActivation(
                action_type=ActionType.REACTION, range="60 Feet"
            ),
            uses=FeatureUses(
                max_uses=MAX_ABILITY_MODIFIER,
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: equal to your Charisma modifier.",
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Uses (Charisma modifier, minimum of once) are in the panel below.
        return [
            Paragraph("Equalize chaotic moments with the plane of absolute order."),
            Facts(
                (
                    ("Action", "Reaction"),
                    (
                        "Trigger",
                        "A creature you can see within 60 feet is about to roll a d20 with Advantage or Disadvantage",
                    ),
                    ("Effect", "The roll isn't affected by Advantage or Disadvantage"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your connection to the plane of absolute order allows you to equalize chaotic moments. When a creature you can see within 60 feet of yourself is about to roll a d20 with Advantage or Disadvantage, you can take a Reaction to prevent the roll from being affected by Advantage and Disadvantage.\n"
            "You can use this feature a number of times equal to your Charisma modifier (minimum of once), and you regain all expended uses when you finish a Long Rest."
        )
        return description

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.CREATURE

    def number_of_uses(self, character: CharacterView) -> int:
        return max(1, character.get_charisma_modifier())


class BastionOfLaw(Feature):
    def __init__(self):
        super().__init__(
            name="Bastion of Law",
            origin="Clockwork Sorcerer Level 6",
            activation=FeatureActivation(
                action_type=ActionType.ACTION,
                duration="Until Long Rest or Used Again",
                range="30 Feet",
            ),
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Ward a creature with a shimmering shield of order."),
            Facts(
                (
                    ("Action", "Magic action"),
                    ("Range", "30 feet"),
                    ("Target", "You or another creature you can see"),
                    ("Cost", "1 to 5 Sorcery Points; the ward holds that many d8s"),
                    (
                        "Effect",
                        "When the warded creature takes damage, it can expend and roll any number of the dice to reduce the damage by the total",
                    ),
                    (
                        "Duration",
                        "Until you finish a Long Rest or use this feature again",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You can tap into the grand equation of existence to imbue a creature with a shimmering shield of order. As a Magic action, you can expend 1 to 5 Sorcery Points to create a magical ward around yourself or another creature you can see within 30 feet of yourself. The ward is represented by a number of d8s equal to the number of Sorcery Points spent to create it. When the warded creature takes damage, it can expend a number of those dice, roll them, and reduce the damage taken by the total rolled on those dice.\n"
            "The ward lasts until you finish a Long Rest or until you use this feature again."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY


class TranceOfOrder(Feature):
    def __init__(self):
        super().__init__(
            name="Trance of Order",
            origin="Clockwork Sorcerer Level 14",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION,
                duration=FeatureDuration(1, TimeUnit.MINUTE),
            ),
            usage_tags=["buff"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-Long-Rest box is in the panel below.
        return [
            Paragraph(
                "Align your consciousness with the endless calculations of Mechanus."
            ),
            Facts(
                (
                    ("Action", "Bonus Action"),
                    ("Duration", "1 minute"),
                    (
                        "Defense",
                        "Attack rolls against you can't benefit from Advantage",
                    ),
                    ("D20 Tests", "Treat a d20 roll of 9 or lower as a 10"),
                    (
                        "Restore",
                        "Spend 5 Sorcery Points (no action required) to regain the use",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You gain the ability to align your consciousness with the endless calculations of Mechanus. As a Bonus Action, you can enter this state for 1 minute. For the duration, attack rolls against you can’t benefit from Advantage, and whenever you make a D20 Test, you can treat a roll of 9 or lower on the d20 as a 10.\n"
            "Once you use this feature, you can’t use it again until you finish a Long Rest unless you spend 5 Sorcery Points (no action required) to restore your use of it."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class ClockworkCavalcade(Feature):
    def __init__(self):
        super().__init__(
            name="Clockwork Cavalcade",
            origin="Clockwork Sorcerer Level 18",
            activation=FeatureActivation(
                action_type=ActionType.ACTION, range="30 Feet", range_shape="Cube"
            ),
            usage_tags=["heal", "control", "utility"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Summon spirits of order to expunge disorder around you."),
            Facts(
                (
                    ("Action", "Magic action"),
                    ("Area", "A 30-foot Cube originating from you"),
                    (
                        "Limit",
                        "Once per Long Rest; spend 7 Sorcery Points (no action required) to use it again",
                    ),
                )
            ),
            Option(
                "Effects in the Cube",
                (
                    Facts(
                        (
                            (
                                "Heal",
                                "Restore up to 100 Hit Points, divided as you choose among creatures of your choice",
                            ),
                            ("Repair", "Damaged objects entirely inside are repaired"),
                            (
                                "Dispel",
                                "Every spell of level 6 or lower ends on creatures and objects of your choice",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You momentarily summon spirits of order to expunge disorder around you. As a Magic action, you summon the spirits in a 30-foot Cube originating from you. The spirits look like modrons or other Constructs of your choice. The spirits are intangible and invulnerable, and they create the effects below within the Cube before vanishing. Once you use this action, you can’t use it again until you finish a Long Rest unless you spend 7 Sorcery Points (no action required) to restore your use of it.\n"
            "Heal. The spirits restore up to 100 Hit Points, divided as you choose among any number of creatures of your choice in the Cube.\n"
            "Repair. Any damaged objects entirely in the Cube are repaired instantly.\n"
            "Dispel. Every spell of level 6 and lower ends on creatures and objects of your choice in the Cube."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.AREA


@attr.dataclass
class SorcererClockworkLevel3(class_builder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ClockworkSpells())
        data.add_spell(Spells.Aid)
        data.add_spell(Spells.Alarm)
        data.add_spell(Spells.LesserRestoration)
        data.add_spell(Spells.ProtectionFromEvilAndGood)
        data.add_feature(RestoreBalance())


@attr.dataclass
class SorcererClockworkLevel5(class_builder.SubclassLevel5):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DispelMagic)
        data.add_spell(Spells.ProtectionFromEnergy)


@attr.dataclass
class SorcererClockworkLevel6(class_builder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(BastionOfLaw())


@attr.dataclass
class SorcererClockworkLevel7(class_builder.SubclassLevel7):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.FreedomOfMovement)
        data.add_spell(Spells.SummonConstruct)


@attr.dataclass
class SorcererClockworkLevel9(class_builder.SubclassLevel9):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.GreaterRestoration)
        data.add_spell(Spells.WallOfForce)


@attr.dataclass
class SorcererClockworkLevel14(class_builder.SubclassLevel14):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(TranceOfOrder())


@attr.dataclass
class SorcererClockworkLevel18(class_builder.SubclassLevel18):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ClockworkCavalcade())


class SorcererClockworkCustomStarterClassArgs(SorcererCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=SorcererSubclass.CLOCKWORK.value,
            skills=skills,
        )


class SorcererClockworkMulticlassBuilder(SorcererMulticlassBuilder):

    def __init__(
        self,
        sorcerer_level_features: class_builder.BaseClassLevelFeatures,
        sorcerer_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            sorcerer_level_features=sorcerer_level_features,
            sorcerer_level=sorcerer_level,
            subclass=SorcererSubclass.CLOCKWORK.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=SorcererSubclass.CLOCKWORK,
    character_class=CharacterClass.SORCERER,
    args_class=SorcererClockworkCustomStarterClassArgs,
    levels={
        3: SorcererClockworkLevel3,
        5: SorcererClockworkLevel5,
        6: SorcererClockworkLevel6,
        7: SorcererClockworkLevel7,
        9: SorcererClockworkLevel9,
        14: SorcererClockworkLevel14,
        18: SorcererClockworkLevel18,
    },
)
