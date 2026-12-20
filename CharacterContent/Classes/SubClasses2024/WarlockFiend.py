from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.WarlockBase import (
    WarlockMulticlassBuilder,
    WarlockCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import WarlockSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Warlock import WarlockFiendFeatures
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class WarlockFiendLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WarlockFiendFeatures.FiendSpells())
        data.add_feature(WarlockFiendFeatures.DarkOnesBlessing())
        data.add_spell(Spells.BurningHands)
        data.add_spell(Spells.Command)
        data.add_spell(Spells.ScorchingRay)
        data.add_spell(Spells.Suggestion)


@attr.dataclass
class WarlockFiendLevel5(ClassBuilder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Fireball)
        data.add_spell(Spells.StinkingCloud)


@attr.dataclass
class WarlockFiendLevel6(ClassBuilder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WarlockFiendFeatures.DarkOnesOwnLuck())


@attr.dataclass
class WarlockFiendLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.FireShield)
        data.add_spell(Spells.WallOfFire)


@attr.dataclass
class WarlockFiendLevel9(ClassBuilder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Geas)
        data.add_spell(Spells.InsectPlague)


@attr.dataclass
class WarlockFiendLevel10(ClassBuilder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WarlockFiendFeatures.FiendishResilience())


@attr.dataclass
class WarlockFiendLevel14(ClassBuilder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WarlockFiendFeatures.HurlThroughHell())


class WarlockFiendCustomStarterClassArgs(WarlockCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=WarlockSubclass.THE_FIEND.value,
            skills=skills,
        )


class WarlockFiendMulticlassBuilder(WarlockMulticlassBuilder):

    def __init__(
        self,
        warlock_level_features: ClassBuilder.BaseClassLevelFeatures,
        warlock_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            warlock_level_features=warlock_level_features,
            warlock_level=warlock_level,
            subclass=WarlockSubclass.THE_FIEND.value,
            replace_spells=replace_spells,
        )
