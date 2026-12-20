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
    bard_eloquence_features,
)
from character_content.features.class_features.bard import bard_features
from engine.spells.spell_list import SpellPick


@attr.dataclass
class BardEloquenceLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(bard_eloquence_features.SilverTongue())
        data.add_feature(
            bard_eloquence_features.UnsettlingWords(),
            extends=bard_features.BardicInspiration,
        )


@attr.dataclass
class BardEloquenceLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            bard_eloquence_features.UnfailingInspiration(),
            extends=bard_features.BardicInspiration,
        )
        data.add_feature(bard_eloquence_features.UniversalSpeech())


@attr.dataclass
class BardEloquenceLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            bard_eloquence_features.InfectiousInspiration(),
            extends=bard_features.BardicInspiration,
        )


class BardEloquenceCustomStarterClassArgs(BardCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=BardSubclass2014.ELOQUENCE.value,
            skills=skills,
        )


class BardEloquenceMulticlassBuilder(BardMulticlassBuilder):

    def __init__(
        self,
        bard_level_features: class_builder.BaseClassLevelFeatures,
        bard_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            bard_level_features=bard_level_features,
            bard_level=bard_level,
            subclass=BardSubclass2014.ELOQUENCE.value,
            replace_spells=replace_spells,
        )
