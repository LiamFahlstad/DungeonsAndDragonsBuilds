from typing import Annotated, Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.WizardBase import (
    WizardMulticlassBuilder,
    WizardCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import WizardSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Wizard import WizardTransmuterFeatures
from model.character_sources import SpellSource
from CharacterContent.Spells import Lists
from model.content.spell_list import SpellPick


@attr.dataclass
class WizardTransmuterLevel3(ClassBuilder.SubclassLevel3):
    spell_1: Annotated[SpellPick, Lists.WIZARD_TRANSMUTATION.up_to(2)]
    spell_2: Annotated[SpellPick, Lists.WIZARD_TRANSMUTATION.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WizardTransmuterFeatures.TransmutationSavant())
        data.add_feature(WizardTransmuterFeatures.TransmutersStone())
        data.add_feature(WizardTransmuterFeatures.WondrousAlteration())
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardTransmuterLevel5(ClassBuilder.SubclassLevel5):
    spell: Annotated[SpellPick, Lists.WIZARD_TRANSMUTATION.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardTransmuterLevel6(ClassBuilder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WizardTransmuterFeatures.EmpoweredTransmutation())


@attr.dataclass
class WizardTransmuterLevel7(ClassBuilder.SubclassLevel7):
    spell: Annotated[SpellPick, Lists.WIZARD_TRANSMUTATION.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardTransmuterLevel9(ClassBuilder.SubclassLevel9):
    spell: Annotated[SpellPick, Lists.WIZARD_TRANSMUTATION.up_to(5)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardTransmuterLevel10(ClassBuilder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            WizardTransmuterFeatures.PotentStone(),
            extends=WizardTransmuterFeatures.TransmutersStone,
        )
        data.add_feature(WizardTransmuterFeatures.ShapeShifter())


@attr.dataclass
class WizardTransmuterLevel11(ClassBuilder.SubclassLevel11):
    spell: Annotated[SpellPick, Lists.WIZARD_TRANSMUTATION.up_to(6)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardTransmuterLevel13(ClassBuilder.SubclassLevel13):
    spell: Annotated[SpellPick, Lists.WIZARD_TRANSMUTATION.up_to(7)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardTransmuterLevel14(ClassBuilder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            WizardTransmuterFeatures.MasterTransmuter(),
            extends=WizardTransmuterFeatures.TransmutersStone,
        )


@attr.dataclass
class WizardTransmuterLevel15(ClassBuilder.SubclassLevel15):
    spell: Annotated[SpellPick, Lists.WIZARD_TRANSMUTATION.up_to(8)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardTransmuterLevel17(ClassBuilder.SubclassLevel17):
    spell: Annotated[SpellPick, Lists.WIZARD_TRANSMUTATION.up_to(9)]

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
        wizard_level_features: ClassBuilder.BaseClassLevelFeatures,
        wizard_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            wizard_level_features=wizard_level_features,
            wizard_level=wizard_level,
            subclass=WizardSubclass.TRANSMUTER.value,
            replace_spells=replace_spells,
        )
