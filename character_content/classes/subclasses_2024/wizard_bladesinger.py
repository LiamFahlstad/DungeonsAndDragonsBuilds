from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.wizard_base import (
    WizardMulticlassBuilder,
    WizardCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.abilities import Skill
from rules.classes import WizardSubclass
from character_content.features.subclass_features.wizard import (
    wizard_bladesinger_features,
)
from engine.spells.spell_list import SpellPick


@attr.dataclass
class WizardBladesingerLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(wizard_bladesinger_features.Bladesong())
        data.add_feature(
            wizard_bladesinger_features.TrainingInWarAndSong(Skill.ATHLETICS)
        )


@attr.dataclass
class WizardBladesingerLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(wizard_bladesinger_features.ExtraAttack())


@attr.dataclass
class WizardBladesingerLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            wizard_bladesinger_features.SongOfDefense(),
            extends=wizard_bladesinger_features.Bladesong,
        )


@attr.dataclass
class WizardBladesingerLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(wizard_bladesinger_features.SongOfVictory())


class WizardBladesingerCustomStarterClassArgs(WizardCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=WizardSubclass.BLADESINGER.value,
            skills=skills,
        )


class WizardBladesingerMulticlassBuilder(WizardMulticlassBuilder):

    def __init__(
        self,
        wizard_level_features: class_builder.BaseClassLevelFeatures,
        wizard_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            wizard_level_features=wizard_level_features,
            wizard_level=wizard_level,
            subclass=WizardSubclass.BLADESINGER.value,
            replace_spells=replace_spells,
        )
