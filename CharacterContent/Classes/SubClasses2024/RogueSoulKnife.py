from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.RogueBase import (
    RogueMulticlassBuilder,
    RogueCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import RogueSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Rogue import RogueSoulKnifeFeatures
from model.content.spell_list import SpellPick


@attr.dataclass
class RogueSoulKnifeLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(RogueSoulKnifeFeatures.PsionicPower())
        data.add_feature(RogueSoulKnifeFeatures.PsychicBlades())


@attr.dataclass
class RogueSoulKnifeLevel9(ClassBuilder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            RogueSoulKnifeFeatures.SoulBlades(),
            extends=RogueSoulKnifeFeatures.PsychicBlades,
        )


@attr.dataclass
class RogueSoulKnifeLevel13(ClassBuilder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(RogueSoulKnifeFeatures.PsychicVeil())


@attr.dataclass
class RogueSoulKnifeLevel17(ClassBuilder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            RogueSoulKnifeFeatures.RendMind(),
            extends=RogueSoulKnifeFeatures.PsychicBlades,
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
        rogue_level_features: ClassBuilder.BaseClassLevelFeatures,
        rogue_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            rogue_level_features=rogue_level_features,
            rogue_level=rogue_level,
            subclass=RogueSubclass.SOUL_KNIFE.value,
            replace_spells=replace_spells,
        )
