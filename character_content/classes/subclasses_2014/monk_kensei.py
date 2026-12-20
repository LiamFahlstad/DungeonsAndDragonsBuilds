from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.monk_base import (
    MonkMulticlassBuilder,
    MonkCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.abilities import Ability, Skill
from rules.classes import MonkSubclass2014
from character_content.features.subclass_features_2014.monk import monk_kensei_features
from engine.spells.spell_list import SpellPick


@attr.dataclass
class MonkKenseiLevel3(class_builder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(monk_kensei_features.KenseiWeapons())
        data.add_feature(monk_kensei_features.AgileParry())
        data.add_feature(monk_kensei_features.KenseiShot())
        data.add_feature(monk_kensei_features.WayOfTheBrush())


@attr.dataclass
class MonkKenseiLevel6(class_builder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            monk_kensei_features.MagicKenseiWeapons(),
            extends=monk_kensei_features.KenseiWeapons,
        )
        data.add_feature(monk_kensei_features.DeftStrike())


@attr.dataclass
class MonkKenseiLevel11(class_builder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(monk_kensei_features.SharpenTheBlade())


@attr.dataclass
class MonkKenseiLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(monk_kensei_features.UnearringAccuracy())


class MonkKenseiCustomStarterClassArgs(MonkCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
        monk_level: int,
        unarmed_strike: Ability,
    ):
        super().__init__(
            subclass=MonkSubclass2014.KENSEI.value,
            skills=skills,
            monk_level=monk_level,
            unarmed_strike=unarmed_strike,
        )


class MonkKenseiMulticlassBuilder(MonkMulticlassBuilder):

    def __init__(
        self,
        monk_level_features: class_builder.BaseClassLevelFeatures,
        monk_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            monk_level_features=monk_level_features,
            monk_level=monk_level,
            subclass=MonkSubclass2014.KENSEI.value,
            replace_spells=replace_spells,
        )
