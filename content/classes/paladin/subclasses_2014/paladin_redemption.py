from rules.classes import CharacterClass
from engine.features.feature import (
    Feature,
    FeatureActivation,
    ActionType,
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
from rules.classes import PaladinSubclass2014
from rules.abilities import Skill
from content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


class RedemptionSpells(Feature):
    def __init__(self):
        super().__init__(
            name="Oath of Redemption Spells",
            origin="Oath of Redemption Paladin Level 3",
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "From the Paladin level shown, you always have these spells prepared."
            ),
            Table(
                ("Paladin level", "Spells"),
                (
                    ("3", "Sanctuary, Sleep"),
                    ("5", "Calm Emotions, Hold Person"),
                    ("9", "Counterspell, Hypnotic Pattern"),
                    ("13", "Otiluke's Resilient Sphere, Stoneskin"),
                    ("17", "Hold Monster, Wall of Force"),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You gain oath spells at the Paladin levels listed. When you reach a Paladin level specified in the Oath of Redemption Spells table, you thereafter always have the listed spells prepared.\n"
            "Oath of Redemption Spells\n"
            "Paladin Level	Spells\n"
            "3	Sanctuary, Sleep\n"
            "5	Calm Emotions, Hold Person\n"
            "9	Counterspell, Hypnotic Pattern\n"
            "13	Otiluke's Resilient Sphere, Stoneskin\n"
            "17	Hold Monster, Wall of Force"
        )
        return description


class EmissaryOfPeace(Feature):
    def __init__(self):
        super().__init__(
            name="Channel Divinity: Emissary of Peace",
            origin="Oath of Redemption Paladin Level 3",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION,
                duration=FeatureDuration(10, TimeUnit.MINUTE),
            ),
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Use Channel Divinity to augment your presence with divine power."
            ),
            Facts(
                (
                    ("Action", "Bonus Action"),
                    ("Effect", "+5 to Charisma (Persuasion) checks"),
                    ("Duration", "10 minutes"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You can use your Channel Divinity to augment your presence with divine power. As a bonus action, you grant yourself a +5 bonus to Charisma (Persuasion) checks for the next 10 minutes."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class RebukeTheViolent(Feature):
    def __init__(self):
        super().__init__(
            name="Channel Divinity: Rebuke the Violent",
            origin="Oath of Redemption Paladin Level 3",
            activation=FeatureActivation(
                action_type=ActionType.REACTION, range="30 Feet"
            ),
            usage_tags=["damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Use Channel Divinity to rebuke those who use violence."),
            Facts(
                (
                    ("Action", "Reaction"),
                    (
                        "Trigger",
                        "Immediately after an attacker within 30 feet deals damage with an attack against a creature other than you",
                    ),
                    ("Save", "Wisdom, made by the attacker"),
                )
            ),
            Table(
                ("Failed save", "Successful save"),
                (
                    (
                        "Radiant damage equal to the damage it just dealt",
                        "Half as much damage",
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You can use your Channel Divinity to rebuke those who use violence. Immediately after an attacker within 30 feet of you deals damage with an attack against a creature other than you, you can use your reaction to force the attacker to make a Wisdom saving throw. On a failed save, the attacker takes radiant damage equal to the damage it just dealt. On a successful save, it takes half as much damage."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class AuraOfTheGuardian(Feature):
    def __init__(self):
        super().__init__(
            name="Aura of the Guardian",
            origin="Oath of Redemption Paladin Level 7",
            activation=FeatureActivation(
                action_type=ActionType.REACTION, range="10 Feet"
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Shield your allies from harm at the cost of your own health."),
            Facts(
                (
                    ("Action", "Reaction"),
                    ("Trigger", "A creature within 10 feet of you takes damage"),
                    ("Effect", "You magically take that damage instead"),
                    (
                        "Limits",
                        "No other effects that accompany the damage are transferred, and the damage can't be reduced in any way",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You can shield your allies from harm at the cost of your own health. When a creature within 10 feet of you takes damage, you can use your reaction to magically take that damage, instead of that creature taking it. This feature doesn't transfer any other effects that might accompany the damage, and this damage can't be reduced in any way."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY


class AuraOfTheGuardianExpansion(Feature):
    def __init__(self):
        super().__init__(
            name="Aura of the Guardian Expansion",
            origin="Oath of Redemption Paladin Level 18",
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Aura of the Guardian range", "30 feet"),))]

    def get_description(self, character: CharacterView) -> str:
        description = "The range of your Aura of the Guardian increases to 30 feet."
        return description


class ProtectiveSpirit(Feature):
    def __init__(self):
        super().__init__(
            name="Protective Spirit",
            origin="Oath of Redemption Paladin Level 15",
            usage_tags=["heal"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("A holy presence mends your wounds in combat."),
            Facts(
                (
                    (
                        "Trigger",
                        "You end your turn in combat with fewer than half your Hit Points and aren't Incapacitated",
                    ),
                    ("Healing", "1d6 + half your Paladin level"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "A holy presence mends your wounds in combat. You regain hit points equal to 1d6 + half your Paladin level if you end your turn in combat with fewer than half of your hit points remaining and you aren't incapacitated."
        level = character.get_class_level(CharacterClass.PALADIN)
        description += f"\nRight now: 1d6 + {level // 2} hit points."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class EmissaryOfRedemption(Feature):
    def __init__(self):
        super().__init__(
            name="Emissary of Redemption",
            origin="Oath of Redemption Paladin Level 20",
            usage_tags=["buff", "damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("You become an avatar of peace."),
            Facts(
                (
                    (
                        "Resistance",
                        "All damage dealt by other creatures (their attacks, spells and other effects)",
                    ),
                    (
                        "Retribution",
                        "A creature that hits you with an attack takes Radiant damage equal to half the damage you take from it",
                    ),
                    (
                        "Lost",
                        "If you attack a creature, cast a spell on it, or deal damage to it other than by this feature, neither benefit works against it until you finish a Long Rest",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You become an avatar of peace, which gives you two benefits:\n"
            "    * You have resistance to all damage dealt by other creatures (their attacks, spells, and other effects).\n"
            "    * Whenever a creature hits you with an attack, it takes radiant damage equal to half the damage you take from the attack.\n"
            "\n"
            "If you attack a creature, cast a spell on it, or deal damage to it by any means but this feature, neither benefit works against that creature until you finish a long rest."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


@attr.dataclass
class PaladinRedemptionLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(RedemptionSpells())
        data.add_feature(EmissaryOfPeace())
        data.add_feature(RebukeTheViolent())
        data.add_spell(Spells.Sanctuary)
        data.add_spell(Spells.Sleep)


@attr.dataclass
class PaladinRedemptionLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.CalmEmotions)
        data.add_spell(Spells.HoldPerson)


@attr.dataclass
class PaladinRedemptionLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(AuraOfTheGuardian())


@attr.dataclass
class PaladinRedemptionLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Counterspell)
        data.add_spell(Spells.HypnoticPattern)


@attr.dataclass
class PaladinRedemptionLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.OtilukesResilientSphere)
        data.add_spell(Spells.Stoneskin)


@attr.dataclass
class PaladinRedemptionLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ProtectiveSpirit())


@attr.dataclass
class PaladinRedemptionLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.HoldMonster)
        data.add_spell(Spells.WallOfForce)


@attr.dataclass
class PaladinRedemptionLevel18(class_builder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            AuraOfTheGuardianExpansion(),
            extends=AuraOfTheGuardian,
        )


@attr.dataclass
class PaladinRedemptionLevel20(class_builder.SubclassLevel20):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(EmissaryOfRedemption())


class PaladinRedemptionCustomStarterClassArgs(PaladinCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=PaladinSubclass2014.REDEMPTION.value,
            skills=skills,
        )


class PaladinRedemptionMulticlassBuilder(PaladinMulticlassBuilder):

    def __init__(
        self,
        paladin_level_features: class_builder.BaseClassLevelFeatures,
        paladin_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            paladin_level_features=paladin_level_features,
            paladin_level=paladin_level,
            subclass=PaladinSubclass2014.REDEMPTION.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=PaladinSubclass2014.REDEMPTION,
    character_class=CharacterClass.PALADIN,
    args_class=PaladinRedemptionCustomStarterClassArgs,
    levels={
        3: PaladinRedemptionLevel3,
        5: PaladinRedemptionLevel5,
        7: PaladinRedemptionLevel7,
        9: PaladinRedemptionLevel9,
        13: PaladinRedemptionLevel13,
        15: PaladinRedemptionLevel15,
        17: PaladinRedemptionLevel17,
        18: PaladinRedemptionLevel18,
        20: PaladinRedemptionLevel20,
    },
)
