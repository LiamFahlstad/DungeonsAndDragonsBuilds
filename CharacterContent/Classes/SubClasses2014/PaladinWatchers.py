from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.PaladinBase import (
    PaladinMulticlassBuilder,
    PaladinCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import PaladinSubclass2014, Skill
from CharacterContent.Features.SubClassFeatures2014.Paladin import (
    PaladinWatchersFeatures,
)
from CharacterContent.Features.ClassFeatures.Paladin import PaladinFeatures
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class PaladinWatchersLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(PaladinWatchersFeatures.WatchersSpells())
        data.add_feature(
            PaladinWatchersFeatures.WatchersWill(),
            extends=PaladinFeatures.ChannelDivinity,
        )
        data.add_feature(
            PaladinWatchersFeatures.AbjureTheExtraplanar(),
            extends=PaladinFeatures.ChannelDivinity,
        )
        data.add_spell(Spells.DetectMagic)
        data.add_spell(Spells.Alarm)


@attr.dataclass
class PaladinWatchersLevel5(ClassBuilder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Moonbeam)
        data.add_spell(Spells.SeeInvisibility)


@attr.dataclass
class PaladinWatchersLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(PaladinWatchersFeatures.AuraOfTheSentinel())


@attr.dataclass
class PaladinWatchersLevel9(ClassBuilder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Counterspell)
        data.add_spell(Spells.Nondetection)


@attr.dataclass
class PaladinWatchersLevel13(ClassBuilder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.AuraOfPurity)
        data.add_spell(Spells.Banishment)


@attr.dataclass
class PaladinWatchersLevel15(ClassBuilder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(PaladinWatchersFeatures.VigilantRebuke())


@attr.dataclass
class PaladinWatchersLevel17(ClassBuilder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.HoldMonster)
        data.add_spell(Spells.Scrying)


@attr.dataclass
class PaladinWatchersLevel18(ClassBuilder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            PaladinWatchersFeatures.AuraOfTheSentinelExpansion(),
            extends=PaladinWatchersFeatures.AuraOfTheSentinel,
        )


@attr.dataclass
class PaladinWatchersLevel20(ClassBuilder.SubclassLevel20):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(PaladinWatchersFeatures.MortalBulwark())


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
        paladin_level_features: ClassBuilder.BaseClassLevelFeatures,
        paladin_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            paladin_level_features=paladin_level_features,
            paladin_level=paladin_level,
            subclass=PaladinSubclass2014.WATCHERS.value,
            replace_spells=replace_spells,
        )
