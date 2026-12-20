from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.MonkBase import (
    MonkMulticlassBuilder,
    MonkCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import Ability, MonkSubclass2014, Skill
from CharacterContent.Features.SubClassFeatures2014.Monk import MonkSunSoulFeatures
from model.content.spell_list import SpellPick


@attr.dataclass
class MonkSunSoulLevel3(ClassBuilder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(MonkSunSoulFeatures.RadiantSunBolt())


@attr.dataclass
class MonkSunSoulLevel6(ClassBuilder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(MonkSunSoulFeatures.SearingArcStrike())


@attr.dataclass
class MonkSunSoulLevel11(ClassBuilder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(MonkSunSoulFeatures.SearingSunburst())


@attr.dataclass
class MonkSunSoulLevel17(ClassBuilder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(MonkSunSoulFeatures.SunShield())


class MonkSunSoulCustomStarterClassArgs(MonkCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
        monk_level: int,
        unarmed_strike: Ability,
    ):
        super().__init__(
            subclass=MonkSubclass2014.SUN_SOUL.value,
            skills=skills,
            monk_level=monk_level,
            unarmed_strike=unarmed_strike,
        )


class MonkSunSoulMulticlassBuilder(MonkMulticlassBuilder):

    def __init__(
        self,
        monk_level_features: ClassBuilder.BaseClassLevelFeatures,
        monk_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            monk_level_features=monk_level_features,
            monk_level=monk_level,
            subclass=MonkSubclass2014.SUN_SOUL.value,
            replace_spells=replace_spells,
        )
