from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.WizardBase import (
    WizardMulticlassBuilder,
    WizardCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import WizardSubclass2014, Skill
from CharacterContent.Features.SubClassFeatures2014.Wizard import (
    WizardChronurgyFeatures,
)
from model.content.spell_list import SpellPick


@attr.dataclass
class WizardChronurgyLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WizardChronurgyFeatures.ChronalShift())
        data.add_feature(WizardChronurgyFeatures.TemporalAwareness())


@attr.dataclass
class WizardChronurgyLevel6(ClassBuilder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WizardChronurgyFeatures.MomentaryStasis())


@attr.dataclass
class WizardChronurgyLevel10(ClassBuilder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WizardChronurgyFeatures.ArcaneAbeyance())


@attr.dataclass
class WizardChronurgyLevel14(ClassBuilder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WizardChronurgyFeatures.ConvergentFuture())


class WizardChronurgyCustomStarterClassArgs(WizardCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=WizardSubclass2014.CHRONURGY.value,
            skills=skills,
        )


class WizardChronurgyMulticlassBuilder(WizardMulticlassBuilder):

    def __init__(
        self,
        wizard_level_features: ClassBuilder.BaseClassLevelFeatures,
        wizard_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            wizard_level_features=wizard_level_features,
            wizard_level=wizard_level,
            subclass=WizardSubclass2014.CHRONURGY.value,
            replace_spells=replace_spells,
        )
