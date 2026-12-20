from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.bard_base import (
    BardMulticlassBuilder,
    BardCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import BardSubclass2014
from rules.abilities import Skill
from character_content.features.subclass_features_2014.bard import (
    bard_whispers_features,
)
from character_content.features.class_features.bard import bard_features
from engine.spells.spell_list import SpellPick


@attr.dataclass
class BardWhispersLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            bard_whispers_features.PsychicBlades(),
            extends=bard_features.BardicInspiration,
        )
        data.add_feature(bard_whispers_features.WordsOfTerror())


@attr.dataclass
class BardWhispersLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(bard_whispers_features.MantleOfWhispers())


@attr.dataclass
class BardWhispersLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(bard_whispers_features.ShadowLore())


class BardWhispersCustomStarterClassArgs(BardCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=BardSubclass2014.WHISPERS.value,
            skills=skills,
        )


class BardWhispersMulticlassBuilder(BardMulticlassBuilder):

    def __init__(
        self,
        bard_level_features: class_builder.BaseClassLevelFeatures,
        bard_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            bard_level_features=bard_level_features,
            bard_level=bard_level,
            subclass=BardSubclass2014.WHISPERS.value,
            replace_spells=replace_spells,
        )
