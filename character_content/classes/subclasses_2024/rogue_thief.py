from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.rogue_base import (
    RogueMulticlassBuilder,
    RogueCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import RogueSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.rogue import rogue_thief_features
from character_content.features.class_features.rogue import rogue_features
from engine.spells.spell_list import SpellPick


@attr.dataclass
class RogueThiefLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(rogue_thief_features.FastHands())
        data.add_feature(rogue_thief_features.SecondStoryWork())


@attr.dataclass
class RogueThiefLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            rogue_thief_features.SupremeSneak(), extends=rogue_features.SneakAttack
        )


@attr.dataclass
class RogueThiefLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(rogue_thief_features.UseMagicDevice())


@attr.dataclass
class RogueThiefLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(rogue_thief_features.ThiefsReflexes())


class RogueThiefCustomStarterClassArgs(RogueCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=RogueSubclass.THIEF.value,
            skills=skills,
        )


class RogueThiefMulticlassBuilder(RogueMulticlassBuilder):

    def __init__(
        self,
        rogue_level_features: class_builder.BaseClassLevelFeatures,
        rogue_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            rogue_level_features=rogue_level_features,
            rogue_level=rogue_level,
            subclass=RogueSubclass.THIEF.value,
            replace_spells=replace_spells,
        )
