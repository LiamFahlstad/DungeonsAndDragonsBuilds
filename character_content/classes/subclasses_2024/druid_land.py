from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.druid_base import (
    DruidCustomStarterClassArgs,
    DruidMulticlassBuilder,
)
from engine.character.grants import Grants
from rules.classes import DruidLandType, DruidSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.druid import druid_land_features
from character_content.features.class_features.druid import druid_features
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellClass, SpellPick

# Circle Spells granted by the Circle of the Land Spells feature, keyed by chosen
# land type and the Druid level at which they are gained (3, 5, 7, and 9).
_LEVEL_3_CIRCLE_SPELLS: dict[DruidLandType, list[SpellClass]] = {
    DruidLandType.ARID: [
        Spells.FireBolt,
        Spells.BurningHands,
        Spells.Blur,
    ],
    DruidLandType.POLAR: [
        Spells.RayOfFrost,
        Spells.FogCloud,
        Spells.HoldPerson,
    ],
    DruidLandType.TEMPERATE: [
        Spells.ShockingGrasp,
        Spells.Sleep,
        Spells.MistyStep,
    ],
    DruidLandType.TROPICAL: [
        Spells.AcidSplash,
        Spells.RayOfSickness,
        Spells.Web,
    ],
}

_LEVEL_5_CIRCLE_SPELLS: dict[DruidLandType, SpellClass] = {
    DruidLandType.ARID: Spells.Fireball,
    DruidLandType.POLAR: Spells.SleetStorm,
    DruidLandType.TEMPERATE: Spells.LightningBolt,
    DruidLandType.TROPICAL: Spells.StinkingCloud,
}

_LEVEL_7_CIRCLE_SPELLS: dict[DruidLandType, SpellClass] = {
    DruidLandType.ARID: Spells.Blight,
    DruidLandType.POLAR: Spells.IceStorm,
    DruidLandType.TEMPERATE: Spells.FreedomOfMovement,
    DruidLandType.TROPICAL: Spells.Polymorph,
}

_LEVEL_9_CIRCLE_SPELLS: dict[DruidLandType, SpellClass] = {
    DruidLandType.ARID: Spells.WallOfStone,
    DruidLandType.POLAR: Spells.ConeOfCold,
    DruidLandType.TEMPERATE: Spells.TreeStride,
    DruidLandType.TROPICAL: Spells.InsectPlague,
}


@attr.dataclass
class DruidLandLevel3(class_builder.SubclassLevel3):
    land_type: DruidLandType

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            druid_land_features.CircleOfTheLandSpells(land_type=self.land_type)
        )
        data.add_feature(
            druid_land_features.LandsAid(), extends=druid_features.WildShape
        )
        for spell in _LEVEL_3_CIRCLE_SPELLS[self.land_type]:
            data.add_spell(spell, source="Circle of the Land Spells table")


@attr.dataclass
class DruidLandLevel5(class_builder.SubclassLevel5):
    land_type: DruidLandType

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(
            _LEVEL_5_CIRCLE_SPELLS[self.land_type],
            source="Circle of the Land Spells table",
        )


@attr.dataclass
class DruidLandLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(druid_land_features.NaturalRecovery())


@attr.dataclass
class DruidLandLevel7(class_builder.SubclassLevel7):
    land_type: DruidLandType

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(
            _LEVEL_7_CIRCLE_SPELLS[self.land_type],
            source="Circle of the Land Spells table",
        )


@attr.dataclass
class DruidLandLevel9(class_builder.SubclassLevel9):
    land_type: DruidLandType

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(
            _LEVEL_9_CIRCLE_SPELLS[self.land_type],
            source="Circle of the Land Spells table",
        )


@attr.dataclass
class DruidLandLevel10(class_builder.SubclassLevel10):
    land_type: DruidLandType

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(druid_land_features.NaturesWard(land_type=self.land_type))


@attr.dataclass
class DruidLandLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            druid_land_features.NaturesSanctuary(), extends=druid_features.WildShape
        )


class DruidLandCustomStarterClassArgs(DruidCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=DruidSubclass.LAND.value,
            skills=skills,
        )


class DruidLandMulticlassBuilder(DruidMulticlassBuilder):

    def __init__(
        self,
        druid_level_features: class_builder.BaseClassLevelFeatures,
        druid_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            druid_level_features=druid_level_features,
            druid_level=druid_level,
            subclass=DruidSubclass.LAND.value,
            replace_spells=replace_spells,
        )
