from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.WarlockBase import (
    WarlockMulticlassBuilder,
    WarlockCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import WarlockSubclass, Skill
from CharacterContent.Features.ClassFeatures.Warlock import WarlockFeatures
from CharacterContent.Features.SubClassFeatures.Warlock import WarlockCelestialFeatures
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class WarlockCelestialLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WarlockCelestialFeatures.CelestialSpells())
        data.add_feature(WarlockCelestialFeatures.HealingLight())
        data.add_cantrip(Spells.Light)
        data.add_cantrip(Spells.SacredFlame)
        data.add_spell(Spells.CureWounds)
        data.add_spell(Spells.GuidingBolt)
        data.add_spell(Spells.Aid)
        data.add_spell(Spells.LesserRestoration)


@attr.dataclass
class WarlockCelestialLevel5(ClassBuilder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Daylight)
        data.add_spell(Spells.Revivify)


@attr.dataclass
class WarlockCelestialLevel6(ClassBuilder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WarlockCelestialFeatures.RadiantSoul())


@attr.dataclass
class WarlockCelestialLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.GuardianOfFaith)
        data.add_spell(Spells.WallOfFire)


@attr.dataclass
class WarlockCelestialLevel9(ClassBuilder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.GreaterRestoration)
        data.add_spell(Spells.SummonCelestial)


@attr.dataclass
class WarlockCelestialLevel10(ClassBuilder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            WarlockCelestialFeatures.CelestialResilience(),
            extends=WarlockFeatures.MagicalCunning,
        )


@attr.dataclass
class WarlockCelestialLevel14(ClassBuilder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WarlockCelestialFeatures.SearingVengeance())


class WarlockCelestialCustomStarterClassArgs(WarlockCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=WarlockSubclass.THE_CELESTIAL.value,
            skills=skills,
        )


class WarlockCelestialMulticlassBuilder(WarlockMulticlassBuilder):

    def __init__(
        self,
        warlock_level_features: ClassBuilder.BaseClassLevelFeatures,
        warlock_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            warlock_level_features=warlock_level_features,
            warlock_level=warlock_level,
            subclass=WarlockSubclass.THE_CELESTIAL.value,
            replace_spells=replace_spells,
        )
