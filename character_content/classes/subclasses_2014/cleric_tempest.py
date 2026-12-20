from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.cleric_base import (
    ClericMulticlassBuilder,
    ClericCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import ClericSubclass2014
from rules.abilities import Skill
from character_content.features.subclass_features_2014.cleric import (
    cleric_tempest_features,
)
from engine.spells.spell_list import SpellPick


@attr.dataclass
class ClericTempestLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(cleric_tempest_features.BonusProficiencies())
        data.add_feature(cleric_tempest_features.WrathOfTheStorm())
        data.add_feature(cleric_tempest_features.TempestDomainSpells())
        data.add_feature(cleric_tempest_features.DestructiveWrathChannelDivinity())


@attr.dataclass
class ClericTempestLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(cleric_tempest_features.ThunderousStrike())


@attr.dataclass
class ClericTempestLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(cleric_tempest_features.Stormborn())


class ClericTempestCustomStarterClassArgs(ClericCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=ClericSubclass2014.TEMPEST.value,
            skills=skills,
        )


class ClericTempestMulticlassBuilder(ClericMulticlassBuilder):

    def __init__(
        self,
        cleric_level_features: class_builder.BaseClassLevelFeatures,
        cleric_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            cleric_level_features=cleric_level_features,
            cleric_level=cleric_level,
            subclass=ClericSubclass2014.TEMPEST.value,
            replace_spells=replace_spells,
        )
