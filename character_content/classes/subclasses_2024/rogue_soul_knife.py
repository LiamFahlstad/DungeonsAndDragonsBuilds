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
from character_content.features.subclass_features.rogue import rogue_soul_knife_features
from engine.spells.spell_list import SpellPick


@attr.dataclass
class RogueSoulKnifeLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(rogue_soul_knife_features.PsionicPower())
        data.add_feature(rogue_soul_knife_features.PsychicBlades())


@attr.dataclass
class RogueSoulKnifeLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            rogue_soul_knife_features.SoulBlades(),
            extends=rogue_soul_knife_features.PsychicBlades,
        )


@attr.dataclass
class RogueSoulKnifeLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(rogue_soul_knife_features.PsychicVeil())


@attr.dataclass
class RogueSoulKnifeLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            rogue_soul_knife_features.RendMind(),
            extends=rogue_soul_knife_features.PsychicBlades,
        )


class RogueSoulKnifeCustomStarterClassArgs(RogueCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=RogueSubclass.SOUL_KNIFE.value,
            skills=skills,
        )


class RogueSoulKnifeMulticlassBuilder(RogueMulticlassBuilder):

    def __init__(
        self,
        rogue_level_features: class_builder.BaseClassLevelFeatures,
        rogue_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            rogue_level_features=rogue_level_features,
            rogue_level=rogue_level,
            subclass=RogueSubclass.SOUL_KNIFE.value,
            replace_spells=replace_spells,
        )
