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
from character_content.features.subclass_features.wizard import wizard_diviner_features
from engine.character.character_sources import SpellSource
from character_content.spells import lists
from engine.spells.spell_list import SpellPick


@attr.dataclass
class WizardDivinerLevel3(class_builder.SubclassLevel3):
    spell_1: Annotated[SpellPick, lists.WIZARD_DIVINATION.up_to(2)]
    spell_2: Annotated[SpellPick, lists.WIZARD_DIVINATION.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(wizard_diviner_features.DivinationSavant())
        data.add_feature(wizard_diviner_features.Portent())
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
        data.add_feature(wizard_diviner_features.ExpertDivination())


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
        data.add_feature(wizard_diviner_features.TheThirdEye())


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
            wizard_diviner_features.GreaterPortent(),
            extends=wizard_diviner_features.Portent,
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
