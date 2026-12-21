from engine.features.feature import (
    Feature,
    FeatureActivation,
    ActionType,
    RegainedOn,
    FeatureTarget,
)
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Option, Paragraph
from typing import Annotated, Optional
import attr
from content.classes import class_builder
from content.classes.wizard.wizard import (
    WizardMulticlassBuilder,
    WizardCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import WizardSubclass, CharacterClass
from rules.abilities import Skill
from engine.character.character_sources import SpellSource
from content.spells import lists
from engine.spells.spell_list import SpellPick


class DivinationSavant(Feature):
    def __init__(self):
        super().__init__(name="Divination Savant", origin="Diviner Wizard Level 3")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Add Divination spells to your spellbook for free."),
            Facts(
                (
                    (
                        "Now",
                        "Two Wizard Divination spells, each no higher than level 2",
                    ),
                    (
                        "New spell slot levels",
                        "Whenever you gain access to a new level of spell slots in this class, one Wizard Divination spell of a level you have slots for",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Choose two Wizard spells from the Divination school, each of which must be no higher than level 2, and add them to your spellbook for free.\n"
            "In addition, whenever you gain access to a new level of spell slots in this class, you can add one Wizard spell from the Divination school to your spellbook for free. The chosen spell must be of a level for which you have spell slots."
        )
        return description


class Portent(Feature):
    def __init__(self):
        super().__init__(
            name="Portent", origin="Diviner Wizard Level 3", usage_tags=["buff"]
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Glimpses of the future press on your awareness."),
            Facts(
                (
                    (
                        "Foretelling rolls",
                        "When you finish a Long Rest, roll two d20s and record them (three from Wizard level 14, Greater Portent)",
                    ),
                    (
                        "Use",
                        "Replace a D20 Test made by you or a creature you can see with one of them, choosing before the roll",
                    ),
                    ("Limit", "Once per turn; each roll can be used only once"),
                    ("Expiry", "Unused rolls are lost when you finish a Long Rest"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Glimpses of the future begin to press on your awareness. Whenever you finish a Long Rest, roll two d20s and record the numbers rolled. You can replace any D20 Test made by you or a creature that you can see with one of these foretelling rolls. You must choose to do so before the roll, and you can replace a roll in this way only once per turn.\n"
            "Each foretelling roll can be used only once. When you finish a Long Rest, you lose any unused foretelling rolls."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.CREATURE


class ExpertDivination(Feature):
    def __init__(self):
        super().__init__(name="Expert Divination", origin="Diviner Wizard Level 6")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Trigger",
                        "You cast a Divination spell using a level 2+ spell slot",
                    ),
                    (
                        "Effect",
                        "Regain one expended spell slot of a lower level than the one you used, no higher than level 5",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Casting Divination spells comes so easily to you that it expends only a fraction of your spellcasting efforts. When you cast a Divination spell using a level 2+ spell slot, you regain one expended spell slot. The slot you regain must be of a level lower than the slot you expended and can't be higher than level 5.\n"
        return description

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.OTHER


class TheThirdEye(Feature):
    def __init__(self):
        super().__init__(
            name="The Third Eye",
            origin="Diviner Wizard Level 10",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION, duration="Until Short or Long Rest"
            ),
            usage_tags=["buff", "utility"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Increase your powers of perception."),
            Facts(
                (
                    ("Action", "Bonus Action"),
                    ("Duration", "Until you start a Short or Long Rest"),
                    ("Limit", "Once per Short or Long Rest"),
                )
            ),
            Option(
                "Benefits (choose one)",
                (
                    Facts(
                        (
                            ("Darkvision", "Darkvision with a range of 120 feet"),
                            ("Greater Comprehension", "You can read any language"),
                            (
                                "See Invisibility",
                                "Cast See Invisibility without expending a spell slot",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You can increase your powers of perception. As a Bonus Action, choose one of the following benefits, which lasts until you start a Short or Long Rest. You can't use this feature again until you finish a Short or Long Rest.\n"
            "    * Darkvision: You gain Darkvision with a range of 120 feet.\n"
            "    * Greater Comprehension: You can read any language.\n"
            "    * See Invisibility: You can cast See Invisibility without expending a spell slot."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class GreaterPortent(Feature):
    def __init__(self):
        super().__init__(
            name="Greater Portent",
            origin="Diviner Wizard Level 14",
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "The visions in your dreams intensify and paint a more accurate picture of what is to come."
            ),
            Facts((("Portent", "Roll three d20s instead of two"),)),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "The visions in your dreams intensify and paint a more accurate picture in your mind of what is to come. Roll three d20s for your Portent feature rather than two."
        return description


@attr.dataclass
class WizardDivinerLevel3(class_builder.SubclassLevel3):
    spell_1: Annotated[SpellPick, lists.WIZARD_DIVINATION.up_to(2)]
    spell_2: Annotated[SpellPick, lists.WIZARD_DIVINATION.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(DivinationSavant())
        data.add_feature(Portent())
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardDivinerLevel5(class_builder.SubclassLevel5):
    spell: Annotated[SpellPick, lists.WIZARD_DIVINATION.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardDivinerLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ExpertDivination())


@attr.dataclass
class WizardDivinerLevel7(class_builder.SubclassLevel7):
    spell: Annotated[SpellPick, lists.WIZARD_DIVINATION.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardDivinerLevel9(class_builder.SubclassLevel9):
    spell: Annotated[SpellPick, lists.WIZARD_DIVINATION.up_to(5)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardDivinerLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(TheThirdEye())


@attr.dataclass
class WizardDivinerLevel11(class_builder.SubclassLevel11):
    spell: Annotated[SpellPick, lists.WIZARD_DIVINATION.up_to(6)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardDivinerLevel13(class_builder.SubclassLevel13):
    spell: Annotated[SpellPick, lists.WIZARD_DIVINATION.up_to(7)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardDivinerLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            GreaterPortent(),
            extends=Portent,
        )


@attr.dataclass
class WizardDivinerLevel15(class_builder.SubclassLevel15):
    spell: Annotated[SpellPick, lists.WIZARD_DIVINATION.up_to(8)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardDivinerLevel17(class_builder.SubclassLevel17):
    spell: Annotated[SpellPick, lists.WIZARD_DIVINATION.up_to(8)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


class WizardDivinerCustomStarterClassArgs(WizardCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=WizardSubclass.DIVINER.value,
            skills=skills,
        )


class WizardDivinerMulticlassBuilder(WizardMulticlassBuilder):

    def __init__(
        self,
        wizard_level_features: class_builder.BaseClassLevelFeatures,
        wizard_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            wizard_level_features=wizard_level_features,
            wizard_level=wizard_level,
            subclass=WizardSubclass.DIVINER.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=WizardSubclass.DIVINER,
    character_class=CharacterClass.WIZARD,
    args_class=WizardDivinerCustomStarterClassArgs,
    levels={
        3: WizardDivinerLevel3,
        5: WizardDivinerLevel5,
        6: WizardDivinerLevel6,
        7: WizardDivinerLevel7,
        9: WizardDivinerLevel9,
        10: WizardDivinerLevel10,
        11: WizardDivinerLevel11,
        13: WizardDivinerLevel13,
        14: WizardDivinerLevel14,
        15: WizardDivinerLevel15,
        17: WizardDivinerLevel17,
    },
)
