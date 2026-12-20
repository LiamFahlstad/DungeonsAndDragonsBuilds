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
    fighter_samurai_features,
)
from engine.spells.spell_list import SpellPick


@attr.dataclass
class FighterSamuraiLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(fighter_samurai_features.BonusProficiency())
        data.add_feature(fighter_samurai_features.FightingSpirit())


@attr.dataclass
class FighterSamuraiLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(fighter_samurai_features.ElegantCourtier())


@attr.dataclass
class FighterSamuraiLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            fighter_samurai_features.TirelessSpirit(),
            extends=fighter_samurai_features.FightingSpirit,
        )


@attr.dataclass
class FighterSamuraiLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(fighter_samurai_features.RapidStrike())


@attr.dataclass
class FighterSamuraiLevel18(class_builder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(fighter_samurai_features.StrengthBeforeDeath())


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
        fighter_level_features: class_builder.BaseClassLevelFeatures,
        fighter_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            fighter_level_features=fighter_level_features,
            fighter_level=fighter_level,
            subclass=FighterSubclass2014.SAMURAI.value,
            replace_spells=replace_spells,
        )
