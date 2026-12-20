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
    ranger_swarmkeeper_features,
)
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class RangerSwarmkeeperLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ranger_swarmkeeper_features.GatheredSwarm())
        data.add_feature(ranger_swarmkeeper_features.SwarmkeeperMagic())
        data.add_cantrip(Spells.MageHand)
        data.add_spell(Spells.FaerieFire)


@attr.dataclass
class RangerSwarmkeeperLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Web)


@attr.dataclass
class RangerSwarmkeeperLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ranger_swarmkeeper_features.WrithingTide())


@attr.dataclass
class RangerSwarmkeeperLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.GaseousForm)


@attr.dataclass
class RangerSwarmkeeperLevel11(class_builder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ranger_swarmkeeper_features.MightySwarm(),
            extends=ranger_swarmkeeper_features.GatheredSwarm,
        )


@attr.dataclass
class RangerSwarmkeeperLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ArcaneEye)


@attr.dataclass
class RangerSwarmkeeperLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ranger_swarmkeeper_features.SwarmingDispersal())


@attr.dataclass
class RangerSwarmkeeperLevel17(class_builder.SubclassLevel17):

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
        ranger_level_features: class_builder.BaseClassLevelFeatures,
        ranger_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            ranger_level_features=ranger_level_features,
            ranger_level=ranger_level,
            subclass=RangerSubclass2014.SWARMKEEPER.value,
            replace_spells=replace_spells,
        )
