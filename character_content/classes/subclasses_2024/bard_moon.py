from typing import Annotated, Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.bard_base import (
    BardMulticlassBuilder,
    BardCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import BardSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.bard import bard_moon_features
from character_content.features.class_features.bard import bard_features
from engine.character.character_sources import SpellSource
from character_content.spells import lists
from engine.spells.spell_list import SpellPick
from character_content.spells import spell_classes as Spells


@attr.dataclass
class BardMoonLevel3(class_builder.SubclassLevel3):
    cantrip: Annotated[SpellPick, lists.DRUID[0]]
    skill_proficiency: Skill

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            bard_moon_features.MoonsInspiration(),
            extends=bard_features.BardicInspiration,
        )
        data.add_feature(bard_moon_features.PrimalLore(skill=self.skill_proficiency))
        data.add_cantrip(self.cantrip, source=SpellSource.CHOSEN)


@attr.dataclass
class BardMoonLevel6(class_builder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Moonbeam)
        data.add_feature(bard_moon_features.BlessingOfMoonlight())


@attr.dataclass
class BardMoonLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            bard_moon_features.EventidesSplendor(),
            extends=bard_features.BardicInspiration,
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
        bard_level_features: class_builder.BaseClassLevelFeatures,
        bard_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            bard_level_features=bard_level_features,
            bard_level=bard_level,
            subclass=BardSubclass.MOON.value,
            replace_spells=replace_spells,
        )
