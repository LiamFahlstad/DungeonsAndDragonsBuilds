from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.sorcerer_base import (
    SorcererMulticlassBuilder,
    SorcererCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import SorcererSubclass2014
from rules.abilities import Skill
from character_content.features.subclass_features_2014.sorcerer import (
    sorcerer_storm_sorcery_features,
)
from engine.spells.spell_list import SpellPick


@attr.dataclass
class SorcererStormSorceryLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(sorcerer_storm_sorcery_features.WindSpeaker())
        data.add_feature(sorcerer_storm_sorcery_features.TempestuousMagic())


@attr.dataclass
class SorcererStormSorceryLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(sorcerer_storm_sorcery_features.HeartOfTheStorm())
        data.add_feature(sorcerer_storm_sorcery_features.StormGuide())


@attr.dataclass
class SorcererStormSorceryLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(sorcerer_storm_sorcery_features.StormsFury())


@attr.dataclass
class SorcererStormSorceryLevel18(class_builder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(sorcerer_storm_sorcery_features.WindSoul())


class SorcererStormSorceryCustomStarterClassArgs(SorcererCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=SorcererSubclass2014.STORM.value,
            skills=skills,
        )


class SorcererStormSorceryMulticlassBuilder(SorcererMulticlassBuilder):

    def __init__(
        self,
        sorcerer_level_features: class_builder.BaseClassLevelFeatures,
        sorcerer_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            sorcerer_level_features=sorcerer_level_features,
            sorcerer_level=sorcerer_level,
            subclass=SorcererSubclass2014.STORM.value,
            replace_spells=replace_spells,
        )
