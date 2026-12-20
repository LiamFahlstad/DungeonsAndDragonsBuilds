from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.DruidBase import (
    DruidCustomStarterClassArgs,
    DruidMulticlassBuilder,
)
from model.grants import Grants
from core.definitions import DruidLandType, DruidSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Druid import DruidLandFeatures
from CharacterContent.Features.ClassFeatures.Druid import DruidFeatures
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellClass, SpellPick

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
class DruidLandLevel3(ClassBuilder.SubclassLevel3):
    land_type: DruidLandType

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            DruidLandFeatures.CircleOfTheLandSpells(land_type=self.land_type)
        )
        data.add_feature(DruidLandFeatures.LandsAid(), extends=DruidFeatures.WildShape)
        for spell in _LEVEL_3_CIRCLE_SPELLS[self.land_type]:
            data.add_spell(spell, source="Circle of the Land Spells table")


@attr.dataclass
class DruidLandLevel5(ClassBuilder.SubclassLevel5):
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
class DruidLandLevel6(ClassBuilder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(DruidLandFeatures.NaturalRecovery())


@attr.dataclass
class DruidLandLevel7(ClassBuilder.SubclassLevel7):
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
class DruidLandLevel9(ClassBuilder.SubclassLevel9):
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
class DruidLandLevel10(ClassBuilder.SubclassLevel10):
    land_type: DruidLandType

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(DruidLandFeatures.NaturesWard(land_type=self.land_type))


@attr.dataclass
class DruidLandLevel14(ClassBuilder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            DruidLandFeatures.NaturesSanctuary(), extends=DruidFeatures.WildShape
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
        druid_level_features: ClassBuilder.BaseClassLevelFeatures,
        druid_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            druid_level_features=druid_level_features,
            druid_level=druid_level,
            subclass=DruidSubclass.LAND.value,
            replace_spells=replace_spells,
        )
