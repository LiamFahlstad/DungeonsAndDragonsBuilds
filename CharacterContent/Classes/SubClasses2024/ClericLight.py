from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.ClericBase import (
    ClericMulticlassBuilder,
    ClericCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import ClericSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Cleric import ClericLightFeatures
from CharacterContent.Features.ClassFeatures.Cleric import ClericFeatures
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class ClericLightLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.BurningHands)
        data.add_spell(Spells.FaerieFire)
        data.add_spell(Spells.ScorchingRay)
        data.add_spell(Spells.SeeInvisibility)
        data.add_feature(
            ClericLightFeatures.RadianceOfTheDawn(),
            extends=ClericFeatures.ChannelDivinity,
        )
        data.add_feature(ClericLightFeatures.WardingFlare())


@attr.dataclass
class ClericLightLevel5(ClassBuilder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Daylight)
        data.add_spell(Spells.Fireball)


@attr.dataclass
class ClericLightLevel6(ClassBuilder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ClericLightFeatures.ImprovedWardingFlare(),
            extends=ClericLightFeatures.WardingFlare,
        )


@attr.dataclass
class ClericLightLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ArcaneEye)
        data.add_spell(Spells.WallOfFire)


@attr.dataclass
class ClericLightLevel9(ClassBuilder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.FlameStrike)
        data.add_spell(Spells.Scrying)


@attr.dataclass
class ClericLightLevel17(ClassBuilder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ClericLightFeatures.CoronaOfLight())


class ClericLightCustomStarterClassArgs(ClericCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=ClericSubclass.LIGHT.value,
            skills=skills,
        )


class ClericLightMulticlassBuilder(ClericMulticlassBuilder):

    def __init__(
        self,
        cleric_level_features: ClassBuilder.BaseClassLevelFeatures,
        cleric_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            cleric_level_features=cleric_level_features,
            cleric_level=cleric_level,
            subclass=ClericSubclass.LIGHT.value,
            replace_spells=replace_spells,
        )
