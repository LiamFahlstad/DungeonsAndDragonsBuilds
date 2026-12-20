from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.PaladinBase import (
    PaladinMulticlassBuilder,
    PaladinCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import PaladinSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Paladin import PaladinGloryFeatures
from CharacterContent.Features.ClassFeatures.Paladin import PaladinFeatures
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class PaladinGloryLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            PaladinGloryFeatures.InspiringSmite(),
            extends=PaladinFeatures.ChannelDivinity,
        )
        data.add_feature(
            PaladinGloryFeatures.PeerlessAthlete(),
            extends=PaladinFeatures.ChannelDivinity,
        )
        data.add_spell(Spells.GuidingBolt)
        data.add_spell(Spells.Heroism)


@attr.dataclass
class PaladinGloryLevel5(ClassBuilder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.EnhanceAbility)
        data.add_spell(Spells.MagicWeapon)


@attr.dataclass
class PaladinGloryLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            PaladinGloryFeatures.AuraOfAlacrity(),
            extends=PaladinFeatures.AuraOfProtection,
        )


@attr.dataclass
class PaladinGloryLevel9(ClassBuilder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Haste)
        data.add_spell(Spells.ProtectionFromEnergy)


@attr.dataclass
class PaladinGloryLevel13(ClassBuilder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Compulsion)
        data.add_spell(Spells.FreedomOfMovement)


@attr.dataclass
class PaladinGloryLevel15(ClassBuilder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(PaladinGloryFeatures.GloriousDefense())


@attr.dataclass
class PaladinGloryLevel17(ClassBuilder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.LegendLore)
        data.add_spell(Spells.YolandesRegalPresence)


@attr.dataclass
class PaladinGloryLevel20(ClassBuilder.SubclassLevel20):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(PaladinGloryFeatures.LivingLegend())


class PaladinGloryCustomStarterClassArgs(PaladinCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=PaladinSubclass.OATH_OF_GLORY.value,
            skills=skills,
        )


class PaladinGloryMulticlassBuilder(PaladinMulticlassBuilder):

    def __init__(
        self,
        paladin_level_features: ClassBuilder.BaseClassLevelFeatures,
        paladin_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            paladin_level_features=paladin_level_features,
            paladin_level=paladin_level,
            subclass=PaladinSubclass.OATH_OF_GLORY.value,
            replace_spells=replace_spells,
        )
