from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.PaladinBase import (
    PaladinMulticlassBuilder,
    PaladinCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import PaladinSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Paladin import PaladinAncientsFeatures
from CharacterContent.Features.ClassFeatures.Paladin import PaladinFeatures
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class PaladinAncientsLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            PaladinAncientsFeatures.NaturesWrath(),
            extends=PaladinFeatures.ChannelDivinity,
        )
        data.add_spell(Spells.EnsnaringStrike)
        data.add_spell(Spells.SpeakWithAnimals)


@attr.dataclass
class PaladinAncientsLevel5(ClassBuilder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.MistyStep)
        data.add_spell(Spells.Moonbeam)


@attr.dataclass
class PaladinAncientsLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            PaladinAncientsFeatures.AuraOfWarding(),
            extends=PaladinFeatures.AuraOfProtection,
        )


@attr.dataclass
class PaladinAncientsLevel9(ClassBuilder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.PlantGrowth)
        data.add_spell(Spells.ProtectionFromEnergy)


@attr.dataclass
class PaladinAncientsLevel13(ClassBuilder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.IceStorm)
        data.add_spell(Spells.Stoneskin)


@attr.dataclass
class PaladinAncientsLevel15(ClassBuilder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(PaladinAncientsFeatures.UndyingSentinel())


@attr.dataclass
class PaladinAncientsLevel17(ClassBuilder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.CommuneWithNature)
        data.add_spell(Spells.TreeStride)


@attr.dataclass
class PaladinAncientsLevel20(ClassBuilder.SubclassLevel20):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            PaladinAncientsFeatures.ElderChampion(),
            extends=PaladinFeatures.AuraOfProtection,
        )


class PaladinAncientsCustomStarterClassArgs(PaladinCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=PaladinSubclass.OATH_OF_THE_ANCIENTS.value,
            skills=skills,
        )


class PaladinAncientsMulticlassBuilder(PaladinMulticlassBuilder):

    def __init__(
        self,
        paladin_level_features: ClassBuilder.BaseClassLevelFeatures,
        paladin_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            paladin_level_features=paladin_level_features,
            paladin_level=paladin_level,
            subclass=PaladinSubclass.OATH_OF_THE_ANCIENTS.value,
            replace_spells=replace_spells,
        )
