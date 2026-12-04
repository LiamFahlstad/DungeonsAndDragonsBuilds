from typing import Annotated, Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.BardBase import (
    BardMulticlassBuilder,
    BardCustomStarterClassArgs,
)
from Model.Grants import Grants
from Core.Definitions import BardSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Bard import BardMoonFeatures
from CharacterContent.Features.ClassFeatures.Bard import BardFeatures
from CharacterContent.Spells.SpellLists import (
    DruidLevel2Spells,
)
from Model.CharacterSources import SpellSource
from CharacterContent.Spells import Lists
from Model.Content.SpellList import SpellPick


@attr.dataclass
class BardMoonLevel3(ClassBuilder.SubclassLevel3):
    cantrip: Annotated[SpellPick, Lists.DRUID[0]]
    skill_proficiency: Skill

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            BardMoonFeatures.MoonsInspiration(), extends=BardFeatures.BardicInspiration
        )
        data.add_feature(BardMoonFeatures.PrimalLore(skill=self.skill_proficiency))
        data.add_cantrip(self.cantrip, source=SpellSource.CHOSEN)


@attr.dataclass
class BardMoonLevel6(ClassBuilder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(DruidLevel2Spells.MOONBEAM)
        data.add_feature(BardMoonFeatures.BlessingOfMoonlight())


@attr.dataclass
class BardMoonLevel14(ClassBuilder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            BardMoonFeatures.EventidesSplendor(), extends=BardFeatures.BardicInspiration
        )


class BardMoonCustomStarterClassArgs(BardCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=BardSubclass.MOON.value,
            skills=skills,
        )


class BardMoonMulticlassBuilder(BardMulticlassBuilder):

    def __init__(
        self,
        bard_level_features: ClassBuilder.BaseClassLevelFeatures,
        bard_level: int,
        replace_spells: Optional[dict[str, str]] = None,
    ):
        super().__init__(
            bard_level_features=bard_level_features,
            bard_level=bard_level,
            subclass=BardSubclass.MOON.value,
            replace_spells=replace_spells,
        )
