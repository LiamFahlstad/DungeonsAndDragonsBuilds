from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.fighter_base import (
    FighterMulticlassBuilder,
    FighterCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import FighterSubclass2014
from rules.abilities import Skill
from character_content.features.subclass_features_2014.fighter import (
    fighter_cavalier_features,
)
from engine.spells.spell_list import SpellPick


@attr.dataclass
class FighterCavalierLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(fighter_cavalier_features.BonusProficiency())
        data.add_feature(fighter_cavalier_features.BornToTheSaddle())
        data.add_feature(fighter_cavalier_features.UnwaveringMark())


@attr.dataclass
class FighterCavalierLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(fighter_cavalier_features.WardingManeuver())


@attr.dataclass
class FighterCavalierLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(fighter_cavalier_features.HoldTheLine())


@attr.dataclass
class FighterCavalierLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(fighter_cavalier_features.FerociousCharger())


@attr.dataclass
class FighterCavalierLevel18(class_builder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(fighter_cavalier_features.VigilantDefender())


class FighterCavalierCustomStarterClassArgs(FighterCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=FighterSubclass2014.CAVALIER.value,
            skills=skills,
        )


class FighterCavalierMulticlassBuilder(FighterMulticlassBuilder):

    def __init__(
        self,
        fighter_level_features: class_builder.BaseClassLevelFeatures,
        fighter_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            fighter_level_features=fighter_level_features,
            fighter_level=fighter_level,
            subclass=FighterSubclass2014.CAVALIER.value,
            replace_spells=replace_spells,
        )
