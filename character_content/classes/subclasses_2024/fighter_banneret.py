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
from character_content.features.class_features.fighter import fighter_features
from character_content.features.subclass_features.fighter import (
    fighter_banneret_features,
)
from engine.spells.spell_list import SpellPick


@attr.dataclass
class FighterBanneretLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(fighter_banneret_features.KnightlyEnvoy())
        data.add_feature(fighter_banneret_features.GroupRecovery())


@attr.dataclass
class FighterBanneretLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            fighter_banneret_features.TeamTactics(),
            extends=fighter_banneret_features.GroupRecovery,
        )


@attr.dataclass
class FighterBanneretLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            fighter_banneret_features.RallyingSurge(),
            extends=fighter_features.ActionSurge,
        )


@attr.dataclass
class FighterBanneretLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            fighter_banneret_features.SharedResilience(),
            extends=fighter_features.Indomitable,
        )


@attr.dataclass
class FighterBanneretLevel18(class_builder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(fighter_banneret_features.InspiringCommander())


class FighterBanneretCustomStarterClassArgs(FighterCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=FighterSubclass.BANNERET.value,
            skills=skills,
        )


class FighterBanneretMulticlassBuilder(FighterMulticlassBuilder):

    def __init__(
        self,
        fighter_level_features: class_builder.BaseClassLevelFeatures,
        fighter_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            fighter_level_features=fighter_level_features,
            fighter_level=fighter_level,
            subclass=FighterSubclass.BANNERET.value,
            replace_spells=replace_spells,
        )
