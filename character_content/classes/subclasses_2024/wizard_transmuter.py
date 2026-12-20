from typing import Annotated, Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.wizard_base import (
    WizardMulticlassBuilder,
    WizardCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import WizardSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.wizard import (
    wizard_transmuter_features,
)
from engine.character.character_sources import SpellSource
from character_content.spells import lists
from engine.spells.spell_list import SpellPick


@attr.dataclass
class WizardTransmuterLevel3(class_builder.SubclassLevel3):
    spell_1: Annotated[SpellPick, lists.WIZARD_TRANSMUTATION.up_to(2)]
    spell_2: Annotated[SpellPick, lists.WIZARD_TRANSMUTATION.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(wizard_transmuter_features.TransmutationSavant())
        data.add_feature(wizard_transmuter_features.TransmutersStone())
        data.add_feature(wizard_transmuter_features.WondrousAlteration())
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardTransmuterLevel5(class_builder.SubclassLevel5):
    spell: Annotated[SpellPick, lists.WIZARD_TRANSMUTATION.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardTransmuterLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(wizard_transmuter_features.EmpoweredTransmutation())


@attr.dataclass
class WizardTransmuterLevel7(class_builder.SubclassLevel7):
    spell: Annotated[SpellPick, lists.WIZARD_TRANSMUTATION.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardTransmuterLevel9(class_builder.SubclassLevel9):
    spell: Annotated[SpellPick, lists.WIZARD_TRANSMUTATION.up_to(5)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardTransmuterLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            wizard_transmuter_features.PotentStone(),
            extends=wizard_transmuter_features.TransmutersStone,
        )
        data.add_feature(wizard_transmuter_features.ShapeShifter())


@attr.dataclass
class WizardTransmuterLevel11(class_builder.SubclassLevel11):
    spell: Annotated[SpellPick, lists.WIZARD_TRANSMUTATION.up_to(6)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardTransmuterLevel13(class_builder.SubclassLevel13):
    spell: Annotated[SpellPick, lists.WIZARD_TRANSMUTATION.up_to(7)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardTransmuterLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            wizard_transmuter_features.MasterTransmuter(),
            extends=wizard_transmuter_features.TransmutersStone,
        )


@attr.dataclass
class WizardTransmuterLevel15(class_builder.SubclassLevel15):
    spell: Annotated[SpellPick, lists.WIZARD_TRANSMUTATION.up_to(8)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardTransmuterLevel17(class_builder.SubclassLevel17):
    spell: Annotated[SpellPick, lists.WIZARD_TRANSMUTATION.up_to(9)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


class WizardTransmuterCustomStarterClassArgs(WizardCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=WizardSubclass.TRANSMUTER.value,
            skills=skills,
        )


class WizardTransmuterMulticlassBuilder(WizardMulticlassBuilder):

    def __init__(
        self,
        wizard_level_features: class_builder.BaseClassLevelFeatures,
        wizard_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            wizard_level_features=wizard_level_features,
            wizard_level=wizard_level,
            subclass=WizardSubclass.TRANSMUTER.value,
            replace_spells=replace_spells,
        )
