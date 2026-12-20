from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.warlock_base import (
    WarlockMulticlassBuilder,
    WarlockCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import WarlockSubclass2014, WarlockGenieKind
from rules.abilities import Skill
from character_content.features.subclass_features_2014.warlock import (
    warlock_the_genie_features,
)
from engine.spells.spell_list import SpellPick


@attr.dataclass
class WarlockTheGenieLevel3(class_builder.SubclassLevel3):
    genie_kind: WarlockGenieKind

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            warlock_the_genie_features.GenieExpandedSpells(kind=self.genie_kind)
        )
        data.add_feature(warlock_the_genie_features.GeniesVessel(kind=self.genie_kind))


@attr.dataclass
class WarlockTheGenieLevel6(class_builder.SubclassLevel6):
    genie_kind: WarlockGenieKind

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(warlock_the_genie_features.ElementalGift(kind=self.genie_kind))


@attr.dataclass
class WarlockTheGenieLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            warlock_the_genie_features.SanctuaryVessel(),
            extends=warlock_the_genie_features.GeniesVessel,
        )


@attr.dataclass
class WarlockTheGenieLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            warlock_the_genie_features.LimitedWish(),
            extends=warlock_the_genie_features.GeniesVessel,
        )


class WarlockTheGenieCustomStarterClassArgs(WarlockCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=WarlockSubclass2014.THE_GENIE.value,
            skills=skills,
        )


class WarlockTheGenieMulticlassBuilder(WarlockMulticlassBuilder):

    def __init__(
        self,
        warlock_level_features: class_builder.BaseClassLevelFeatures,
        warlock_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            warlock_level_features=warlock_level_features,
            warlock_level=warlock_level,
            subclass=WarlockSubclass2014.THE_GENIE.value,
            replace_spells=replace_spells,
        )
