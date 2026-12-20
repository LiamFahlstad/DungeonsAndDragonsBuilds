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
    wizard_chronurgy_features,
)
from engine.spells.spell_list import SpellPick


@attr.dataclass
class WizardChronurgyLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(wizard_chronurgy_features.ChronalShift())
        data.add_feature(wizard_chronurgy_features.TemporalAwareness())


@attr.dataclass
class WizardChronurgyLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(wizard_chronurgy_features.MomentaryStasis())


@attr.dataclass
class WizardChronurgyLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(wizard_chronurgy_features.ArcaneAbeyance())


@attr.dataclass
class WizardChronurgyLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(wizard_chronurgy_features.ConvergentFuture())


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
        wizard_level_features: class_builder.BaseClassLevelFeatures,
        wizard_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            wizard_level_features=wizard_level_features,
            wizard_level=wizard_level,
            subclass=WizardSubclass2014.CHRONURGY.value,
            replace_spells=replace_spells,
        )
