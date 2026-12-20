from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.druid_base import (
    DruidCustomStarterClassArgs,
    DruidMulticlassBuilder,
)
from engine.character.grants import Grants
from rules.classes import DruidSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.druid import druid_stars_features
from character_content.features.class_features.druid import druid_features
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class DruidStarsLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(druid_stars_features.StarMap())
        data.add_feature(
            druid_stars_features.StarryForm(), extends=druid_features.WildShape
        )
        data.add_spell(Spells.Guidance, source="Star Map")
        data.add_spell(Spells.GuidingBolt, source="Star Map")


@attr.dataclass
class DruidStarsLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(druid_stars_features.CosmicOmen())


@attr.dataclass
class DruidStarsLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            druid_stars_features.TwinklingConstellations(),
            extends=druid_stars_features.StarryForm,
        )


@attr.dataclass
class DruidStarsLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            druid_stars_features.FullOfStars(), extends=druid_stars_features.StarryForm
        )


class DruidStarsCustomStarterClassArgs(DruidCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=DruidSubclass.STARS.value,
            skills=skills,
        )


class DruidStarsMulticlassBuilder(DruidMulticlassBuilder):

    def __init__(
        self,
        druid_level_features: class_builder.BaseClassLevelFeatures,
        druid_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            druid_level_features=druid_level_features,
            druid_level=druid_level,
            subclass=DruidSubclass.STARS.value,
            replace_spells=replace_spells,
        )
