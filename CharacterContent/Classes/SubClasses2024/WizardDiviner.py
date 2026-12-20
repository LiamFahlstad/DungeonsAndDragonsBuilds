from typing import Annotated, Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.WizardBase import (
    WizardMulticlassBuilder,
    WizardCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import WizardSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Wizard import WizardDivinerFeatures
from model.character_sources import SpellSource
from CharacterContent.Spells import Lists
from model.content.spell_list import SpellPick


@attr.dataclass
class WizardDivinerLevel3(ClassBuilder.SubclassLevel3):
    spell_1: Annotated[SpellPick, Lists.WIZARD_DIVINATION.up_to(2)]
    spell_2: Annotated[SpellPick, Lists.WIZARD_DIVINATION.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WizardDivinerFeatures.DivinationSavant())
        data.add_feature(WizardDivinerFeatures.Portent())
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardDivinerLevel5(ClassBuilder.SubclassLevel5):
    spell: Annotated[SpellPick, Lists.WIZARD_DIVINATION.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardDivinerLevel6(ClassBuilder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WizardDivinerFeatures.ExpertDivination())


@attr.dataclass
class WizardDivinerLevel7(ClassBuilder.SubclassLevel7):
    spell: Annotated[SpellPick, Lists.WIZARD_DIVINATION.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardDivinerLevel9(ClassBuilder.SubclassLevel9):
    spell: Annotated[SpellPick, Lists.WIZARD_DIVINATION.up_to(5)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardDivinerLevel10(ClassBuilder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WizardDivinerFeatures.TheThirdEye())


@attr.dataclass
class WizardDivinerLevel11(ClassBuilder.SubclassLevel11):
    spell: Annotated[SpellPick, Lists.WIZARD_DIVINATION.up_to(6)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardDivinerLevel13(ClassBuilder.SubclassLevel13):
    spell: Annotated[SpellPick, Lists.WIZARD_DIVINATION.up_to(7)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardDivinerLevel14(ClassBuilder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            WizardDivinerFeatures.GreaterPortent(),
            extends=WizardDivinerFeatures.Portent,
        )


@attr.dataclass
class WizardDivinerLevel15(ClassBuilder.SubclassLevel15):
    spell: Annotated[SpellPick, Lists.WIZARD_DIVINATION.up_to(8)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardDivinerLevel17(ClassBuilder.SubclassLevel17):
    spell: Annotated[SpellPick, Lists.WIZARD_DIVINATION.up_to(8)]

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
        wizard_level_features: ClassBuilder.BaseClassLevelFeatures,
        wizard_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            wizard_level_features=wizard_level_features,
            wizard_level=wizard_level,
            subclass=WizardSubclass.DIVINER.value,
            replace_spells=replace_spells,
        )
