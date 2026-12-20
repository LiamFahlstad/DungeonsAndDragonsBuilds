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
from character_content.features.subclass_features.rogue import rogue_assassin_features
from character_content.features.class_features.rogue import rogue_features
from engine.spells.spell_list import SpellPick


@attr.dataclass
class RogueAssassinLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(rogue_assassin_features.Assassinate())
        data.add_feature(rogue_assassin_features.AssassinsTools())


@attr.dataclass
class RogueAssassinLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(rogue_assassin_features.InfiltrationExpertise())


@attr.dataclass
class RogueAssassinLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            rogue_assassin_features.EnvenomWeapons(), extends=rogue_features.SneakAttack
        )


@attr.dataclass
class RogueAssassinLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(rogue_assassin_features.DeathStrike())


class RogueAssassinCustomStarterClassArgs(RogueCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=RogueSubclass.ASSASSIN.value,
            skills=skills,
        )


class RogueAssassinMulticlassBuilder(RogueMulticlassBuilder):

    def __init__(
        self,
        rogue_level_features: class_builder.BaseClassLevelFeatures,
        rogue_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            rogue_level_features=rogue_level_features,
            rogue_level=rogue_level,
            subclass=RogueSubclass.ASSASSIN.value,
            replace_spells=replace_spells,
        )
