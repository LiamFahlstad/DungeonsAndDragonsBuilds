from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.warlock_base import (
    WarlockMulticlassBuilder,
    WarlockCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import WarlockSubclass
from rules.abilities import Skill
from character_content.features.class_features.warlock import warlock_features
from character_content.features.subclass_features.warlock import (
    warlock_celestial_features,
)
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class WarlockCelestialLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(warlock_celestial_features.CelestialSpells())
        data.add_feature(warlock_celestial_features.HealingLight())
        data.add_cantrip(Spells.Light)
        data.add_cantrip(Spells.SacredFlame)
        data.add_spell(Spells.CureWounds)
        data.add_spell(Spells.GuidingBolt)
        data.add_spell(Spells.Aid)
        data.add_spell(Spells.LesserRestoration)


@attr.dataclass
class WarlockCelestialLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Daylight)
        data.add_spell(Spells.Revivify)


@attr.dataclass
class WarlockCelestialLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(warlock_celestial_features.RadiantSoul())


@attr.dataclass
class WarlockCelestialLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.GuardianOfFaith)
        data.add_spell(Spells.WallOfFire)


@attr.dataclass
class WarlockCelestialLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.GreaterRestoration)
        data.add_spell(Spells.SummonCelestial)


@attr.dataclass
class WarlockCelestialLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            warlock_celestial_features.CelestialResilience(),
            extends=warlock_features.MagicalCunning,
        )


@attr.dataclass
class WarlockCelestialLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(warlock_celestial_features.SearingVengeance())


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
        warlock_level_features: class_builder.BaseClassLevelFeatures,
        warlock_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            warlock_level_features=warlock_level_features,
            warlock_level=warlock_level,
            subclass=WarlockSubclass.THE_CELESTIAL.value,
            replace_spells=replace_spells,
        )
