from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.monk_base import (
    MonkMulticlassBuilder,
    MonkCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.abilities import Ability, Skill
from rules.classes import MonkSubclass
from character_content.features.subclass_features.monk import monk_shadow_features
from character_content.features.class_features.monk import monk_features
from engine.spells.spell_list import SpellPick


@attr.dataclass
class MonkShadowLevel3(class_builder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            monk_shadow_features.ShadowArts(), extends=monk_features.MonksFocus
        )


@attr.dataclass
class MonkShadowLevel6(class_builder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(monk_shadow_features.ShadowStep())


@attr.dataclass
class MonkShadowLevel11(class_builder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            monk_shadow_features.ImprovedShadowStep(),
            extends=monk_shadow_features.ShadowStep,
        )


@attr.dataclass
class MonkShadowLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            monk_shadow_features.CloakOfShadows(), extends=monk_features.MonksFocus
        )


class MonkShadowCustomStarterClassArgs(MonkCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
        monk_level: int,
        unarmed_strike: Ability,
    ):
        super().__init__(
            subclass=MonkSubclass.SHADOW.value,
            skills=skills,
            monk_level=monk_level,
            unarmed_strike=unarmed_strike,
        )


class MonkShadowMulticlassBuilder(MonkMulticlassBuilder):

    def __init__(
        self,
        monk_level_features: class_builder.BaseClassLevelFeatures,
        monk_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            monk_level_features=monk_level_features,
            monk_level=monk_level,
            subclass=MonkSubclass.SHADOW.value,
            replace_spells=replace_spells,
        )
