from engine.features.feature import (
    Feature,
    FeatureActivation,
    ActionType,
    FeatureTarget,
)
from combat_effects.combat_effect import CombatEffect
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph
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
from content.spells import lists, spell_classes as Spells
from engine.spells.spell_list import SpellPick


class AbjurationSavant(Feature):
    def __init__(self):
        super().__init__(name="Abjuration Savant", origin="Abjurer Wizard Level 3")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Add Abjuration spells to your spellbook for free."),
            Facts(
                (
                    (
                        "Now",
                        "Two Wizard Abjuration spells, each no higher than level 2",
                    ),
                    (
                        "New spell slot levels",
                        "Whenever you gain access to a new level of spell slots in this class, one Wizard Abjuration spell of a level you have slots for",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Choose two Wizard spells from the Abjuration school, each of which must be no higher than level 2, and add them to your spellbook for free.\n"
            "In addition, whenever you gain access to a new level of spell slots in this class, you can add one Wizard spell from the Abjuration school to your spell book for free. The chosen spell must be of a level for which you have spell slots."
        )
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # It only adds spells to the spellbook, which are in the picker as
        # spells.
        return []


class ArcaneWard(Feature):
    def __init__(self):
        super().__init__(
            name="Arcane Ward",
            origin="Abjurer Wizard Level 3",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION, duration="Until Long Rest"
            ),
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Weave a protective ward from your abjuration magic."),
            Facts(
                (
                    (
                        "Create",
                        "When you cast an Abjuration spell with a spell slot. Once per Long Rest; it lasts until your next Long Rest.",
                    ),
                    (
                        "Ward Hit Points",
                        "Maximum 2 x Wizard level + Intelligence modifier",
                    ),
                    (
                        "Absorb",
                        "When you take damage, the ward takes it first (after your Resistances and Vulnerabilities); you take any excess. At 0 it absorbs nothing, but stays.",
                    ),
                    (
                        "Recharge",
                        "Casting an Abjuration spell with a slot restores 2 x the slot's level. Or as a Bonus Action, expend a spell slot to restore 2 x its level.",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You can weave magic around yourself for protection. When you cast an Abjuration spell with a spell slot, you can simultaneously use a strand of the spell's magic to create a magical ward on yourself that lasts until you finish a Long Rest. The ward has a Hit Point maximum equal to twice your Wizard level plus your Intelligence modifier. Whenever you take damage, the ward takes the damage instead, and if you have any Resistances or Vulnerabilities, apply them before reducing the ward's Hit Points. If the damage reduces the ward to 0 Hit Points, you take any remaining damage. While the ward has 0 Hit Points, it can't absorb damage, but its magic remains.\n"
            "Whenever you cast an Abjuration spell with a spell slot, the ward regains a number of Hit Points equal to twice the level of the spell slot. Alternatively, as a Bonus Action, you can expend a spell slot, and the ward regains a number of Hit Points equal to twice the level of the spell slot expended.\n"
            "Once you create the ward, you can't create it again until you finish a Long Rest."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class ProjectedWard(Feature):
    def __init__(self):
        super().__init__(
            name="Projected Ward",
            origin="Abjurer Wizard Level 6",
            activation=FeatureActivation(
                action_type=ActionType.REACTION, range="30 Feet"
            ),
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Action", "Reaction"),
                    ("Trigger", "A creature you can see within 30 feet takes damage"),
                    ("Effect", "Your Arcane Ward absorbs the damage"),
                    (
                        "Overflow",
                        "If the ward drops to 0 Hit Points, the warded creature takes the rest",
                    ),
                    (
                        "Resistances",
                        "Apply the creature's Resistances and Vulnerabilities before reducing the ward",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "When a creature that you can see within 30 feet of yourself takes damage, you can take a Reaction to cause your Arcane Ward to absorb that damage. If this damage reduces the ward to 0 Hit Points, the warded creature takes any remaining damage. If the creature has any Resistances or Vulnerabilities, apply them before reducing the ward's Hit Points."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY


class SpellBreaker(Feature):
    def __init__(self):
        super().__init__(
            name="Spell Breaker",
            origin="Abjurer Wizard Level 10",
            activation=FeatureActivation(action_type=ActionType.BONUS_ACTION),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Always prepared", "Counterspell and Dispel Magic"),
                    (
                        "Dispel Magic",
                        "Cast it as a Bonus Action, and add your Proficiency Bonus to its ability check",
                    ),
                    (
                        "Slot kept",
                        "When you cast either with a spell slot and it fails to stop a spell, the slot isn't expended",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You always have the Counterspell and Dispel Magic spells prepared. In addition, you can cast Dispel Magic as a Bonus Action, and you can add your Proficiency Bonus to its ability check.\n"
            "When you cast either spell with a spell slot, that slot isn't expended if the spell fails to stop a spell."
        )
        return description


class SpellResistance(Feature):
    def __init__(self):
        super().__init__(
            name="Spell Resistance",
            origin="Abjurer Wizard Level 14",
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Advantage", "On saving throws against spells"),
                    ("Resistance", "Damage from spells"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You have Advantage on saving throws against spells, and you have Resistance to the damage of spells."
        return description


@attr.dataclass
class AbjurerWizardLevel3(class_builder.SubclassLevel3):
    spell_1: Annotated[SpellPick, lists.WIZARD_ABJURATION.up_to(2)]
    spell_2: Annotated[SpellPick, lists.WIZARD_ABJURATION.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(AbjurationSavant())
        data.add_feature(ArcaneWard())
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class AbjurerWizardLevel5(class_builder.SubclassLevel5):
    spell: Annotated[SpellPick, lists.WIZARD_ABJURATION.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class AbjurerWizardLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ProjectedWard(),
            extends=ArcaneWard,
        )


@attr.dataclass
class AbjurerWizardLevel7(class_builder.SubclassLevel7):
    spell: Annotated[SpellPick, lists.WIZARD_ABJURATION.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class AbjurerWizardLevel9(class_builder.SubclassLevel9):
    spell: Annotated[SpellPick, lists.WIZARD_ABJURATION.up_to(5)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class AbjurerWizardLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SpellBreaker())
        data.add_spell(Spells.Counterspell)
        data.add_spell(Spells.DispelMagic)


@attr.dataclass
class AbjurerWizardLevel11(class_builder.SubclassLevel11):
    spell: Annotated[SpellPick, lists.WIZARD_ABJURATION.up_to(6)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class AbjurerWizardLevel13(class_builder.SubclassLevel13):
    spell: Annotated[SpellPick, lists.WIZARD_ABJURATION.up_to(7)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class AbjurerWizardLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SpellResistance())


@attr.dataclass
class AbjurerWizardLevel15(class_builder.SubclassLevel15):
    spell: Annotated[SpellPick, lists.WIZARD_ABJURATION.up_to(8)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class AbjurerWizardLevel17(class_builder.SubclassLevel17):
    spell: Annotated[SpellPick, lists.WIZARD_ABJURATION.up_to(8)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


class AbjurerWizardCustomStarterClassArgs(WizardCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=WizardSubclass.ABJURER.value,
            skills=skills,
        )


class AbjurerWizardMulticlassBuilder(WizardMulticlassBuilder):

    def __init__(
        self,
        wizard_level_features: class_builder.BaseClassLevelFeatures,
        wizard_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            wizard_level_features=wizard_level_features,
            wizard_level=wizard_level,
            subclass=WizardSubclass.ABJURER.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=WizardSubclass.ABJURER,
    character_class=CharacterClass.WIZARD,
    args_class=AbjurerWizardCustomStarterClassArgs,
    levels={
        3: AbjurerWizardLevel3,
        5: AbjurerWizardLevel5,
        6: AbjurerWizardLevel6,
        7: AbjurerWizardLevel7,
        9: AbjurerWizardLevel9,
        10: AbjurerWizardLevel10,
        11: AbjurerWizardLevel11,
        13: AbjurerWizardLevel13,
        14: AbjurerWizardLevel14,
        15: AbjurerWizardLevel15,
        17: AbjurerWizardLevel17,
    },
)
