from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.BarbarianBase import (
    BarbarianMulticlassBuilder,
    BarbarianCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import BarbarianStormEnvironment, BarbarianSubclass2014, Skill
from CharacterContent.Features.SubClassFeatures2014.Barbarian import (
    BarbarianPathOfTheStormHeraldFeatures,
)
from CharacterContent.Features.ClassFeatures.Barbarian import BarbarianFeatures
from model.content.spell_list import SpellPick


@attr.dataclass
class BarbarianStormHeraldLevel3(ClassBuilder.SubclassLevel3):
    environment: BarbarianStormEnvironment

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            BarbarianPathOfTheStormHeraldFeatures.StormAura(
                environment=self.environment
            ),
            extends=BarbarianFeatures.Rage,
        )


@attr.dataclass
class BarbarianStormHeraldLevel6(ClassBuilder.SubclassLevel6):
    environment: BarbarianStormEnvironment

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            BarbarianPathOfTheStormHeraldFeatures.StormSoul(
                environment=self.environment
            )
        )


@attr.dataclass
class BarbarianStormHeraldLevel10(ClassBuilder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(BarbarianPathOfTheStormHeraldFeatures.ShieldingStorm())


@attr.dataclass
class BarbarianStormHeraldLevel14(ClassBuilder.SubclassLevel14):
    environment: BarbarianStormEnvironment

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            BarbarianPathOfTheStormHeraldFeatures.RagingStorm(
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
        barbarian_level_features: ClassBuilder.BaseClassLevelFeatures,
        barbarian_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            barbarian_level_features=barbarian_level_features,
            barbarian_level=barbarian_level,
            subclass=BarbarianSubclass2014.PATH_OF_THE_STORM_HERALD.value,
            replace_spells=replace_spells,
        )
