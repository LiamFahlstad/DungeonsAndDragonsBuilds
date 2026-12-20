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
from character_content.features.subclass_features_2014.rogue import (
    rogue_mastermind_features,
)
from engine.spells.spell_list import SpellPick


@attr.dataclass
class RogueMastermindLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(rogue_mastermind_features.MasterOfIntrigue())
        data.add_feature(rogue_mastermind_features.MasterOfTactics())


@attr.dataclass
class RogueMastermindLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(rogue_mastermind_features.InsightfulManipulator())


@attr.dataclass
class RogueMastermindLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(rogue_mastermind_features.Misdirection())


@attr.dataclass
class RogueMastermindLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(rogue_mastermind_features.SoulOfDeceit())


class RogueMastermindCustomStarterClassArgs(RogueCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=RogueSubclass2014.MASTERMIND.value,
            skills=skills,
        )


class RogueMastermindMulticlassBuilder(RogueMulticlassBuilder):

    def __init__(
        self,
        rogue_level_features: class_builder.BaseClassLevelFeatures,
        rogue_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            rogue_level_features=rogue_level_features,
            rogue_level=rogue_level,
            subclass=RogueSubclass2014.MASTERMIND.value,
            replace_spells=replace_spells,
        )
