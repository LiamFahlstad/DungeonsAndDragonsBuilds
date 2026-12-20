from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.RogueBase import (
    RogueMulticlassBuilder,
    RogueCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import RogueSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Rogue import RogueSwashbucklerFeatures
from CharacterContent.Features.ClassFeatures.Rogue import RogueFeatures
from model.content.spell_list import SpellPick


@attr.dataclass
class RogueSwashbucklerLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(RogueSwashbucklerFeatures.FancyFootwork())
        data.add_feature(RogueSwashbucklerFeatures.RakishAudacity())


@attr.dataclass
class RogueSwashbucklerLevel9(ClassBuilder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            RogueSwashbucklerFeatures.Panache(), extends=RogueFeatures.SneakAttack
        )


@attr.dataclass
class RogueSwashbucklerLevel13(ClassBuilder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            RogueSwashbucklerFeatures.DashingStrikes(),
            extends=RogueFeatures.SneakAttack,
        )


@attr.dataclass
class RogueSwashbucklerLevel17(ClassBuilder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(RogueSwashbucklerFeatures.MasterDuelist())


class RogueSwashbucklerCustomStarterClassArgs(RogueCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=RogueSubclass.SWASHBUCKLER.value,
            skills=skills,
        )


class RogueSwashbucklerMulticlassBuilder(RogueMulticlassBuilder):

    def __init__(
        self,
        rogue_level_features: ClassBuilder.BaseClassLevelFeatures,
        rogue_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            rogue_level_features=rogue_level_features,
            rogue_level=rogue_level,
            subclass=RogueSubclass.SWASHBUCKLER.value,
            replace_spells=replace_spells,
        )
