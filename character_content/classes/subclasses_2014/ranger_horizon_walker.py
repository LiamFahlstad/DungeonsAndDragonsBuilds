from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.ranger_base import (
    RangerMulticlassBuilder,
    RangerCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import RangerSubclass2014
from rules.abilities import Skill
from character_content.features.subclass_features_2014.ranger import (
    ranger_horizon_walker_features,
)
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class RangerHorizonWalkerLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ranger_horizon_walker_features.HorizonWalkerSpells())
        data.add_feature(ranger_horizon_walker_features.DetectPortal())
        data.add_feature(ranger_horizon_walker_features.PlanarWarrior())
        data.add_spell(Spells.ProtectionFromEvilAndGood)


@attr.dataclass
class RangerHorizonWalkerLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.MistyStep)


@attr.dataclass
class RangerHorizonWalkerLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ranger_horizon_walker_features.EtherealStep())


@attr.dataclass
class RangerHorizonWalkerLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Haste)


@attr.dataclass
class RangerHorizonWalkerLevel11(class_builder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ranger_horizon_walker_features.DistantStrike())


@attr.dataclass
class RangerHorizonWalkerLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Banishment)


@attr.dataclass
class RangerHorizonWalkerLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ranger_horizon_walker_features.SpectralDefense())


@attr.dataclass
class RangerHorizonWalkerLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.TeleportationCircle)


class RangerHorizonWalkerCustomStarterClassArgs(RangerCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=RangerSubclass2014.HORIZON_WALKER.value,
            skills=skills,
        )


class RangerHorizonWalkerMulticlassBuilder(RangerMulticlassBuilder):

    def __init__(
        self,
        ranger_level_features: class_builder.BaseClassLevelFeatures,
        ranger_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            ranger_level_features=ranger_level_features,
            ranger_level=ranger_level,
            subclass=RangerSubclass2014.HORIZON_WALKER.value,
            replace_spells=replace_spells,
        )
