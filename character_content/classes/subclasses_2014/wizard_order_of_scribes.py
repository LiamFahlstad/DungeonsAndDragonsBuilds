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
    wizard_order_of_scribes_features,
)
from engine.spells.spell_list import SpellPick


@attr.dataclass
class WizardOrderOfScribesLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(wizard_order_of_scribes_features.WizardlyQuill())
        data.add_feature(wizard_order_of_scribes_features.AwakenedSpellbook())


@attr.dataclass
class WizardOrderOfScribesLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            wizard_order_of_scribes_features.ManifestMind(),
            extends=wizard_order_of_scribes_features.AwakenedSpellbook,
        )


@attr.dataclass
class WizardOrderOfScribesLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            wizard_order_of_scribes_features.MasterScriviner(),
            extends=wizard_order_of_scribes_features.AwakenedSpellbook,
        )


@attr.dataclass
class WizardOrderOfScribesLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            wizard_order_of_scribes_features.OneWithTheWord(),
            extends=wizard_order_of_scribes_features.AwakenedSpellbook,
        )


class WizardOrderOfScribesCustomStarterClassArgs(WizardCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=WizardSubclass2014.ORDER_OF_SCRIBES.value,
            skills=skills,
        )


class WizardOrderOfScribesMulticlassBuilder(WizardMulticlassBuilder):

    def __init__(
        self,
        wizard_level_features: class_builder.BaseClassLevelFeatures,
        wizard_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            wizard_level_features=wizard_level_features,
            wizard_level=wizard_level,
            subclass=WizardSubclass2014.ORDER_OF_SCRIBES.value,
            replace_spells=replace_spells,
        )
