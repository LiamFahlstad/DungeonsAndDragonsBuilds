from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.RangerBase import (
    RangerMulticlassBuilder,
    RangerCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import DamageType, RangerSubclass2014, Skill
from CharacterContent.Features.SubClassFeatures2014.Ranger import (
    RangerDrakewardenFeatures,
)
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class RangerDrakewardenLevel3(ClassBuilder.SubclassLevel3):
    damage_type: Optional[DamageType] = None
    language: Optional[str] = None

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(RangerDrakewardenFeatures.DraconicGift(language=self.language))
        data.add_feature(
            RangerDrakewardenFeatures.DrakeCompanion(damage_type=self.damage_type)
        )
        data.add_cantrip(Spells.Thaumaturgy)


@attr.dataclass
class RangerDrakewardenLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            RangerDrakewardenFeatures.BondOfFangAndScale(),
            extends=RangerDrakewardenFeatures.DrakeCompanion,
        )


@attr.dataclass
class RangerDrakewardenLevel11(ClassBuilder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(RangerDrakewardenFeatures.DrakesBreath())


@attr.dataclass
class RangerDrakewardenLevel15(ClassBuilder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            RangerDrakewardenFeatures.PerfectedBond(),
            extends=RangerDrakewardenFeatures.DrakeCompanion,
        )


class RangerDrakewardenCustomStarterClassArgs(RangerCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=RangerSubclass2014.DRAKEWARDEN.value,
            skills=skills,
        )


class RangerDrakewardenMulticlassBuilder(RangerMulticlassBuilder):

    def __init__(
        self,
        ranger_level_features: ClassBuilder.BaseClassLevelFeatures,
        ranger_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            ranger_level_features=ranger_level_features,
            ranger_level=ranger_level,
            subclass=RangerSubclass2014.DRAKEWARDEN.value,
            replace_spells=replace_spells,
        )
