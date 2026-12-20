from typing import Annotated, Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.WizardBase import (
    WizardMulticlassBuilder,
    WizardCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import WizardSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Wizard import WizardConjurerFeatures
from model.character_sources import SpellSource
from CharacterContent.Spells import Lists
from model.content.spell_list import SpellPick


@attr.dataclass
class WizardConjurerLevel3(ClassBuilder.SubclassLevel3):
    spell_1: Annotated[SpellPick, Lists.WIZARD_CONJURATION.up_to(2)]
    spell_2: Annotated[SpellPick, Lists.WIZARD_CONJURATION.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WizardConjurerFeatures.BenignTransposition())
        data.add_feature(WizardConjurerFeatures.ConjurationSavant())
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardConjurerLevel5(ClassBuilder.SubclassLevel5):
    spell: Annotated[SpellPick, Lists.WIZARD_CONJURATION.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardConjurerLevel6(ClassBuilder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            WizardConjurerFeatures.DistantTransposition(),
            extends=WizardConjurerFeatures.BenignTransposition,
        )
        data.add_feature(WizardConjurerFeatures.DurableSummons())


@attr.dataclass
class WizardConjurerLevel7(ClassBuilder.SubclassLevel7):
    spell: Annotated[SpellPick, Lists.WIZARD_CONJURATION.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardConjurerLevel9(ClassBuilder.SubclassLevel9):
    spell: Annotated[SpellPick, Lists.WIZARD_CONJURATION.up_to(5)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardConjurerLevel10(ClassBuilder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WizardConjurerFeatures.FocusedConjuration())


@attr.dataclass
class WizardConjurerLevel11(ClassBuilder.SubclassLevel11):
    spell: Annotated[SpellPick, Lists.WIZARD_CONJURATION.up_to(6)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardConjurerLevel13(ClassBuilder.SubclassLevel13):
    spell: Annotated[SpellPick, Lists.WIZARD_CONJURATION.up_to(7)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardConjurerLevel14(ClassBuilder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WizardConjurerFeatures.SplinteredSummons())


@attr.dataclass
class WizardConjurerLevel15(ClassBuilder.SubclassLevel15):
    spell: Annotated[SpellPick, Lists.WIZARD_CONJURATION.up_to(8)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardConjurerLevel17(ClassBuilder.SubclassLevel17):
    spell: Annotated[SpellPick, Lists.WIZARD_CONJURATION.up_to(9)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


class WizardConjurerCustomStarterClassArgs(WizardCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=WizardSubclass.CONJURER.value,
            skills=skills,
        )


class WizardConjurerMulticlassBuilder(WizardMulticlassBuilder):

    def __init__(
        self,
        wizard_level_features: ClassBuilder.BaseClassLevelFeatures,
        wizard_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            wizard_level_features=wizard_level_features,
            wizard_level=wizard_level,
            subclass=WizardSubclass.CONJURER.value,
            replace_spells=replace_spells,
        )
