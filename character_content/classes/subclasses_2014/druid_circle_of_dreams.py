from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.druid_base import (
    DruidMulticlassBuilder,
    DruidCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import DruidSubclass2014
from rules.abilities import Skill
from character_content.features.subclass_features_2014.druid import (
    druid_dreams_features,
)
from engine.spells.spell_list import SpellPick


@attr.dataclass
class DruidDreamsLevel3(class_builder.SubclassLevel3):
    """Note: the source text grants Balm of the Summer Court at 2nd level; it is folded into this
    3rd-level grant because 2014-edition subclasses attach onto the shared, 2024-unified base-class
    progression, which selects a subclass at 3rd level."""

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(druid_dreams_features.BalmOfTheSummerCourt())


@attr.dataclass
class DruidDreamsLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(druid_dreams_features.HearthOfMoonlightAndShadow())


@attr.dataclass
class DruidDreamsLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(druid_dreams_features.HiddenPaths())


@attr.dataclass
class DruidDreamsLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(druid_dreams_features.WalkerInDreams())


class DruidDreamsCustomStarterClassArgs(DruidCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=DruidSubclass2014.DREAMS.value,
            skills=skills,
        )


class DruidDreamsMulticlassBuilder(DruidMulticlassBuilder):

    def __init__(
        self,
        druid_level_features: class_builder.BaseClassLevelFeatures,
        druid_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            druid_level_features=druid_level_features,
            druid_level=druid_level,
            subclass=DruidSubclass2014.DREAMS.value,
            replace_spells=replace_spells,
        )
