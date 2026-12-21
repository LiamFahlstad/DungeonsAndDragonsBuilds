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


class OathbreakerSpells(Feature):
    def __init__(self):
        super().__init__(
            name="Oathbreaker Spells", origin="Oathbreaker Paladin Level 3"
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "From the Paladin level shown, you always have these spells prepared."
            ),
            Table(
                ("Paladin level", "Spells"),
                (
                    ("3", "Hellish Rebuke, Inflict Wounds"),
                    ("5", "Crown of Madness, Darkness"),
                    ("9", "Animate Dead, Bestow Curse"),
                    ("13", "Blight, Confusion"),
                    ("17", "Contagion, Dominate Person"),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You gain oath spells at the Paladin levels listed. When you reach a Paladin level specified in the Oathbreaker Spells table, you thereafter always have the listed spells prepared.\n"
            "Oathbreaker Spells\n"
            "Paladin Level	Spells\n"
            "3	Hellish Rebuke, Inflict Wounds\n"
            "5	Crown of Madness, Darkness\n"
            "9	Animate Dead, Bestow Curse\n"
            "13	Blight, Confusion\n"
            "17	Contagion, Dominate Person"
        )
        return description


class ControlUndead(Feature):
    def __init__(self):
        super().__init__(
            name="Control Undead",
            origin="Oathbreaker Paladin Level 3",
            activation=FeatureActivation(
                action_type=ActionType.ACTION,
                duration=FeatureDuration(24, TimeUnit.HOUR),
                range="30 Feet",
            ),
            usage_tags=["control"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Action", "Action, expending one use of Channel Divinity"),
                    ("Target", "One Undead you can see within 30 feet"),
                    ("Save", "Wisdom"),
                    (
                        "Failed save",
                        "It must obey your commands for 24 hours, or until you use this option again",
                    ),
                    (
                        "Immune",
                        "Undead whose challenge rating is equal to or greater than your Paladin level",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "As an action, you can expend one use of your Channel Divinity to target one undead creature you can see within 30 feet of you.\n"
            "The target must make a Wisdom saving throw. On a failed save, the target must obey your commands for the next 24 hours, or until you use this Channel Divinity option again. An undead whose challenge rating is equal to or greater than your Paladin level is immune to this effect."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class DreadfulAspect(Feature):
    def __init__(self):
        super().__init__(
            name="Dreadful Aspect",
            origin="Oathbreaker Paladin Level 3",
            activation=FeatureActivation(
                action_type=ActionType.ACTION,
                duration=FeatureDuration(1, TimeUnit.MINUTE),
                range="30 Feet",
            ),
            usage_tags=["control"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Channel the darkest emotions and focus them into a burst of magical menace."
            ),
            Facts(
                (
                    ("Action", "Action, expending one use of Channel Divinity"),
                    (
                        "Target",
                        "Each creature of your choice within 30 feet that can see you",
                    ),
                    ("Save", "Wisdom"),
                    ("Failed save", "Frightened of you for 1 minute"),
                    (
                        "Repeat save",
                        "If it ends its turn more than 30 feet away from you, ending the effect on a success",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "As an action, you can expend one use of your Channel Divinity to channel the darkest emotions and focus them into a burst of magical menace.\n"
            "Each creature of your choice within 30 feet of you must make a Wisdom saving throw if it can see you. On a failed save, the target is frightened of you for 1 minute. If a creature frightened by this effect ends its turn more than 30 feet away from you, it can attempt another Wisdom saving throw to end the effect on it."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class AuraOfHate(Feature):
    def __init__(self):
        super().__init__(
            name="Aura of Hate",
            origin="Oathbreaker Paladin Level 7",
            activation=FeatureActivation(range="10 Feet"),
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Area", "10 feet"),
                    ("Affects", "You, and any Fiends and Undead within the aura"),
                    (
                        "Bonus",
                        "+ Charisma modifier (minimum +1) to melee weapon damage rolls",
                    ),
                    (
                        "Limit",
                        "A creature can benefit from only one Paladin's Aura of Hate at a time",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You, as well as any fiends and undead within 10 feet of you, gain a bonus to melee weapon damage rolls equal to your Charisma modifier (minimum of +1).\n"
            "A creature can benefit from this feature from only one Paladin at a time."
        )
        level = character.get_class_level(CharacterClass.PALADIN)
        description += f"\nRight now: +{max(1, character.get_charisma_modifier())} melee weapon damage, {'30' if level >= 18 else '10'}-foot aura."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class AuraOfHateExpansion(Feature):
    def __init__(self):
        super().__init__(
            name="Aura of Hate Expansion", origin="Oathbreaker Paladin Level 18"
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Aura of Hate range", "30 feet"),))]

    def get_description(self, character: CharacterView) -> str:
        description = "The range of your Aura of Hate increases to 30 feet."
        return description


class SupernaturalResistance(Feature):
    def __init__(self):
        super().__init__(
            name="Supernatural Resistance",
            origin="Oathbreaker Paladin Level 15",
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Resistance",
                        "Bludgeoning, Piercing and Slashing damage from nonmagical weapons",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You gain resistance to bludgeoning, piercing, and slashing damage from nonmagical weapons."
        return description


class DreadLord(Feature):
    def __init__(self):
        super().__init__(
            name="Dread Lord",
            origin="Oathbreaker Paladin Level 20",
            activation=FeatureActivation(
                action_type=ActionType.ACTION,
                duration=FeatureDuration(1, TimeUnit.MINUTE),
                range="30 Feet",
                range_shape="Radius",
            ),
            usage_tags=["damage", "control"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.AREA

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-long-rest box is in the panel below.
        return [
            Paragraph("Surround yourself with an aura of gloom."),
            Facts(
                (
                    ("Action", "Action"),
                    ("Duration", "1 minute"),
                    (
                        "Area",
                        "30-foot radius around you; bright light in it becomes dim light",
                    ),
                    (
                        "Dread",
                        "An enemy frightened of you that starts its turn in the aura takes 4d10 psychic damage",
                    ),
                    (
                        "Shadow",
                        "You and creatures of your choice in the aura are draped in shadow: creatures relying on sight have disadvantage on attack rolls against them",
                    ),
                    (
                        "Shadow attack",
                        "Bonus Action: melee spell attack against one creature. Hit: 3d10 + Charisma modifier necrotic damage.",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "As an action, you can surround yourself with an aura of gloom that lasts for 1 minute. The aura reduces any bright light in a 30-foot radius around you to dim light.\n"
            "Whenever an enemy that is frightened by you starts its turn in the aura, it takes 4d10 psychic damage. Additionally, you and any creatures of your choosing in the aura are draped in deeper shadow. Creatures that rely on sight have disadvantage on attack rolls against creatures draped in this shadow.\n"
            "While the aura lasts, you can use a bonus action on your turn to cause the shadows in the aura to attack one creature. Make a melee spell attack against the target. If the attack hits, the target takes necrotic damage equal to 3d10 + your Charisma modifier.\n"
            "After activating the aura, you can't do so again until you finish a long rest."
        )
        return description


@attr.dataclass
class PaladinOathbreakerLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(OathbreakerSpells())
        data.add_feature(ControlUndead())
        data.add_feature(DreadfulAspect())
        data.add_spell(Spells.HellishRebuke)
        data.add_spell(Spells.InflictWounds)


@attr.dataclass
class PaladinOathbreakerLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.CrownOfMadness)
        data.add_spell(Spells.Darkness)


@attr.dataclass
class PaladinOathbreakerLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(AuraOfHate())


@attr.dataclass
class PaladinOathbreakerLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.AnimateDead)
        data.add_spell(Spells.BestowCurse)


@attr.dataclass
class PaladinOathbreakerLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Blight)
        data.add_spell(Spells.Confusion)


@attr.dataclass
class PaladinOathbreakerLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SupernaturalResistance())


@attr.dataclass
class PaladinOathbreakerLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Contagion)
        data.add_spell(Spells.DominatePerson)


@attr.dataclass
class PaladinOathbreakerLevel18(class_builder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            AuraOfHateExpansion(),
            extends=AuraOfHate,
        )


@attr.dataclass
class PaladinOathbreakerLevel20(class_builder.SubclassLevel20):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(DreadLord())


class PaladinOathbreakerCustomStarterClassArgs(PaladinCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=PaladinSubclass2014.OATHBREAKER.value,
            skills=skills,
        )


class PaladinOathbreakerMulticlassBuilder(PaladinMulticlassBuilder):

    def __init__(
        self,
        paladin_level_features: class_builder.BaseClassLevelFeatures,
        paladin_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            paladin_level_features=paladin_level_features,
            paladin_level=paladin_level,
            subclass=PaladinSubclass2014.OATHBREAKER.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=PaladinSubclass2014.OATHBREAKER,
    character_class=CharacterClass.PALADIN,
    args_class=PaladinOathbreakerCustomStarterClassArgs,
    levels={
        3: PaladinOathbreakerLevel3,
        5: PaladinOathbreakerLevel5,
        7: PaladinOathbreakerLevel7,
        9: PaladinOathbreakerLevel9,
        13: PaladinOathbreakerLevel13,
        15: PaladinOathbreakerLevel15,
        17: PaladinOathbreakerLevel17,
        18: PaladinOathbreakerLevel18,
        20: PaladinOathbreakerLevel20,
    },
)
