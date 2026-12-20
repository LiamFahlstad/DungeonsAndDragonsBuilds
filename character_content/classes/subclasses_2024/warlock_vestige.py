from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.warlock_base import (
    WarlockMulticlassBuilder,
    WarlockCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.abilities import Skill
from rules.classes import WarlockSubclass, WarlockVestigeDomain, WarlockVestigeType
from character_content.features.subclass_features.warlock import (
    warlock_vestige_features,
)
from character_content.features.subclass_features.warlock.warlock_vestige_features import (
    VESTIGE_DOMAIN_SPELLS,
)
from engine.spells.spell_list import SpellPick


def _add_domain_spells(data: Grants, domain: WarlockVestigeDomain, level: int) -> None:
    for spell in VESTIGE_DOMAIN_SPELLS[domain][level]:
        data.add_spell(spell, source="Vestige Spells")


@attr.dataclass
class WarlockVestigeLevel3(class_builder.SubclassLevel3):
    vestige_type: WarlockVestigeType
    domain: WarlockVestigeDomain

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(warlock_vestige_features.VestigeCompanion(self.vestige_type))
        data.add_feature(warlock_vestige_features.VestigeSpells(self.domain))
        _add_domain_spells(data, self.domain, 3)


@attr.dataclass
class WarlockVestigeLevel5(class_builder.SubclassLevel5):
    domain: WarlockVestigeDomain

    def add_features(
        self,
        data: Grants,
    ) -> None:
        _add_domain_spells(data, self.domain, 5)


@attr.dataclass
class WarlockVestigeLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            warlock_vestige_features.VestigePower(),
            extends=warlock_vestige_features.VestigeCompanion,
        )


@attr.dataclass
class WarlockVestigeLevel7(class_builder.SubclassLevel7):
    domain: WarlockVestigeDomain

    def add_features(
        self,
        data: Grants,
    ) -> None:
        _add_domain_spells(data, self.domain, 7)


@attr.dataclass
class WarlockVestigeLevel9(class_builder.SubclassLevel9):
    domain: WarlockVestigeDomain

    def add_features(
        self,
        data: Grants,
    ) -> None:
        _add_domain_spells(data, self.domain, 9)


@attr.dataclass
class WarlockVestigeLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(warlock_vestige_features.VestigeRecovery())


@attr.dataclass
class WarlockVestigeLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(warlock_vestige_features.SemblanceOfLife())


class WarlockVestigeCustomStarterClassArgs(WarlockCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=WarlockSubclass.THE_VESTIGE.value,
            skills=skills,
        )


class WarlockVestigeMulticlassBuilder(WarlockMulticlassBuilder):

    def __init__(
        self,
        warlock_level_features: class_builder.BaseClassLevelFeatures,
        warlock_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            warlock_level_features=warlock_level_features,
            warlock_level=warlock_level,
            subclass=WarlockSubclass.THE_VESTIGE.value,
            replace_spells=replace_spells,
        )
