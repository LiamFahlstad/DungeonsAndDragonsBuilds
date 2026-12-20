from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.paladin_base import (
    PaladinMulticlassBuilder,
    PaladinCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import PaladinSubclass2014
from rules.abilities import Skill
from character_content.features.subclass_features_2014.paladin import (
    paladin_watchers_features,
)
from character_content.features.class_features.paladin import paladin_features
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class PaladinWatchersLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(paladin_watchers_features.WatchersSpells())
        data.add_feature(
            paladin_watchers_features.WatchersWill(),
            extends=paladin_features.ChannelDivinity,
        )
        data.add_feature(
            paladin_watchers_features.AbjureTheExtraplanar(),
            extends=paladin_features.ChannelDivinity,
        )
        data.add_spell(Spells.DetectMagic)
        data.add_spell(Spells.Alarm)


@attr.dataclass
class PaladinWatchersLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Moonbeam)
        data.add_spell(Spells.SeeInvisibility)


@attr.dataclass
class PaladinWatchersLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(paladin_watchers_features.AuraOfTheSentinel())


@attr.dataclass
class PaladinWatchersLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Counterspell)
        data.add_spell(Spells.Nondetection)


@attr.dataclass
class PaladinWatchersLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.AuraOfPurity)
        data.add_spell(Spells.Banishment)


@attr.dataclass
class PaladinWatchersLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(paladin_watchers_features.VigilantRebuke())


@attr.dataclass
class PaladinWatchersLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.HoldMonster)
        data.add_spell(Spells.Scrying)


@attr.dataclass
class PaladinWatchersLevel18(class_builder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            paladin_watchers_features.AuraOfTheSentinelExpansion(),
            extends=paladin_watchers_features.AuraOfTheSentinel,
        )


@attr.dataclass
class PaladinWatchersLevel20(class_builder.SubclassLevel20):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(paladin_watchers_features.MortalBulwark())


class PaladinWatchersCustomStarterClassArgs(PaladinCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=PaladinSubclass2014.WATCHERS.value,
            skills=skills,
        )


class PaladinWatchersMulticlassBuilder(PaladinMulticlassBuilder):

    def __init__(
        self,
        paladin_level_features: class_builder.BaseClassLevelFeatures,
        paladin_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            paladin_level_features=paladin_level_features,
            paladin_level=paladin_level,
            subclass=PaladinSubclass2014.WATCHERS.value,
            replace_spells=replace_spells,
        )
