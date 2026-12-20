from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.RangerBase import (
    RangerMulticlassBuilder,
    RangerCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import RangerSubclass2014, Skill
from CharacterContent.Features.SubClassFeatures2014.Ranger import (
    RangerHorizonWalkerFeatures,
)
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class RangerHorizonWalkerLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(RangerHorizonWalkerFeatures.HorizonWalkerSpells())
        data.add_feature(RangerHorizonWalkerFeatures.DetectPortal())
        data.add_feature(RangerHorizonWalkerFeatures.PlanarWarrior())
        data.add_spell(Spells.ProtectionFromEvilAndGood)


@attr.dataclass
class RangerHorizonWalkerLevel5(ClassBuilder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.MistyStep)


@attr.dataclass
class RangerHorizonWalkerLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(RangerHorizonWalkerFeatures.EtherealStep())


@attr.dataclass
class RangerHorizonWalkerLevel9(ClassBuilder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Haste)


@attr.dataclass
class RangerHorizonWalkerLevel11(ClassBuilder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(RangerHorizonWalkerFeatures.DistantStrike())


@attr.dataclass
class RangerHorizonWalkerLevel13(ClassBuilder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Banishment)


@attr.dataclass
class RangerHorizonWalkerLevel15(ClassBuilder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(RangerHorizonWalkerFeatures.SpectralDefense())


@attr.dataclass
class RangerHorizonWalkerLevel17(ClassBuilder.SubclassLevel17):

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
        ranger_level_features: ClassBuilder.BaseClassLevelFeatures,
        ranger_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            ranger_level_features=ranger_level_features,
            ranger_level=ranger_level,
            subclass=RangerSubclass2014.HORIZON_WALKER.value,
            replace_spells=replace_spells,
        )
