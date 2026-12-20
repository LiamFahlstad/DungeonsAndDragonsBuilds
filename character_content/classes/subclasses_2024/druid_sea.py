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
from character_content.features.subclass_features.druid import druid_sea_features
from character_content.features.class_features.druid import druid_features
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class DruidSeaLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(druid_sea_features.CircleOfTheSeaSpells())
        data.add_feature(
            druid_sea_features.WrathOfTheSea(), extends=druid_features.WildShape
        )
        data.add_spell(Spells.FogCloud, source="Circle of the Sea Spells table")
        data.add_spell(Spells.GustOfWind, source="Circle of the Sea Spells table")
        data.add_spell(Spells.RayOfFrost, source="Circle of the Sea Spells table")
        data.add_spell(Spells.Thunderwave, source="Circle of the Sea Spells table")


@attr.dataclass
class DruidSeaLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.LightningBolt, source="Circle of the Sea Spells table")
        data.add_spell(Spells.WaterBreathing, source="Circle of the Sea Spells table")


@attr.dataclass
class DruidSeaLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            druid_sea_features.AquaticAffinity(),
            extends=druid_sea_features.WrathOfTheSea,
        )


@attr.dataclass
class DruidSeaLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ControlWater, source="Circle of the Sea Spells table")
        data.add_spell(Spells.IceStorm, source="Circle of the Sea Spells table")


@attr.dataclass
class DruidSeaLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ConjureElemental, source="Circle of the Sea Spells table")
        data.add_spell(Spells.HoldMonster, source="Circle of the Sea Spells table")


@attr.dataclass
class DruidSeaLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            druid_sea_features.Stormborn(), extends=druid_sea_features.WrathOfTheSea
        )


@attr.dataclass
class DruidSeaLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            druid_sea_features.OceanicGift(), extends=druid_sea_features.WrathOfTheSea
        )


class DruidSeaCustomStarterClassArgs(DruidCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=DruidSubclass.SEA.value,
            skills=skills,
        )


class DruidSeaMulticlassBuilder(DruidMulticlassBuilder):

    def __init__(
        self,
        druid_level_features: class_builder.BaseClassLevelFeatures,
        druid_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            druid_level_features=druid_level_features,
            druid_level=druid_level,
            subclass=DruidSubclass.SEA.value,
            replace_spells=replace_spells,
        )
