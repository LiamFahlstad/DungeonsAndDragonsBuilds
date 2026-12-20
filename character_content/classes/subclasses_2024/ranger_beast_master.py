from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.ranger_base import (
    RangerMulticlassBuilder,
    RangerCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.damage import DamageType
from rules.classes import RangerSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.ranger import (
    ranger_beast_master_features,
)
from character_content.features.class_features.ranger.primal_companions import (
    CompanionType,
)
from engine.spells.spell_list import SpellPick


@attr.dataclass
class RangerBeastMasterLevel3(class_builder.SubclassLevel3):
    companion_type: CompanionType
    damage_type: Optional[DamageType] = None

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ranger_beast_master_features.PrimalCompanion(
                companion_type=self.companion_type,
                damage_type=self.damage_type,
            )
        )


@attr.dataclass
class RangerBeastMasterLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ranger_beast_master_features.ExceptionalTraining(),
            extends=ranger_beast_master_features.PrimalCompanion,
        )


@attr.dataclass
class RangerBeastMasterLevel11(class_builder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ranger_beast_master_features.BestialFury(),
            extends=ranger_beast_master_features.PrimalCompanion,
        )


@attr.dataclass
class RangerBeastMasterLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ranger_beast_master_features.ShareSpells(),
            extends=ranger_beast_master_features.PrimalCompanion,
        )


class RangerBeastMasterCustomStarterClassArgs(RangerCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=RangerSubclass.BEAST_MASTER.value,
            skills=skills,
        )


class RangerBeastMasterMulticlassBuilder(RangerMulticlassBuilder):

    def __init__(
        self,
        ranger_level_features: class_builder.BaseClassLevelFeatures,
        ranger_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            ranger_level_features=ranger_level_features,
            ranger_level=ranger_level,
            subclass=RangerSubclass.BEAST_MASTER.value,
            replace_spells=replace_spells,
        )
