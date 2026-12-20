from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.PaladinBase import (
    PaladinMulticlassBuilder,
    PaladinCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import PaladinSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Paladin import PaladinDevotionFeatures
from CharacterContent.Features.ClassFeatures.Paladin import PaladinFeatures
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class PaladinDevotionLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            PaladinDevotionFeatures.SacredWeapon(),
            extends=PaladinFeatures.ChannelDivinity,
        )
        data.add_spell(Spells.ProtectionFromEvilAndGood)
        data.add_spell(Spells.ShieldOfFaith)


@attr.dataclass
class PaladinDevotionLevel5(ClassBuilder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Aid)
        data.add_spell(Spells.ZoneOfTruth)


@attr.dataclass
class PaladinDevotionLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            PaladinDevotionFeatures.AuraOfDevotion(),
            extends=PaladinFeatures.AuraOfProtection,
        )


@attr.dataclass
class PaladinDevotionLevel9(ClassBuilder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.BeaconOfHope)
        data.add_spell(Spells.DispelMagic)


@attr.dataclass
class PaladinDevotionLevel13(ClassBuilder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.FreedomOfMovement)
        data.add_spell(Spells.GuardianOfFaith)


@attr.dataclass
class PaladinDevotionLevel15(ClassBuilder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            PaladinDevotionFeatures.SmiteOfProtection(),
            extends=PaladinFeatures.AuraOfProtection,
        )


@attr.dataclass
class PaladinDevotionLevel17(ClassBuilder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Commune)
        data.add_spell(Spells.FlameStrike)


@attr.dataclass
class PaladinDevotionLevel20(ClassBuilder.SubclassLevel20):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            PaladinDevotionFeatures.HolyNimbus(),
            extends=PaladinFeatures.AuraOfProtection,
        )


class PaladinDevotionCustomStarterClassArgs(PaladinCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=PaladinSubclass.OATH_OF_DEVOTION.value,
            skills=skills,
        )


class PaladinDevotionMulticlassBuilder(PaladinMulticlassBuilder):

    def __init__(
        self,
        paladin_level_features: ClassBuilder.BaseClassLevelFeatures,
        paladin_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            paladin_level_features=paladin_level_features,
            paladin_level=paladin_level,
            subclass=PaladinSubclass.OATH_OF_DEVOTION.value,
            replace_spells=replace_spells,
        )
