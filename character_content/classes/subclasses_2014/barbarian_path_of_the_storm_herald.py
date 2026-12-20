from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.barbarian_base import (
    BarbarianMulticlassBuilder,
    BarbarianCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import BarbarianStormEnvironment, BarbarianSubclass2014
from rules.abilities import Skill
from character_content.features.subclass_features_2014.barbarian import (
    barbarian_path_of_the_storm_herald_features,
)
from character_content.features.class_features.barbarian import barbarian_features
from engine.spells.spell_list import SpellPick


@attr.dataclass
class BarbarianStormHeraldLevel3(class_builder.SubclassLevel3):
    environment: BarbarianStormEnvironment

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            barbarian_path_of_the_storm_herald_features.StormAura(
                environment=self.environment
            ),
            extends=barbarian_features.Rage,
        )


@attr.dataclass
class BarbarianStormHeraldLevel6(class_builder.SubclassLevel6):
    environment: BarbarianStormEnvironment

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            barbarian_path_of_the_storm_herald_features.StormSoul(
                environment=self.environment
            )
        )


@attr.dataclass
class BarbarianStormHeraldLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(barbarian_path_of_the_storm_herald_features.ShieldingStorm())


@attr.dataclass
class BarbarianStormHeraldLevel14(class_builder.SubclassLevel14):
    environment: BarbarianStormEnvironment

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            barbarian_path_of_the_storm_herald_features.RagingStorm(
                environment=self.environment
            )
        )


class BarbarianStormHeraldCustomStarterClassArgs(BarbarianCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=BarbarianSubclass2014.PATH_OF_THE_STORM_HERALD.value,
            skills=skills,
        )


class BarbarianStormHeraldMulticlassBuilder(BarbarianMulticlassBuilder):

    def __init__(
        self,
        barbarian_level_features: class_builder.BaseClassLevelFeatures,
        barbarian_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            barbarian_level_features=barbarian_level_features,
            barbarian_level=barbarian_level,
            subclass=BarbarianSubclass2014.PATH_OF_THE_STORM_HERALD.value,
            replace_spells=replace_spells,
        )
