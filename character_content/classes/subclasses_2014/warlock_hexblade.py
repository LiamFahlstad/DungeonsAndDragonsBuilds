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
    warlock_hexblade_features,
)
from engine.spells.spell_list import SpellPick


@attr.dataclass
class WarlockHexbladeLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(warlock_hexblade_features.HexbladeExpandedSpells())
        data.add_feature(warlock_hexblade_features.HexbladesCurse())
        data.add_feature(warlock_hexblade_features.HexWarrior())


@attr.dataclass
class WarlockHexbladeLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(warlock_hexblade_features.AccursedSpecter())


@attr.dataclass
class WarlockHexbladeLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            warlock_hexblade_features.ArmorOfHexes(),
            extends=warlock_hexblade_features.HexbladesCurse,
        )


@attr.dataclass
class WarlockHexbladeLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            warlock_hexblade_features.MasterOfHexes(),
            extends=warlock_hexblade_features.HexbladesCurse,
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
        warlock_level_features: class_builder.BaseClassLevelFeatures,
        warlock_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            warlock_level_features=warlock_level_features,
            warlock_level=warlock_level,
            subclass=WarlockSubclass2014.HEXBLADE.value,
            replace_spells=replace_spells,
        )
