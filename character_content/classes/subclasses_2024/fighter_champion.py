from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.fighter_base import (
    FighterMulticlassBuilder,
    FighterCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import FighterSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.fighter import (
    fighter_champion_features,
)
from character_content.features.class_features.fighter import fighter_features
from engine.spells.spell_list import SpellPick


@attr.dataclass
class FighterChampionLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(fighter_champion_features.ImprovedCritical())
        data.add_feature(fighter_champion_features.RemarkableAthlete())


@attr.dataclass
class FighterChampionLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            fighter_champion_features.AdditionalFightingStyle(),
            extends=fighter_features.FightingStyle,
        )


@attr.dataclass
class FighterChampionLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(fighter_champion_features.HeroicWarrior())


@attr.dataclass
class FighterChampionLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            fighter_champion_features.SuperiorCritical(),
            extends=fighter_champion_features.ImprovedCritical,
        )


@attr.dataclass
class FighterChampionLevel18(class_builder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(fighter_champion_features.Survivor())


class FighterChampionCustomStarterClassArgs(FighterCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=FighterSubclass.CHAMPION.value,
            skills=skills,
        )


class FighterChampionMulticlassBuilder(FighterMulticlassBuilder):

    def __init__(
        self,
        fighter_level_features: class_builder.BaseClassLevelFeatures,
        fighter_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            fighter_level_features=fighter_level_features,
            fighter_level=fighter_level,
            subclass=FighterSubclass.CHAMPION.value,
            replace_spells=replace_spells,
        )
