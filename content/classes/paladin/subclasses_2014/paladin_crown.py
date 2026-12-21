from engine.features.feature import (
    Feature,
    FeatureActivation,
    ActionType,
    RegainedOn,
    FeatureUses,
    FeatureTarget,
    FeatureDuration,
    TimeUnit,
)
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph, Table
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.paladin.paladin import (
    PaladinMulticlassBuilder,
    PaladinCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import PaladinSubclass2014, CharacterClass
from rules.abilities import Skill
from content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


class CrownSpells(Feature):
    def __init__(self):
        super().__init__(
            name="Oath of the Crown Spells", origin="Oath of the Crown Paladin Level 3"
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "From the Paladin level shown, you always have these spells prepared."
            ),
            Table(
                ("Paladin level", "Spells"),
                (
                    ("3", "Command, Compelled Duel"),
                    ("5", "Warding Bond, Zone of Truth"),
                    ("9", "Aura of Vitality, Spirit Guardians"),
                    ("13", "Banishment, Guardian of Faith"),
                    ("17", "Circle of Power, Geas"),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You gain oath spells at the Paladin levels listed. When you reach a Paladin level specified in the Oath of the Crown Spells table, you thereafter always have the listed spells prepared.\n"
            "Oath of the Crown Spells\n"
            "Paladin Level\tSpells\n"
            "3\tCommand, Compelled Duel\n"
            "5\tWarding Bond, Zone of Truth\n"
            "9\tAura of Vitality, Spirit Guardians\n"
            "13\tBanishment, Guardian of Faith\n"
            "17\tCircle of Power, Geas"
        )
        return description


class ChampionChallenge(Feature):
    def __init__(self):
        super().__init__(
            name="Channel Divinity: Champion Challenge",
            origin="Oath of the Crown Paladin Level 3",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION, range="30 Feet"
            ),
            usage_tags=["control"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Use Channel Divinity to issue a challenge that compels other creatures to do battle with you."
            ),
            Facts(
                (
                    ("Action", "Bonus Action"),
                    (
                        "Target",
                        "Each creature of your choice you can see within 30 feet",
                    ),
                    ("Save", "Wisdom"),
                    (
                        "Failed save",
                        "It can't willingly move more than 30 feet away from you",
                    ),
                    (
                        "Ends",
                        "If you're Incapacitated or die, or the creature is more than 30 feet away from you",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You can use your Channel Divinity to issue a challenge that compels other creatures to do battle with you. As a bonus action, each creature of your choice that you can see within 30 feet of you must make a Wisdom saving throw. On a failed save, a creature can't willingly move more than 30 feet away from you. This effect ends on the creature if you are incapacitated or die or if the creature is more than 30 feet away from you."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class TurnTheTide(Feature):
    def __init__(self):
        super().__init__(
            name="Channel Divinity: Turn the Tide",
            origin="Oath of the Crown Paladin Level 3",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION, range="30 Feet"
            ),
            usage_tags=["heal"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Use Channel Divinity to bolster injured creatures."),
            Facts(
                (
                    ("Action", "Bonus Action"),
                    (
                        "Target",
                        "Each creature of your choice within 30 feet that can hear you and has no more than half its Hit Points",
                    ),
                    ("Healing", "1d6 + Charisma modifier (minimum 1) Hit Points"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You can use your Channel Divinity to bolster injured creatures. As a bonus action, each creature of your choice that can hear you within 30 feet of you regains hit points equal to 1d6 + your Charisma modifier (minimum of 1 hp) if it has no more than half of its hit points."
        description += f"\nRight now: 1d6 + {max(1, character.get_charisma_modifier())} hit points."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY


class DivineAllegiance(Feature):
    def __init__(self):
        super().__init__(
            name="Divine Allegiance",
            origin="Oath of the Crown Paladin Level 7",
            activation=FeatureActivation(
                action_type=ActionType.REACTION, range="5 Feet"
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Action", "Reaction"),
                    ("Trigger", "A creature within 5 feet of you takes damage"),
                    (
                        "Effect",
                        "That creature doesn't take the damage; you take it instead",
                    ),
                    (
                        "Limit",
                        "The damage to you can't be reduced or prevented in any way",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "When a creature within 5 feet of you takes damage, you can use your reaction to magically substitute your own health for that of the target creature, causing that creature not to take the damage. Instead, you take the damage. This damage to you can't be reduced or prevented in any way."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY


class UnyieldingSaint(Feature):
    def __init__(self):
        super().__init__(
            name="Unyielding Saint",
            origin="Oath of the Crown Paladin Level 15",
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Advantage",
                        "On saving throws to avoid becoming Paralyzed or Stunned",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You have advantage on saving throws to avoid becoming paralyzed or stunned."
        return description


class ExaltedChampion(Feature):
    def __init__(self):
        super().__init__(
            name="Exalted Champion",
            origin="Oath of the Crown Paladin Level 20",
            activation=FeatureActivation(
                action_type=ActionType.ACTION,
                duration=FeatureDuration(1, TimeUnit.HOUR),
                range="30 Feet",
            ),
            usage_tags=["buff"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Action", "Action"),
                    ("Duration", "1 hour; ends early if you're incapacitated or die"),
                    (
                        "Resistance",
                        "Bludgeoning, piercing and slashing damage from nonmagical weapons",
                    ),
                    (
                        "Allies",
                        "Allies within 30 feet have advantage on death saving throws",
                    ),
                    (
                        "Wisdom saves",
                        "You and allies within 30 feet have advantage on them",
                    ),
                    ("Limit", "Once per long rest"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your presence on the field of battle is an inspiration to those dedicated to your cause. You can use your action to gain the following benefits for 1 hour:\n"
            "    * You have resistance to bludgeoning, piercing, and slashing damage from nonmagical weapons.\n"
            "    * Your allies have advantage on death saving throws while within 30 feet of you.\n"
            "    * You have advantage on Wisdom saving throws, as do your allies within 30 feet of you.\n"
            "\n"
            "This effect ends early if you are incapacitated or die. Once you use this feature, you can't use it again until you finish a long rest."
        )
        return description


@attr.dataclass
class PaladinCrownLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(CrownSpells())
        data.add_feature(ChampionChallenge())
        data.add_feature(TurnTheTide())
        data.add_spell(Spells.Command)
        data.add_spell(Spells.CompelledDuel)


@attr.dataclass
class PaladinCrownLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.WardingBond)
        data.add_spell(Spells.ZoneOfTruth)


@attr.dataclass
class PaladinCrownLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(DivineAllegiance())


@attr.dataclass
class PaladinCrownLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.AuraOfVitality)
        data.add_spell(Spells.SpiritGuardians)


@attr.dataclass
class PaladinCrownLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Banishment)
        data.add_spell(Spells.GuardianOfFaith)


@attr.dataclass
class PaladinCrownLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(UnyieldingSaint())


@attr.dataclass
class PaladinCrownLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.CircleOfPower)
        data.add_spell(Spells.Geas)


@attr.dataclass
class PaladinCrownLevel20(class_builder.SubclassLevel20):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ExaltedChampion())


class PaladinCrownCustomStarterClassArgs(PaladinCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=PaladinSubclass2014.CROWN.value,
            skills=skills,
        )


class PaladinCrownMulticlassBuilder(PaladinMulticlassBuilder):

    def __init__(
        self,
        paladin_level_features: class_builder.BaseClassLevelFeatures,
        paladin_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            paladin_level_features=paladin_level_features,
            paladin_level=paladin_level,
            subclass=PaladinSubclass2014.CROWN.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=PaladinSubclass2014.CROWN,
    character_class=CharacterClass.PALADIN,
    args_class=PaladinCrownCustomStarterClassArgs,
    levels={
        3: PaladinCrownLevel3,
        5: PaladinCrownLevel5,
        7: PaladinCrownLevel7,
        9: PaladinCrownLevel9,
        13: PaladinCrownLevel13,
        15: PaladinCrownLevel15,
        17: PaladinCrownLevel17,
        20: PaladinCrownLevel20,
    },
)
