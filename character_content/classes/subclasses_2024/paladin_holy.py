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
from character_content.features.subclass_features.paladin import paladin_holy_features
from character_content.features.class_features.paladin import paladin_features
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class PaladinHolyLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            paladin_holy_features.BeaconOfLight(),
            extends=paladin_features.ChannelDivinity,
        )
        data.add_spell(Spells.CureWounds)
        data.add_spell(Spells.HealingWord)


@attr.dataclass
class PaladinHolyLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.LesserRestoration)
        data.add_spell(Spells.PrayerOfHealing)


@attr.dataclass
class PaladinHolyLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            paladin_holy_features.LightbringersAura(),
            extends=paladin_features.AuraOfProtection,
        )


@attr.dataclass
class PaladinHolyLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DispelMagic)
        data.add_spell(Spells.MassHealingWord)


@attr.dataclass
class PaladinHolyLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.AuraOfLife)
        data.add_spell(Spells.DeathWard)


@attr.dataclass
class PaladinHolyLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            paladin_holy_features.InfusionOfLight(),
            extends=paladin_features.LayOnHands,
        )


@attr.dataclass
class PaladinHolyLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.GreaterRestoration)
        data.add_spell(Spells.MassCureWounds)


@attr.dataclass
class PaladinHolyLevel20(class_builder.SubclassLevel20):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(paladin_holy_features.HolyDeliverance())


class PaladinHolyCustomStarterClassArgs(PaladinCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=PaladinSubclass.OATH_OF_THE_HOLY.value,
            skills=skills,
        )


class PaladinHolyMulticlassBuilder(PaladinMulticlassBuilder):

    def __init__(
        self,
        paladin_level_features: class_builder.BaseClassLevelFeatures,
        paladin_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            paladin_level_features=paladin_level_features,
            paladin_level=paladin_level,
            subclass=PaladinSubclass.OATH_OF_THE_HOLY.value,
            replace_spells=replace_spells,
        )
