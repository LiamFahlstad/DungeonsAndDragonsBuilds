from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.DruidBase import (
    DruidMulticlassBuilder,
    DruidCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import DruidSubclass2014, Skill
from CharacterContent.Features.ClassFeatures.Druid import DruidFeatures
from CharacterContent.Features.SubClassFeatures2014.Druid import DruidSporesFeatures
from model.content.spell_list import SpellPick


@attr.dataclass
class DruidSporesLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(DruidSporesFeatures.CircleSporesSpells())
        data.add_feature(DruidSporesFeatures.HaloOfSpores())
        data.add_feature(
            DruidSporesFeatures.SymbioticEntity(), extends=DruidFeatures.WildShape
        )


@attr.dataclass
class DruidSporesLevel6(ClassBuilder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(DruidSporesFeatures.FungalInfestation())


@attr.dataclass
class DruidSporesLevel10(ClassBuilder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            DruidSporesFeatures.SpreadingSpores(),
            extends=DruidSporesFeatures.SymbioticEntity,
        )


@attr.dataclass
class DruidSporesLevel14(ClassBuilder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(DruidSporesFeatures.FungalBody())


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
        druid_level_features: ClassBuilder.BaseClassLevelFeatures,
        druid_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            druid_level_features=druid_level_features,
            druid_level=druid_level,
            subclass=DruidSubclass2014.SPORES.value,
            replace_spells=replace_spells,
        )
