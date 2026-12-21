from rules.classes import CharacterClass
from rules.abilities import Ability
from engine.features.feature import (
    Feature,
    FeatureUses,
    FeatureActivation,
    ActionType,
    RegainedOn,
    FeatureDuration,
    TimeUnit,
)
from engine.features.improvements import InitiativeProficiency
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph, Table, dc_formula
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.paladin.paladin import (
    PaladinMulticlassBuilder,
    PaladinCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import PaladinSubclass2014
from rules.abilities import Skill
from content.classes.paladin import paladin_features
from content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


class WatchersSpells(Feature):
    def __init__(self):
        super().__init__(
            name="Oath of the Watchers Spells",
            origin="Oath of the Watchers Paladin Level 3",
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "From the Paladin level shown, you always have these spells prepared."
            ),
            Table(
                ("Paladin level", "Spells"),
                (
                    ("3", "Alarm, Detect Magic"),
                    ("5", "Moonbeam, See Invisibility"),
                    ("9", "Counterspell, Nondetection"),
                    ("13", "Aura of Purity, Banishment"),
                    ("17", "Hold Monster, Scrying"),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You gain oath spells at the Paladin levels listed. When you reach a Paladin level specified in the Oath of the Watchers Spells table, you thereafter always have the listed spells prepared.\n"
            "Oath of the Watchers Spells\n"
            "Paladin Level\tSpells\n"
            "3\tAlarm, Detect Magic\n"
            "5\tMoonbeam, See Invisibility\n"
            "9\tCounterspell, Nondetection\n"
            "13\tAura of Purity, Banishment\n"
            "17\tHold Monster, Scrying"
        )
        return description


class WatchersWill(Feature):
    def __init__(self):
        super().__init__(
            name="Channel Divinity: Watcher's Will",
            origin="Oath of the Watchers Paladin Level 3",
            activation=FeatureActivation(
                action_type=ActionType.ACTION,
                duration=FeatureDuration(1, TimeUnit.MINUTE),
                range="30 Feet",
            ),
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Use Channel Divinity to invest your presence with the warding power of your faith."
            ),
            Facts(
                (
                    ("Action", "Action"),
                    (
                        "Target",
                        "You, plus up to Charisma modifier (minimum one) creatures you can see within 30 feet",
                    ),
                    (
                        "Effect",
                        "Advantage on Intelligence, Wisdom and Charisma saving throws",
                    ),
                    ("Duration", "1 minute"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You can use your Channel Divinity to invest your presence with the warding power of your faith. As an action, you can choose a number of creatures you can see within 30 feet of you, up to a number equal to your Charisma modifier (minimum of one creature). For 1 minute, you and the chosen creatures have advantage on Intelligence, Wisdom, and Charisma saving throws."
        description += (
            f"\nRight now: up to {max(1, character.get_charisma_modifier())} creatures."
        )
        return description


class AbjureTheExtraplanar(Feature):
    def __init__(self):
        super().__init__(
            name="Channel Divinity: Abjure the Extraplanar",
            origin="Oath of the Watchers Paladin Level 3",
            activation=FeatureActivation(
                action_type=ActionType.ACTION,
                duration=FeatureDuration(
                    1, TimeUnit.MINUTE, or_until="Until Takes Damage"
                ),
                range="30 Feet",
            ),
            usage_tags=["control"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Use Channel Divinity to castigate unworldly beings."),
            Facts(
                (
                    ("Action", "Action, presenting your holy symbol"),
                    ("Range", "30 feet"),
                    (
                        "Target",
                        "Each aberration, celestial, elemental, fey or fiend that can hear you",
                    ),
                    (
                        "Save",
                        f"Wisdom save against your spell save DC ({dc_formula(Ability.CHARISMA)})",
                    ),
                    ("Failed", "Turned for 1 minute or until it takes damage"),
                    (
                        "Turned",
                        "It moves as far from you as it can and can't willingly end its move within 30 feet of you. Its action can only be Dash or escaping something that stops it moving (Dodge if it can't move).",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You can use your Channel Divinity to castigate unworldly beings. As an action, you present your holy symbol and each aberration, celestial, elemental, fey, or fiend within 30 feet of you that can hear you must make a Wisdom saving throw. On a failed save, the creature is turned for 1 minute or until it takes damage.\n"
            "\n"
            "A turned creature must spend its turns trying to move as far away from you as it can, and it can't willingly end its move in a space within 30 feet of you. For its action, it can use only the Dash action or try to escape from an effect that prevents it from moving. If there's nowhere to move, the creature can take the Dodge action."
        )
        return description


class AuraOfTheSentinel(Feature):
    def __init__(self):
        super().__init__(
            name="Aura of the Sentinel",
            origin="Oath of the Watchers Paladin Level 7",
            activation=FeatureActivation(range="10 Feet (30 at 18th Level)"),
            usage_tags=["buff"],
        )

    def apply(self, ledger_writer: LedgerWriter):
        InitiativeProficiency().apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("You emit an aura of alertness."),
            Facts(
                (
                    ("Area", "10 feet (30 feet from Paladin level 18)"),
                    ("Requirement", "You aren't Incapacitated"),
                    (
                        "Effect",
                        "When you and any creatures of your choice in the aura roll Initiative, you all add your Proficiency Bonus to it",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You emit an aura of alertness while you aren't incapacitated. When you and any creatures of your choice within 10 feet of you roll initiative, you all gain a bonus to initiative equal to your proficiency bonus.\n"
            "\n"
            "At 18th level, the range of this aura increases to 30 feet."
        )
        level = character.get_class_level(CharacterClass.PALADIN)
        description += f"\nRight now: +{character.get_proficiency_bonus()} to initiative, {'30' if level >= 18 else '10'}-foot aura."
        return description


class AuraOfTheSentinelExpansion(Feature):
    def __init__(self):
        super().__init__(
            name="Aura of the Sentinel Expansion",
            origin="Oath of the Watchers Paladin Level 18",
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Aura of the Sentinel range", "30 feet"),))]

    def get_description(self, character: CharacterView) -> str:
        description = "The range of your Aura of the Sentinel increases to 30 feet."
        return description


class VigilantRebuke(Feature):
    def __init__(self):
        super().__init__(
            name="Vigilant Rebuke",
            origin="Oath of the Watchers Paladin Level 15",
            activation=FeatureActivation(
                action_type=ActionType.REACTION, range="30 Feet"
            ),
            usage_tags=["damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Chastise anyone who dares wield beguilements against you and your wards."
            ),
            Facts(
                (
                    ("Action", "Reaction"),
                    (
                        "Trigger",
                        "You or a creature you can see within 30 feet succeeds on an Intelligence, Wisdom or Charisma saving throw",
                    ),
                    (
                        "Force damage",
                        "2d8 + Charisma modifier, to the creature that forced the save",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You've learned how to chastise anyone who dares wield beguilements against you and your wards. Whenever you or a creature you can see within 30 feet of you succeeds on an Intelligence, a Wisdom, or a Charisma saving throw, you can use your reaction to deal 2d8 + your Charisma modifier force damage to the creature that forced the saving throw."
        return description


class MortalBulwark(Feature):
    def __init__(self):
        super().__init__(
            name="Mortal Bulwark",
            origin="Oath of the Watchers Paladin Level 20",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION,
                duration=FeatureDuration(1, TimeUnit.MINUTE),
                range="120 Feet (Truesight)",
            ),
            usage_tags=["buff", "control"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-long-rest box is in the panel below.
        return [
            Paragraph("Manifest divine power in defense of the mortal realms."),
            Facts(
                (
                    ("Action", "Bonus Action"),
                    ("Duration", "1 minute"),
                    (
                        "Recharge",
                        "Once per long rest, or expend a 5th-level spell slot",
                    ),
                    ("Truesight", "120 feet"),
                    (
                        "Advantage",
                        "On attack rolls against aberrations, celestials, elementals, fey and fiends",
                    ),
                    (
                        "Banish",
                        f"When you hit and damage a creature, it makes a Charisma save against your spell save DC ({dc_formula(Ability.CHARISMA)}). Failed: banished to its native plane if it's not there. Succeeded: it can't be banished this way for 24 hours.",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You manifest a spark of divine power in defense of the mortal realms. As a bonus action, you gain the following benefits for 1 minute:\n"
            "    * You gain truesight with a range of 120 feet.\n"
            "    * You have advantage on attack rolls against aberrations, celestials, elementals, fey, and fiends.\n"
            "    * When you hit a creature with an attack roll and deal damage to it, you can also force it to make a Charisma saving throw against your spell save DC. On a failed save, the creature is magically banished to its native plane of existence if it's currently not there. On a successful save, the creature can't be banished by this feature for 24 hours.\n"
            "\n"
            "Once you use this bonus action, you can't use it again until you finish a long rest, unless you expend a 5th-level spell slot to use it again."
        )
        return description


@attr.dataclass
class PaladinWatchersLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WatchersSpells())
        data.add_feature(
            WatchersWill(),
            extends=paladin_features.ChannelDivinity,
        )
        data.add_feature(
            AbjureTheExtraplanar(),
            extends=paladin_features.ChannelDivinity,
        )
        data.add_spell(Spells.DetectMagic)
        data.add_spell(Spells.Alarm)


@attr.dataclass
class PaladinWatchersLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Moonbeam)
        data.add_spell(Spells.SeeInvisibility)


@attr.dataclass
class PaladinWatchersLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(AuraOfTheSentinel())


@attr.dataclass
class PaladinWatchersLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Counterspell)
        data.add_spell(Spells.Nondetection)


@attr.dataclass
class PaladinWatchersLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.AuraOfPurity)
        data.add_spell(Spells.Banishment)


@attr.dataclass
class PaladinWatchersLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(VigilantRebuke())


@attr.dataclass
class PaladinWatchersLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.HoldMonster)
        data.add_spell(Spells.Scrying)


@attr.dataclass
class PaladinWatchersLevel18(class_builder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            AuraOfTheSentinelExpansion(),
            extends=AuraOfTheSentinel,
        )


@attr.dataclass
class PaladinWatchersLevel20(class_builder.SubclassLevel20):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(MortalBulwark())


class PaladinWatchersCustomStarterClassArgs(PaladinCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=PaladinSubclass2014.WATCHERS.value,
            skills=skills,
        )


class PaladinWatchersMulticlassBuilder(PaladinMulticlassBuilder):

    def __init__(
        self,
        paladin_level_features: class_builder.BaseClassLevelFeatures,
        paladin_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            paladin_level_features=paladin_level_features,
            paladin_level=paladin_level,
            subclass=PaladinSubclass2014.WATCHERS.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=PaladinSubclass2014.WATCHERS,
    character_class=CharacterClass.PALADIN,
    args_class=PaladinWatchersCustomStarterClassArgs,
    levels={
        3: PaladinWatchersLevel3,
        5: PaladinWatchersLevel5,
        7: PaladinWatchersLevel7,
        9: PaladinWatchersLevel9,
        13: PaladinWatchersLevel13,
        15: PaladinWatchersLevel15,
        17: PaladinWatchersLevel17,
        18: PaladinWatchersLevel18,
        20: PaladinWatchersLevel20,
    },
)
