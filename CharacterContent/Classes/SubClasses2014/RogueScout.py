from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.RogueBase import (
    RogueMulticlassBuilder,
    RogueCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import RogueSubclass2014, Skill
from CharacterContent.Features.SubClassFeatures2014.Rogue import RogueScoutFeatures
from model.content.spell_list import SpellPick


@attr.dataclass
class RogueScoutLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(RogueScoutFeatures.Skirmisher())
        data.add_feature(RogueScoutFeatures.Survivalist())


@attr.dataclass
class RogueScoutLevel9(ClassBuilder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(RogueScoutFeatures.SuperiorMobility())


@attr.dataclass
class RogueScoutLevel13(ClassBuilder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(RogueScoutFeatures.AmbushMaster())


@attr.dataclass
class RogueScoutLevel17(ClassBuilder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(RogueScoutFeatures.SuddenStrike())


class RogueScoutCustomStarterClassArgs(RogueCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=RogueSubclass2014.SCOUT.value,
            skills=skills,
        )


class RogueScoutMulticlassBuilder(RogueMulticlassBuilder):

    def __init__(
        self,
        rogue_level_features: ClassBuilder.BaseClassLevelFeatures,
        rogue_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            rogue_level_features=rogue_level_features,
            rogue_level=rogue_level,
            subclass=RogueSubclass2014.SCOUT.value,
            replace_spells=replace_spells,
        )
