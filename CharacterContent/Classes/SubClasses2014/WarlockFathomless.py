from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.WarlockBase import (
    WarlockMulticlassBuilder,
    WarlockCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import WarlockSubclass2014, Skill
from CharacterContent.Features.SubClassFeatures2014.Warlock import (
    WarlockFathomlessFeatures,
)
from model.content.spell_list import SpellPick


@attr.dataclass
class WarlockFathomlessLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WarlockFathomlessFeatures.ExpandedSpellList())
        data.add_feature(WarlockFathomlessFeatures.TentacleOfTheDeep())
        data.add_feature(WarlockFathomlessFeatures.GiftOfTheSea())


@attr.dataclass
class WarlockFathomlessLevel6(ClassBuilder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WarlockFathomlessFeatures.OceanicSoul())
        data.add_feature(
            WarlockFathomlessFeatures.GuardianCoil(),
            extends=WarlockFathomlessFeatures.TentacleOfTheDeep,
        )


@attr.dataclass
class WarlockFathomlessLevel10(ClassBuilder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WarlockFathomlessFeatures.GraspingTentacles())


@attr.dataclass
class WarlockFathomlessLevel14(ClassBuilder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WarlockFathomlessFeatures.FathomlessPlunge())


class WarlockFathomlessCustomStarterClassArgs(WarlockCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=WarlockSubclass2014.THE_FATHOMLESS.value,
            skills=skills,
        )


class WarlockFathomlessMulticlassBuilder(WarlockMulticlassBuilder):

    def __init__(
        self,
        warlock_level_features: ClassBuilder.BaseClassLevelFeatures,
        warlock_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            warlock_level_features=warlock_level_features,
            warlock_level=warlock_level,
            subclass=WarlockSubclass2014.THE_FATHOMLESS.value,
            replace_spells=replace_spells,
        )
