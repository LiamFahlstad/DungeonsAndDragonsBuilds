from engine.features.feature import (
    Feature,
    FeatureActivation,
    ActionType,
    FeatureTarget,
    FeatureDuration,
    TimeUnit,
)
from combat_effects.combat_effect import CombatEffect
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Option, Paragraph, Table
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.cleric.cleric import (
    ClericMulticlassBuilder,
    ClericCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import ClericSubclass, CharacterClass
from rules.abilities import Skill
from content.classes.cleric import cleric_features
from content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


class BlessingOfTheTrickster(Feature):
    def __init__(self):
        super().__init__(
            name="Blessing of the Trickster",
            origin="Trickery Domain Cleric Level 3",
            activation=FeatureActivation(
                action_type=ActionType.ACTION,
                duration="Until Long Rest",
                range="30 Feet",
            ),
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Action", "Magic action"),
                    ("Target", "You or a willing creature within 30 feet"),
                    ("Effect", "Advantage on Dexterity (Stealth) checks"),
                    (
                        "Duration",
                        "Until you finish a Long Rest or use this feature again",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "As a Magic action, you can choose yourself or a willing creature within 30 feet of yourself to have Advantage on Dexterity (Stealth) checks. This blessing lasts until you finish a Long Rest or you use this feature again."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY


class TrickeryDomainSpells(Feature):
    def __init__(self):
        super().__init__(
            name="Trickery Domain Spells", origin="Trickery Domain Cleric Level 3"
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "From the Cleric level shown, you always have these spells prepared."
            ),
            Table(
                ("Cleric level", "Spells"),
                (
                    (
                        "3",
                        "Charm Person, Disguise Self, Invisibility, Pass without Trace",
                    ),
                    ("5", "Hypnotic Pattern, Nondetection"),
                    ("7", "Confusion, Dimension Door"),
                    ("9", "Dominate Person, Modify Memory"),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Your connection to this divine domain ensures you always have certain spells ready. When you reach a Cleric level specified in the Trickery Domain Spells table, you thereafter always have the listed spells prepared."
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # It only grants spells, which are in the picker as spells.
        return []


class InvokeDuplicity(Feature):
    def __init__(self):
        super().__init__(
            name="Invoke Duplicity",
            origin="Trickery Domain Cleric Level 3",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION,
                duration=FeatureDuration(1, TimeUnit.MINUTE),
                range="30 Feet",
            ),
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Create a perfect, animated illusion of yourself that mimics your expressions and gestures. It's intangible and doesn't occupy its space."
            ),
            Facts(
                (
                    ("Cost", "One use of Channel Divinity"),
                    ("Action", "Bonus Action"),
                    ("Range", "An unoccupied space you can see within 30 feet"),
                    (
                        "Duration",
                        "1 minute; ends early if you dismiss it (no action required) or are Incapacitated",
                    ),
                )
            ),
            Option(
                "While it lasts",
                (
                    Facts(
                        (
                            (
                                "Cast Spells",
                                "Cast spells as if you were in the illusion's space, using your own senses",
                            ),
                            (
                                "Distract",
                                "Advantage on attack rolls against a creature that can see the illusion when you and it are both within 5 feet of that creature",
                            ),
                            (
                                "Move",
                                "Bonus Action: move it up to 30 feet to an unoccupied space you can see within 120 feet of you",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "As a Bonus Action, you can expend one use of your Channel Divinity to create a perfect visual illusion of yourself in an unoccupied space you can see within 30 feet of yourself. The illusion is intangible and doesn't occupy its space. It lasts for 1 minute, but it ends early if you dismiss it (no action required) or have the Incapacitated condition. The illusion is animated and mimics your expressions and gestures. While it persists, you gain the following benefits.\n"
            "Cast Spells. You can cast spells as though you were in the illusion's space, but you must use your own senses.\n"
            "Distract. When both you and your illusion are within 5 feet of a creature that can see the illusion, you have Advantage on attack rolls against that creature, given how distracting the illusion is to the target.\n"
            "Move. As a Bonus Action, you can move the illusion up to 30 feet to an unoccupied space you can see that is within 120 feet of yourself."
        )
        return description


class TrickstersTransposition(Feature):
    def __init__(self):
        super().__init__(
            name="Trickster's Transposition",
            origin="Trickery Domain Cleric Level 6",
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Trigger",
                        "You take the Bonus Action to create or move the illusion of Invoke Duplicity",
                    ),
                    ("Effect", "Teleport, swapping places with the illusion"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Whenever you take the Bonus Action to create or move the illusion of your Invoke Duplicity, you can teleport, swapping places with the illusion."
        return description


class ImprovedDuplicity(Feature):
    def __init__(self):
        super().__init__(
            name="Improved Duplicity",
            origin="Trickery Domain Cleric Level 17",
            activation=FeatureActivation(range="5 Feet"),
            usage_tags=["buff", "heal"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Your Invoke Duplicity illusion grows more powerful."),
            Facts(
                (
                    (
                        "Shared Distraction",
                        "You and your allies have Advantage on attack rolls against a creature within 5 feet of the illusion",
                    ),
                    (
                        "Healing Illusion",
                        "When the illusion ends, you or a creature of your choice within 5 feet of it regains Hit Points equal to your Cleric level",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "The illusion of your Invoke Duplicity has grown more powerful in the following ways.\n"
            "Shared Distraction. When you and your allies make attack rolls against a creature within 5 feet of the illusion, the attack rolls have Advantage.\n"
            "Healing Illusion. When the illusion ends, you or a creature of your choice within 5 feet of it regains a number of Hit Points equal to your Cleric level."
        )
        return description


@attr.dataclass
class ClericTrickeryLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.CharmPerson)
        data.add_spell(Spells.DisguiseSelf)
        data.add_spell(Spells.Invisibility)
        data.add_spell(Spells.PassWithoutTrace)

        data.add_feature(
            InvokeDuplicity(),
            extends=cleric_features.ChannelDivinity,
        )
        data.add_feature(BlessingOfTheTrickster())


@attr.dataclass
class ClericTrickeryLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.HypnoticPattern)
        data.add_spell(Spells.Nondetection)


@attr.dataclass
class ClericTrickeryLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            TrickstersTransposition(),
            extends=cleric_features.ChannelDivinity,
        )


@attr.dataclass
class ClericTrickeryLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Confusion)
        data.add_spell(Spells.DimensionDoor)


@attr.dataclass
class ClericTrickeryLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DominatePerson)
        data.add_spell(Spells.ModifyMemory)


@attr.dataclass
class ClericTrickeryLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ImprovedDuplicity(),
            extends=cleric_features.ChannelDivinity,
        )


class ClericTrickeryCustomStarterClassArgs(ClericCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=ClericSubclass.TRICKERY.value,
            skills=skills,
        )


class ClericTrickeryMulticlassBuilder(ClericMulticlassBuilder):

    def __init__(
        self,
        cleric_level_features: class_builder.BaseClassLevelFeatures,
        cleric_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            cleric_level_features=cleric_level_features,
            cleric_level=cleric_level,
            subclass=ClericSubclass.TRICKERY.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=ClericSubclass.TRICKERY,
    character_class=CharacterClass.CLERIC,
    args_class=ClericTrickeryCustomStarterClassArgs,
    levels={
        3: ClericTrickeryLevel3,
        5: ClericTrickeryLevel5,
        6: ClericTrickeryLevel6,
        7: ClericTrickeryLevel7,
        9: ClericTrickeryLevel9,
        17: ClericTrickeryLevel17,
    },
)
