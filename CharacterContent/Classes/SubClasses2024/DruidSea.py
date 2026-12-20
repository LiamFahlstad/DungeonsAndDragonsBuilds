from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.DruidBase import (
    DruidCustomStarterClassArgs,
    DruidMulticlassBuilder,
)
from model.grants import Grants
from core.definitions import DruidSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Druid import DruidSeaFeatures
from CharacterContent.Features.ClassFeatures.Druid import DruidFeatures
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class DruidSeaLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(DruidSeaFeatures.CircleOfTheSeaSpells())
        data.add_feature(
            DruidSeaFeatures.WrathOfTheSea(), extends=DruidFeatures.WildShape
        )
        data.add_spell(Spells.FogCloud, source="Circle of the Sea Spells table")
        data.add_spell(Spells.GustOfWind, source="Circle of the Sea Spells table")
        data.add_spell(Spells.RayOfFrost, source="Circle of the Sea Spells table")
        data.add_spell(Spells.Thunderwave, source="Circle of the Sea Spells table")


@attr.dataclass
class DruidSeaLevel5(ClassBuilder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.LightningBolt, source="Circle of the Sea Spells table")
        data.add_spell(Spells.WaterBreathing, source="Circle of the Sea Spells table")


@attr.dataclass
class DruidSeaLevel6(ClassBuilder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            DruidSeaFeatures.AquaticAffinity(), extends=DruidSeaFeatures.WrathOfTheSea
        )


@attr.dataclass
class DruidSeaLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ControlWater, source="Circle of the Sea Spells table")
        data.add_spell(Spells.IceStorm, source="Circle of the Sea Spells table")


@attr.dataclass
class DruidSeaLevel9(ClassBuilder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ConjureElemental, source="Circle of the Sea Spells table")
        data.add_spell(Spells.HoldMonster, source="Circle of the Sea Spells table")


@attr.dataclass
class DruidSeaLevel10(ClassBuilder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            DruidSeaFeatures.Stormborn(), extends=DruidSeaFeatures.WrathOfTheSea
        )


@attr.dataclass
class DruidSeaLevel14(ClassBuilder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            DruidSeaFeatures.OceanicGift(), extends=DruidSeaFeatures.WrathOfTheSea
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
        druid_level_features: ClassBuilder.BaseClassLevelFeatures,
        druid_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            druid_level_features=druid_level_features,
            druid_level=druid_level,
            subclass=DruidSubclass.SEA.value,
            replace_spells=replace_spells,
        )
