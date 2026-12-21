from rules.classes import CharacterClass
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
from engine.features.feature_text import Block, Facts, Option, Paragraph, Table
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
from content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


class ConquestSpells(Feature):
    def __init__(self):
        super().__init__(
            name="Oath of Conquest Spells", origin="Oath of Conquest Paladin Level 3"
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "From the Paladin level shown, you always have these spells prepared."
            ),
            Table(
                ("Paladin level", "Spells"),
                (
                    ("3", "Armor of Agathys, Command"),
                    ("5", "Hold Person, Spiritual Weapon"),
                    ("9", "Bestow Curse, Fear"),
                    ("13", "Dominate Beast, Stoneskin"),
                    ("17", "Cloudkill, Dominate Person"),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You gain oath spells at the Paladin levels listed. When you reach a Paladin level specified in the Oath of Conquest Spells table, you thereafter always have the listed spells prepared.\n"
            "Oath of Conquest Spells\n"
            "Paladin Level	Spells\n"
            "3	Armor of Agathys, Command\n"
            "5	Hold Person, Spiritual Weapon\n"
            "9	Bestow Curse, Fear\n"
            "13	Dominate Beast, Stoneskin\n"
            "17	Cloudkill, Dominate Person"
        )
        return description


class ConqueringPresence(Feature):
    def __init__(self):
        super().__init__(
            name="Channel Divinity: Conquering Presence",
            origin="Oath of Conquest Paladin Level 3",
            activation=FeatureActivation(
                action_type=ActionType.ACTION,
                duration=FeatureDuration(1, TimeUnit.MINUTE),
                range="30 Feet",
            ),
            usage_tags=["control"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Use Channel Divinity to exude a terrifying presence."),
            Facts(
                (
                    ("Action", "Action"),
                    (
                        "Target",
                        "Each creature of your choice you can see within 30 feet",
                    ),
                    ("Save", "Wisdom"),
                    ("Failed save", "Frightened of you for 1 minute"),
                    (
                        "Repeat save",
                        "At the end of each of its turns, ending the effect on itself on a success",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You can use your Channel Divinity to exude a terrifying presence. As an action, you force each creature of your choice that you can see within 30 feet of you to make a Wisdom saving throw. On a failed save, a creature becomes frightened of you for 1 minute. The frightened creature can repeat this saving throw at the end of each of its turns, ending the effect on itself on a success."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.AREA


class GuidedStrike(Feature):
    def __init__(self):
        super().__init__(
            name="Channel Divinity: Guided Strike",
            origin="Oath of Conquest Paladin Level 3",
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Use Channel Divinity to strike with supernatural accuracy."),
            Facts(
                (
                    ("Trigger", "You make an attack roll"),
                    ("Effect", "+10 to the roll"),
                    (
                        "Timing",
                        "After you see the roll, but before the DM says whether it hits or misses",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You can use your Channel Divinity to strike with supernatural accuracy. When you make an attack roll, you can use your Channel Divinity to gain a +10 bonus to the roll. You make this choice after you see the roll, but before the DM says whether the attack hits or misses."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class AuraOfConquest(Feature):
    def __init__(self):
        super().__init__(
            name="Aura of Conquest",
            origin="Oath of Conquest Paladin Level 7",
            activation=FeatureActivation(range="10 Feet (30 at 18th Level)"),
            usage_tags=["damage", "control"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("You constantly emanate a menacing aura."),
            Facts(
                (
                    (
                        "Area",
                        "10 feet from you in every direction (30 feet from Paladin level 18), not through Total Cover",
                    ),
                    ("Requirement", "You aren't Incapacitated"),
                )
            ),
            Option(
                "A creature Frightened of you",
                (
                    Facts(
                        (
                            ("Speed", "Reduced to 0 while in the aura"),
                            (
                                "Psychic damage",
                                "Half your Paladin level, if it starts its turn in the aura",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Starting at 7th level, you constantly emanate a menacing aura while you're not incapacitated. The aura extends 10 feet from you in every direction, but not through total cover.\n"
            "\n"
            "If a creature is frightened of you, its speed is reduced to 0 while in the aura, and that creature takes psychic damage equal to half your paladin level if it starts its turn there.\n"
            "\n"
            "At 18th level, the range of this aura increases to 30 feet."
        )
        level = character.get_class_level(CharacterClass.PALADIN)
        description += f"\nRight now: {level // 2} psychic damage, {'30' if level >= 18 else '10'}-foot aura."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.AREA


class AuraOfConquestExpansion(Feature):
    def __init__(self):
        super().__init__(
            name="Aura of Conquest Expansion",
            origin="Oath of Conquest Paladin Level 18",
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Aura of Conquest range", "30 feet"),))]

    def get_description(self, character: CharacterView) -> str:
        description = "The range of your Aura of Conquest increases to 30 feet."
        return description


class ScornfulRebuke(Feature):
    def __init__(self):
        super().__init__(
            name="Scornful Rebuke",
            origin="Oath of Conquest Paladin Level 15",
            usage_tags=["damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Those who dare to strike you are psychically punished for their audacity."
            ),
            Facts(
                (
                    ("Trigger", "A creature hits you with an attack"),
                    (
                        "Psychic damage",
                        "Charisma modifier (minimum 1), to that creature",
                    ),
                    ("Requirement", "You aren't Incapacitated"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Starting at 15th level, those who dare to strike you are psychically punished for their audacity. Whenever a creature hits you with an attack, that creature takes psychic damage equal to your Charisma modifier (minimum of 1 hp) if you're not incapacitated."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class InvincibleConqueror(Feature):
    def __init__(self):
        super().__init__(
            name="Invincible Conqueror",
            origin="Oath of Conquest Paladin Level 20",
            activation=FeatureActivation(
                action_type=ActionType.ACTION,
                duration=FeatureDuration(1, TimeUnit.MINUTE),
            ),
            usage_tags=["buff"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Action", "Action"),
                    ("Duration", "1 minute"),
                    ("Resistance", "All damage"),
                    (
                        "Extra attack",
                        "One more attack when you take the Attack action on your turn",
                    ),
                    ("Critical", "Melee weapon attacks crit on 19 or 20"),
                    ("Limit", "Once per long rest"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "At 20th level, you gain the ability to harness extraordinary martial prowess. As an action, you can magically become an avatar of conquest, gaining the following benefits for 1 minute:\n"
            "    * You have resistance to all damage.\n"
            "    * When you take the Attack action on your turn, you can make one additional attack as part of that action.\n"
            "    * Your melee weapon attacks score a critical hit on a roll of 19 or 20 on the d20.\n"
            "\n"
            "Once you use this feature, you can't use it again until you finish a long rest."
        )
        return description


@attr.dataclass
class PaladinConquestLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ConquestSpells())
        data.add_feature(ConqueringPresence())
        data.add_feature(GuidedStrike())
        data.add_spell(Spells.ArmorOfAgathys)
        data.add_spell(Spells.Command)


@attr.dataclass
class PaladinConquestLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.HoldPerson)
        data.add_spell(Spells.SpiritualWeapon)


@attr.dataclass
class PaladinConquestLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(AuraOfConquest())


@attr.dataclass
class PaladinConquestLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.BestowCurse)
        data.add_spell(Spells.Fear)


@attr.dataclass
class PaladinConquestLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DominateBeast)
        data.add_spell(Spells.Stoneskin)


@attr.dataclass
class PaladinConquestLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ScornfulRebuke())


@attr.dataclass
class PaladinConquestLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Cloudkill)
        data.add_spell(Spells.DominatePerson)


@attr.dataclass
class PaladinConquestLevel18(class_builder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            AuraOfConquestExpansion(),
            extends=AuraOfConquest,
        )


@attr.dataclass
class PaladinConquestLevel20(class_builder.SubclassLevel20):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(InvincibleConqueror())


class PaladinConquestCustomStarterClassArgs(PaladinCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=PaladinSubclass2014.CONQUEST.value,
            skills=skills,
        )


class PaladinConquestMulticlassBuilder(PaladinMulticlassBuilder):

    def __init__(
        self,
        paladin_level_features: class_builder.BaseClassLevelFeatures,
        paladin_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            paladin_level_features=paladin_level_features,
            paladin_level=paladin_level,
            subclass=PaladinSubclass2014.CONQUEST.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=PaladinSubclass2014.CONQUEST,
    character_class=CharacterClass.PALADIN,
    args_class=PaladinConquestCustomStarterClassArgs,
    levels={
        3: PaladinConquestLevel3,
        5: PaladinConquestLevel5,
        7: PaladinConquestLevel7,
        9: PaladinConquestLevel9,
        13: PaladinConquestLevel13,
        15: PaladinConquestLevel15,
        17: PaladinConquestLevel17,
        18: PaladinConquestLevel18,
        20: PaladinConquestLevel20,
    },
)
