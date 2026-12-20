from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.ranger_base import (
    RangerMulticlassBuilder,
    RangerCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import RangerSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.ranger import ranger_hunter_features
from engine.spells.spell_list import SpellPick


@attr.dataclass
class ColossusSlayerChoice:
    pass


@attr.dataclass
class HordeBreakerChoice:
    pass


@attr.dataclass
class EscapeTheHordeChoice:
    pass


@attr.dataclass
class MultiattackDefenseChoice:
    pass


@attr.dataclass
class RangerHunterLevel3(class_builder.SubclassLevel3):
    hunters_prey: ColossusSlayerChoice | HordeBreakerChoice

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ranger_hunter_features.HuntersLore())
        if isinstance(self.hunters_prey, HordeBreakerChoice):
            data.add_feature(ranger_hunter_features.HordeBreaker())
        else:
            data.add_feature(ranger_hunter_features.ColossusSlayer())


@attr.dataclass
class RangerHunterLevel7(class_builder.SubclassLevel7):
    defensive_tactics: EscapeTheHordeChoice | MultiattackDefenseChoice

    def add_features(
        self,
        data: Grants,
    ) -> None:
        if isinstance(self.defensive_tactics, MultiattackDefenseChoice):
            data.add_feature(ranger_hunter_features.MultiattackDefense())
        else:
            data.add_feature(ranger_hunter_features.EscapeTheHorde())


@attr.dataclass
class RangerHunterLevel11(class_builder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ranger_hunter_features.SuperiorHuntersPrey())


@attr.dataclass
class RangerHunterLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ranger_hunter_features.SuperiorHuntersDefense())


class RangerHunterCustomStarterClassArgs(RangerCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=RangerSubclass.HUNTER.value,
            skills=skills,
        )


class RangerHunterMulticlassBuilder(RangerMulticlassBuilder):

    def __init__(
        self,
        ranger_level_features: class_builder.BaseClassLevelFeatures,
        ranger_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            ranger_level_features=ranger_level_features,
            ranger_level=ranger_level,
            subclass=RangerSubclass.HUNTER.value,
            replace_spells=replace_spells,
        )
