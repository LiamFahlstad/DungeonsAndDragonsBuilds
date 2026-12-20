from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.paladin_base import (
    PaladinMulticlassBuilder,
    PaladinCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import PaladinSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.paladin import paladin_glory_features
from character_content.features.class_features.paladin import paladin_features
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class PaladinGloryLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            paladin_glory_features.InspiringSmite(),
            extends=paladin_features.ChannelDivinity,
        )
        data.add_feature(
            paladin_glory_features.PeerlessAthlete(),
            extends=paladin_features.ChannelDivinity,
        )
        data.add_spell(Spells.GuidingBolt)
        data.add_spell(Spells.Heroism)


@attr.dataclass
class PaladinGloryLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.EnhanceAbility)
        data.add_spell(Spells.MagicWeapon)


@attr.dataclass
class PaladinGloryLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            paladin_glory_features.AuraOfAlacrity(),
            extends=paladin_features.AuraOfProtection,
        )


@attr.dataclass
class PaladinGloryLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Haste)
        data.add_spell(Spells.ProtectionFromEnergy)


@attr.dataclass
class PaladinGloryLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Compulsion)
        data.add_spell(Spells.FreedomOfMovement)


@attr.dataclass
class PaladinGloryLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(paladin_glory_features.GloriousDefense())


@attr.dataclass
class PaladinGloryLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.LegendLore)
        data.add_spell(Spells.YolandesRegalPresence)


@attr.dataclass
class PaladinGloryLevel20(class_builder.SubclassLevel20):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(paladin_glory_features.LivingLegend())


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
        paladin_level_features: class_builder.BaseClassLevelFeatures,
        paladin_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            paladin_level_features=paladin_level_features,
            paladin_level=paladin_level,
            subclass=PaladinSubclass.OATH_OF_GLORY.value,
            replace_spells=replace_spells,
        )
