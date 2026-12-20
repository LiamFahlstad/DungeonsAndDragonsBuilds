from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.warlock_base import (
    WarlockMulticlassBuilder,
    WarlockCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import WarlockSubclass2014
from rules.abilities import Skill
from character_content.features.subclass_features_2014.warlock import (
    warlock_the_undying_features,
)
from engine.spells.spell_list import SpellPick


@attr.dataclass
class WarlockTheUndyingLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(warlock_the_undying_features.UndyingExpandedSpells())
        data.add_feature(warlock_the_undying_features.AmongTheDead())


@attr.dataclass
class WarlockTheUndyingLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(warlock_the_undying_features.DefyDeath())


@attr.dataclass
class WarlockTheUndyingLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(warlock_the_undying_features.UndyingNature())


@attr.dataclass
class WarlockTheUndyingLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(warlock_the_undying_features.IndestructibleLife())


class WarlockTheUndyingCustomStarterClassArgs(WarlockCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=WarlockSubclass2014.THE_UNDYING.value,
            skills=skills,
        )


class WarlockTheUndyingMulticlassBuilder(WarlockMulticlassBuilder):

    def __init__(
        self,
        warlock_level_features: class_builder.BaseClassLevelFeatures,
        warlock_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            warlock_level_features=warlock_level_features,
            warlock_level=warlock_level,
            subclass=WarlockSubclass2014.THE_UNDYING.value,
            replace_spells=replace_spells,
        )
