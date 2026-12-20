from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.ranger_base import (
    RangerMulticlassBuilder,
    RangerCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import RangerSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.ranger import (
    ranger_winter_walker_features,
)
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class RangerWinterWalkerLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ranger_winter_walker_features.FrigidExplorer())
        data.add_feature(ranger_winter_walker_features.WinterWalkerSpells())
        data.add_feature(ranger_winter_walker_features.HuntersRime())
        data.add_spell(Spells.IceKnife)


@attr.dataclass
class RangerWinterWalkerLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.HoldPerson)


@attr.dataclass
class RangerWinterWalkerLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ranger_winter_walker_features.FortifyingSoul())


@attr.dataclass
class RangerWinterWalkerLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.RemoveCurse)


@attr.dataclass
class RangerWinterWalkerLevel11(class_builder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ranger_winter_walker_features.ChillingRetribution())


@attr.dataclass
class RangerWinterWalkerLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.IceStorm)


@attr.dataclass
class RangerWinterWalkerLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ranger_winter_walker_features.FrozenHaunt())


@attr.dataclass
class RangerWinterWalkerLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ConeOfCold)


class RangerWinterWalkerCustomStarterClassArgs(RangerCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=RangerSubclass.WINTER_WALKER.value,
            skills=skills,
        )


class RangerWinterWalkerMulticlassBuilder(RangerMulticlassBuilder):

    def __init__(
        self,
        ranger_level_features: class_builder.BaseClassLevelFeatures,
        ranger_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            ranger_level_features=ranger_level_features,
            ranger_level=ranger_level,
            subclass=RangerSubclass.WINTER_WALKER.value,
            replace_spells=replace_spells,
        )
