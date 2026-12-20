from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.rogue_base import (
    RogueMulticlassBuilder,
    RogueCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import RogueSubclass2014
from rules.abilities import Skill
from character_content.features.subclass_features_2014.rogue import rogue_scout_features
from engine.spells.spell_list import SpellPick


@attr.dataclass
class RogueScoutLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(rogue_scout_features.Skirmisher())
        data.add_feature(rogue_scout_features.Survivalist())


@attr.dataclass
class RogueScoutLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(rogue_scout_features.SuperiorMobility())


@attr.dataclass
class RogueScoutLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(rogue_scout_features.AmbushMaster())


@attr.dataclass
class RogueScoutLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(rogue_scout_features.SuddenStrike())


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
        rogue_level_features: class_builder.BaseClassLevelFeatures,
        rogue_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            rogue_level_features=rogue_level_features,
            rogue_level=rogue_level,
            subclass=RogueSubclass2014.SCOUT.value,
            replace_spells=replace_spells,
        )
