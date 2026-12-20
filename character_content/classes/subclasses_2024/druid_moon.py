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
from character_content.features.subclass_features.druid import druid_moon_features
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class DruidMoonLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(druid_moon_features.CircleForms())
        data.add_feature(druid_moon_features.CircleOfTheMoonSpells())
        data.add_spell(Spells.StarryWisp, source=druid_moon_features.MOON_SPELLS_SOURCE)
        data.add_spell(Spells.CureWounds, source=druid_moon_features.MOON_SPELLS_SOURCE)
        data.add_spell(Spells.Moonbeam, source=druid_moon_features.MOON_SPELLS_SOURCE)


@attr.dataclass
class DruidMoonLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(
            Spells.ConjureAnimals,
            source=druid_moon_features.MOON_SPELLS_SOURCE,
        )


@attr.dataclass
class DruidMoonLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            druid_moon_features.ImprovedCircleForms(),
            extends=druid_moon_features.CircleForms,
        )


@attr.dataclass
class DruidMoonLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(
            Spells.FountOfMoonlight,
            source=druid_moon_features.MOON_SPELLS_SOURCE,
        )


@attr.dataclass
class DruidMoonLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(
            Spells.MassCureWounds,
            source=druid_moon_features.MOON_SPELLS_SOURCE,
        )


@attr.dataclass
class DruidMoonLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(druid_moon_features.MoonlightStep())


@attr.dataclass
class DruidMoonLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            druid_moon_features.LunarForm(), extends=druid_moon_features.MoonlightStep
        )


class DruidMoonCustomStarterClassArgs(DruidCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=DruidSubclass.MOON.value,
            skills=skills,
        )


class DruidMoonMulticlassBuilder(DruidMulticlassBuilder):

    def __init__(
        self,
        druid_level_features: class_builder.BaseClassLevelFeatures,
        druid_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            druid_level_features=druid_level_features,
            druid_level=druid_level,
            subclass=DruidSubclass.MOON.value,
            replace_spells=replace_spells,
        )
