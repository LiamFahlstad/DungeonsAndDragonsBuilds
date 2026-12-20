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
from character_content.features.class_features.druid import druid_features
from character_content.features.subclass_features_2014.druid import (
    druid_spores_features,
)
from engine.spells.spell_list import SpellPick


@attr.dataclass
class DruidSporesLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(druid_spores_features.CircleSporesSpells())
        data.add_feature(druid_spores_features.HaloOfSpores())
        data.add_feature(
            druid_spores_features.SymbioticEntity(), extends=druid_features.WildShape
        )


@attr.dataclass
class DruidSporesLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(druid_spores_features.FungalInfestation())


@attr.dataclass
class DruidSporesLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            druid_spores_features.SpreadingSpores(),
            extends=druid_spores_features.SymbioticEntity,
        )


@attr.dataclass
class DruidSporesLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(druid_spores_features.FungalBody())


class DruidSporesCustomStarterClassArgs(DruidCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=DruidSubclass2014.SPORES.value,
            skills=skills,
        )


class DruidSporesMulticlassBuilder(DruidMulticlassBuilder):

    def __init__(
        self,
        druid_level_features: class_builder.BaseClassLevelFeatures,
        druid_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            druid_level_features=druid_level_features,
            druid_level=druid_level,
            subclass=DruidSubclass2014.SPORES.value,
            replace_spells=replace_spells,
        )
