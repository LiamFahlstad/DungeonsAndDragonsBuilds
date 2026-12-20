from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.BarbarianBase import (
    BarbarianMulticlassBuilder,
    BarbarianCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import BarbarianSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Barbarian import (
    BarbarianPathOfTheWildHeartFeatures,
)
from CharacterContent.Features.ClassFeatures.Barbarian import BarbarianFeatures
from model.content.spell_list import SpellPick


@attr.dataclass
class BarbarianWildHeartLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(BarbarianPathOfTheWildHeartFeatures.AnimalSpeaker())
        data.add_feature(
            BarbarianPathOfTheWildHeartFeatures.RageOfTheWilds(),
            extends=BarbarianFeatures.Rage,
        )


@attr.dataclass
class BarbarianWildHeartLevel6(ClassBuilder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(BarbarianPathOfTheWildHeartFeatures.AspectOfTheWilds())


@attr.dataclass
class BarbarianWildHeartLevel10(ClassBuilder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(BarbarianPathOfTheWildHeartFeatures.NatureSpeaker())


@attr.dataclass
class BarbarianWildHeartLevel14(ClassBuilder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            BarbarianPathOfTheWildHeartFeatures.PowerOfTheWilds(),
            extends=BarbarianFeatures.Rage,
        )


class BarbarianWildHeartCustomStarterClassArgs(BarbarianCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=BarbarianSubclass.PATH_OF_THE_WILD_HEART.value,
            skills=skills,
        )


class BarbarianWildHeartMulticlassBuilder(BarbarianMulticlassBuilder):

    def __init__(
        self,
        barbarian_level_features: ClassBuilder.BaseClassLevelFeatures,
        barbarian_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            barbarian_level_features=barbarian_level_features,
            barbarian_level=barbarian_level,
            subclass=BarbarianSubclass.PATH_OF_THE_WILD_HEART.value,
            replace_spells=replace_spells,
        )
