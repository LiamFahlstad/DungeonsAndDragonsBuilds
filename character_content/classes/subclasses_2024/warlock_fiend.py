from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.warlock_base import (
    WarlockMulticlassBuilder,
    WarlockCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import WarlockSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.warlock import warlock_fiend_features
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class WarlockFiendLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(warlock_fiend_features.FiendSpells())
        data.add_feature(warlock_fiend_features.DarkOnesBlessing())
        data.add_spell(Spells.BurningHands)
        data.add_spell(Spells.Command)
        data.add_spell(Spells.ScorchingRay)
        data.add_spell(Spells.Suggestion)


@attr.dataclass
class WarlockFiendLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Fireball)
        data.add_spell(Spells.StinkingCloud)


@attr.dataclass
class WarlockFiendLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(warlock_fiend_features.DarkOnesOwnLuck())


@attr.dataclass
class WarlockFiendLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.FireShield)
        data.add_spell(Spells.WallOfFire)


@attr.dataclass
class WarlockFiendLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Geas)
        data.add_spell(Spells.InsectPlague)


@attr.dataclass
class WarlockFiendLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(warlock_fiend_features.FiendishResilience())


@attr.dataclass
class WarlockFiendLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(warlock_fiend_features.HurlThroughHell())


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
        warlock_level_features: class_builder.BaseClassLevelFeatures,
        warlock_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            warlock_level_features=warlock_level_features,
            warlock_level=warlock_level,
            subclass=WarlockSubclass.THE_FIEND.value,
            replace_spells=replace_spells,
        )
