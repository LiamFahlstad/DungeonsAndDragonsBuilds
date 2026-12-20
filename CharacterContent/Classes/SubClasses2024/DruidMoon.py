from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.DruidBase import (
    DruidCustomStarterClassArgs,
    DruidMulticlassBuilder,
)
from model.grants import Grants
from core.definitions import DruidSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Druid import DruidMoonFeatures
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class DruidMoonLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(DruidMoonFeatures.CircleForms())
        data.add_feature(DruidMoonFeatures.CircleOfTheMoonSpells())
        data.add_spell(Spells.StarryWisp, source=DruidMoonFeatures.MOON_SPELLS_SOURCE)
        data.add_spell(Spells.CureWounds, source=DruidMoonFeatures.MOON_SPELLS_SOURCE)
        data.add_spell(Spells.Moonbeam, source=DruidMoonFeatures.MOON_SPELLS_SOURCE)


@attr.dataclass
class DruidMoonLevel5(ClassBuilder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(
            Spells.ConjureAnimals,
            source=DruidMoonFeatures.MOON_SPELLS_SOURCE,
        )


@attr.dataclass
class DruidMoonLevel6(ClassBuilder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            DruidMoonFeatures.ImprovedCircleForms(),
            extends=DruidMoonFeatures.CircleForms,
        )


@attr.dataclass
class DruidMoonLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(
            Spells.FountOfMoonlight,
            source=DruidMoonFeatures.MOON_SPELLS_SOURCE,
        )


@attr.dataclass
class DruidMoonLevel9(ClassBuilder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(
            Spells.MassCureWounds,
            source=DruidMoonFeatures.MOON_SPELLS_SOURCE,
        )


@attr.dataclass
class DruidMoonLevel10(ClassBuilder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(DruidMoonFeatures.MoonlightStep())


@attr.dataclass
class DruidMoonLevel14(ClassBuilder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            DruidMoonFeatures.LunarForm(), extends=DruidMoonFeatures.MoonlightStep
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
        druid_level_features: ClassBuilder.BaseClassLevelFeatures,
        druid_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            druid_level_features=druid_level_features,
            druid_level=druid_level,
            subclass=DruidSubclass.MOON.value,
            replace_spells=replace_spells,
        )
