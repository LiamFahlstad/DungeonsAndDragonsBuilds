from typing import Optional

import attr

from engine.character.grants import Grants
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.monk_base import (
    MonkCustomStarterClassArgs,
    MonkMulticlassBuilder,
)
from character_content.features.class_features.monk import monk_features
from character_content.features.subclass_features.monk import monk_elements_features
from rules.abilities import Ability, Skill
from rules.classes import MonkSubclass
from engine.spells.spell_list import SpellPick


@attr.dataclass
class MonkElementsLevel3(class_builder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            monk_elements_features.ElementalAttunement(),
            extends=monk_features.MonksFocus,
        )
        data.add_feature(monk_elements_features.ManipulateElements())


@attr.dataclass
class MonkElementsLevel6(class_builder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            monk_elements_features.ElementalBurst(), extends=monk_features.MonksFocus
        )


@attr.dataclass
class MonkElementsLevel11(class_builder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            monk_elements_features.StrideOfTheElements(),
            extends=monk_features.MonksFocus,
        )


@attr.dataclass
class MonkElementsLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            monk_elements_features.ElementalEpitome(), extends=monk_features.MonksFocus
        )


class MonkElementsCustomStarterClassArgs(MonkCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
        monk_level: int,
        unarmed_strike: Ability,
    ):
        super().__init__(
            subclass=MonkSubclass.ELEMENTS.value,
            skills=skills,
            monk_level=monk_level,
            unarmed_strike=unarmed_strike,
        )


class MonkElementsMulticlassBuilder(MonkMulticlassBuilder):

    def __init__(
        self,
        monk_level_features: class_builder.BaseClassLevelFeatures,
        monk_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            monk_level_features=monk_level_features,
            monk_level=monk_level,
            subclass=MonkSubclass.ELEMENTS.value,
            replace_spells=replace_spells,
        )
