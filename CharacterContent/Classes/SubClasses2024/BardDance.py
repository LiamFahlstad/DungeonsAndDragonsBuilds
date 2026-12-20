from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.BardBase import (
    BardMulticlassBuilder,
    BardCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import BardSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Bard import BardDanceFeatures
from CharacterContent.Features.ClassFeatures.Bard import BardFeatures
from model.content.spell_list import SpellPick


@attr.dataclass
class BardDanceLevel3(ClassBuilder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(BardDanceFeatures.DazzlingFootwork())


@attr.dataclass
class BardDanceLevel6(ClassBuilder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            BardDanceFeatures.InspiringMovement(),
            extends=BardFeatures.BardicInspiration,
        )
        data.add_feature(
            BardDanceFeatures.TandemFootwork(), extends=BardFeatures.BardicInspiration
        )


@attr.dataclass
class BardDanceLevel14(ClassBuilder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(BardDanceFeatures.LeadingEvasion())


class BardDanceCustomStarterClassArgs(BardCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=BardSubclass.DANCE.value,
            skills=skills,
        )


class BardDanceMulticlassBuilder(BardMulticlassBuilder):

    def __init__(
        self,
        bard_level_features: ClassBuilder.BaseClassLevelFeatures,
        bard_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            bard_level_features=bard_level_features,
            bard_level=bard_level,
            subclass=BardSubclass.DANCE.value,
            replace_spells=replace_spells,
        )
