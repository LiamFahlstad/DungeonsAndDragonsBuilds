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
    WarlockHexbladeFeatures,
)
from model.content.spell_list import SpellPick


@attr.dataclass
class WarlockHexbladeLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WarlockHexbladeFeatures.HexbladeExpandedSpells())
        data.add_feature(WarlockHexbladeFeatures.HexbladesCurse())
        data.add_feature(WarlockHexbladeFeatures.HexWarrior())


@attr.dataclass
class WarlockHexbladeLevel6(ClassBuilder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WarlockHexbladeFeatures.AccursedSpecter())


@attr.dataclass
class WarlockHexbladeLevel10(ClassBuilder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            WarlockHexbladeFeatures.ArmorOfHexes(),
            extends=WarlockHexbladeFeatures.HexbladesCurse,
        )


@attr.dataclass
class WarlockHexbladeLevel14(ClassBuilder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            WarlockHexbladeFeatures.MasterOfHexes(),
            extends=WarlockHexbladeFeatures.HexbladesCurse,
        )


class WarlockHexbladeCustomStarterClassArgs(WarlockCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=WarlockSubclass2014.HEXBLADE.value,
            skills=skills,
        )


class WarlockHexbladeMulticlassBuilder(WarlockMulticlassBuilder):

    def __init__(
        self,
        warlock_level_features: ClassBuilder.BaseClassLevelFeatures,
        warlock_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            warlock_level_features=warlock_level_features,
            warlock_level=warlock_level,
            subclass=WarlockSubclass2014.HEXBLADE.value,
            replace_spells=replace_spells,
        )
