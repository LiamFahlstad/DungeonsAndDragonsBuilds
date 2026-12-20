from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.wizard_base import (
    WizardMulticlassBuilder,
    WizardCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import WizardSubclass2014
from rules.abilities import Skill
from character_content.features.subclass_features_2014.wizard import (
    wizard_graviturgy_features,
)
from engine.spells.spell_list import SpellPick


@attr.dataclass
class WizardGraviturgyLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(wizard_graviturgy_features.AdjustDensity())


@attr.dataclass
class WizardGraviturgyLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(wizard_graviturgy_features.GravityWell())


@attr.dataclass
class WizardGraviturgyLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(wizard_graviturgy_features.ViolentAttraction())


@attr.dataclass
class WizardGraviturgyLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(wizard_graviturgy_features.EventHorizon())


class WizardGraviturgyCustomStarterClassArgs(WizardCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=WizardSubclass2014.GRAVITURGY.value,
            skills=skills,
        )


class WizardGraviturgyMulticlassBuilder(WizardMulticlassBuilder):

    def __init__(
        self,
        wizard_level_features: class_builder.BaseClassLevelFeatures,
        wizard_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            wizard_level_features=wizard_level_features,
            wizard_level=wizard_level,
            subclass=WizardSubclass2014.GRAVITURGY.value,
            replace_spells=replace_spells,
        )
