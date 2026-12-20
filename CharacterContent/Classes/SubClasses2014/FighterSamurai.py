from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.FighterBase import (
    FighterMulticlassBuilder,
    FighterCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import FighterSubclass2014, Skill
from CharacterContent.Features.SubClassFeatures2014.Fighter import (
    FighterSamuraiFeatures,
)
from model.content.spell_list import SpellPick


@attr.dataclass
class FighterSamuraiLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(FighterSamuraiFeatures.BonusProficiency())
        data.add_feature(FighterSamuraiFeatures.FightingSpirit())


@attr.dataclass
class FighterSamuraiLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(FighterSamuraiFeatures.ElegantCourtier())


@attr.dataclass
class FighterSamuraiLevel10(ClassBuilder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            FighterSamuraiFeatures.TirelessSpirit(),
            extends=FighterSamuraiFeatures.FightingSpirit,
        )


@attr.dataclass
class FighterSamuraiLevel15(ClassBuilder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(FighterSamuraiFeatures.RapidStrike())


@attr.dataclass
class FighterSamuraiLevel18(ClassBuilder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(FighterSamuraiFeatures.StrengthBeforeDeath())


class FighterSamuraiCustomStarterClassArgs(FighterCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=FighterSubclass2014.SAMURAI.value,
            skills=skills,
        )


class FighterSamuraiMulticlassBuilder(FighterMulticlassBuilder):

    def __init__(
        self,
        fighter_level_features: ClassBuilder.BaseClassLevelFeatures,
        fighter_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            fighter_level_features=fighter_level_features,
            fighter_level=fighter_level,
            subclass=FighterSubclass2014.SAMURAI.value,
            replace_spells=replace_spells,
        )
