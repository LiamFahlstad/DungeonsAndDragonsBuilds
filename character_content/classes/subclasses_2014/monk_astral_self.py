from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.monk_base import (
    MonkMulticlassBuilder,
    MonkCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.abilities import Ability, Skill
from rules.classes import MonkSubclass2014
from character_content.features.subclass_features_2014.monk import (
    monk_astral_self_features,
)
from engine.spells.spell_list import SpellPick


@attr.dataclass
class MonkAstralSelfLevel3(class_builder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(monk_astral_self_features.ArmsOfTheAstralSelf())


@attr.dataclass
class MonkAstralSelfLevel6(class_builder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            monk_astral_self_features.VisageOfTheAstralSelf(),
            extends=monk_astral_self_features.ArmsOfTheAstralSelf,
        )


@attr.dataclass
class MonkAstralSelfLevel11(class_builder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(monk_astral_self_features.BodyOfTheAstralSelf())


@attr.dataclass
class MonkAstralSelfLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(monk_astral_self_features.AwakenedAstralSelf())


class MonkAstralSelfCustomStarterClassArgs(MonkCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
        monk_level: int,
        unarmed_strike: Ability,
    ):
        super().__init__(
            subclass=MonkSubclass2014.ASTRAL_SELF.value,
            skills=skills,
            monk_level=monk_level,
            unarmed_strike=unarmed_strike,
        )


class MonkAstralSelfMulticlassBuilder(MonkMulticlassBuilder):

    def __init__(
        self,
        monk_level_features: class_builder.BaseClassLevelFeatures,
        monk_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            monk_level_features=monk_level_features,
            monk_level=monk_level,
            subclass=MonkSubclass2014.ASTRAL_SELF.value,
            replace_spells=replace_spells,
        )
