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
    RangerSwarmkeeperFeatures,
)
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class RangerSwarmkeeperLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(RangerSwarmkeeperFeatures.GatheredSwarm())
        data.add_feature(RangerSwarmkeeperFeatures.SwarmkeeperMagic())
        data.add_cantrip(Spells.MageHand)
        data.add_spell(Spells.FaerieFire)


@attr.dataclass
class RangerSwarmkeeperLevel5(ClassBuilder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Web)


@attr.dataclass
class RangerSwarmkeeperLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(RangerSwarmkeeperFeatures.WrithingTide())


@attr.dataclass
class RangerSwarmkeeperLevel9(ClassBuilder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.GaseousForm)


@attr.dataclass
class RangerSwarmkeeperLevel11(ClassBuilder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            RangerSwarmkeeperFeatures.MightySwarm(),
            extends=RangerSwarmkeeperFeatures.GatheredSwarm,
        )


@attr.dataclass
class RangerSwarmkeeperLevel13(ClassBuilder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ArcaneEye)


@attr.dataclass
class RangerSwarmkeeperLevel15(ClassBuilder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(RangerSwarmkeeperFeatures.SwarmingDispersal())


@attr.dataclass
class RangerSwarmkeeperLevel17(ClassBuilder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.InsectPlague)


class RangerSwarmkeeperCustomStarterClassArgs(RangerCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=RangerSubclass2014.SWARMKEEPER.value,
            skills=skills,
        )


class RangerSwarmkeeperMulticlassBuilder(RangerMulticlassBuilder):

    def __init__(
        self,
        ranger_level_features: ClassBuilder.BaseClassLevelFeatures,
        ranger_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            ranger_level_features=ranger_level_features,
            ranger_level=ranger_level,
            subclass=RangerSubclass2014.SWARMKEEPER.value,
            replace_spells=replace_spells,
        )
