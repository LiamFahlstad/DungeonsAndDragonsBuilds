from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.ranger_base import (
    RangerMulticlassBuilder,
    RangerCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.damage import DamageType
from rules.classes import RangerSubclass2014
from rules.abilities import Skill
from character_content.features.subclass_features_2014.ranger import (
    ranger_drakewarden_features,
)
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class RangerDrakewardenLevel3(class_builder.SubclassLevel3):
    damage_type: Optional[DamageType] = None
    language: Optional[str] = None

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ranger_drakewarden_features.DraconicGift(language=self.language)
        )
        data.add_feature(
            ranger_drakewarden_features.DrakeCompanion(damage_type=self.damage_type)
        )
        data.add_cantrip(Spells.Thaumaturgy)


@attr.dataclass
class RangerDrakewardenLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ranger_drakewarden_features.BondOfFangAndScale(),
            extends=ranger_drakewarden_features.DrakeCompanion,
        )


@attr.dataclass
class RangerDrakewardenLevel11(class_builder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ranger_drakewarden_features.DrakesBreath())


@attr.dataclass
class RangerDrakewardenLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ranger_drakewarden_features.PerfectedBond(),
            extends=ranger_drakewarden_features.DrakeCompanion,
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
        ranger_level_features: class_builder.BaseClassLevelFeatures,
        ranger_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            ranger_level_features=ranger_level_features,
            ranger_level=ranger_level,
            subclass=RangerSubclass2014.DRAKEWARDEN.value,
            replace_spells=replace_spells,
        )
