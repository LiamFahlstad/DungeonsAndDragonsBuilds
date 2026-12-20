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
from character_content.features.subclass_features.paladin import (
    paladin_devotion_features,
)
from character_content.features.class_features.paladin import paladin_features
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class PaladinDevotionLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            paladin_devotion_features.SacredWeapon(),
            extends=paladin_features.ChannelDivinity,
        )
        data.add_spell(Spells.ProtectionFromEvilAndGood)
        data.add_spell(Spells.ShieldOfFaith)


@attr.dataclass
class PaladinDevotionLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Aid)
        data.add_spell(Spells.ZoneOfTruth)


@attr.dataclass
class PaladinDevotionLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            paladin_devotion_features.AuraOfDevotion(),
            extends=paladin_features.AuraOfProtection,
        )


@attr.dataclass
class PaladinDevotionLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.BeaconOfHope)
        data.add_spell(Spells.DispelMagic)


@attr.dataclass
class PaladinDevotionLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.FreedomOfMovement)
        data.add_spell(Spells.GuardianOfFaith)


@attr.dataclass
class PaladinDevotionLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            paladin_devotion_features.SmiteOfProtection(),
            extends=paladin_features.AuraOfProtection,
        )


@attr.dataclass
class PaladinDevotionLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Commune)
        data.add_spell(Spells.FlameStrike)


@attr.dataclass
class PaladinDevotionLevel20(class_builder.SubclassLevel20):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            paladin_devotion_features.HolyNimbus(),
            extends=paladin_features.AuraOfProtection,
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
        paladin_level_features: class_builder.BaseClassLevelFeatures,
        paladin_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            paladin_level_features=paladin_level_features,
            paladin_level=paladin_level,
            subclass=PaladinSubclass.OATH_OF_DEVOTION.value,
            replace_spells=replace_spells,
        )
