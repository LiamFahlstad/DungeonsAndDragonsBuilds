from typing import Annotated, Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.BardBase import (
    BardMulticlassBuilder,
    BardCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import BardSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Bard import BardMoonFeatures
from CharacterContent.Features.ClassFeatures.Bard import BardFeatures
from model.character_sources import SpellSource
from CharacterContent.Spells import Lists
from model.content.spell_list import SpellPick
from CharacterContent.Spells import SpellClasses as Spells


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
        data.add_spell(Spells.Moonbeam)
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
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            bard_level_features=bard_level_features,
            bard_level=bard_level,
            subclass=BardSubclass.MOON.value,
            replace_spells=replace_spells,
        )
