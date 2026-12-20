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
    paladin_vengeance_features,
)
from character_content.features.class_features.paladin import paladin_features
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class PaladinVengeanceLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            paladin_vengeance_features.VowOfEnmity(),
            extends=paladin_features.ChannelDivinity,
        )
        data.add_spell(Spells.Bane)
        data.add_spell(Spells.HuntersMark)


@attr.dataclass
class PaladinVengeanceLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.HoldPerson)
        data.add_spell(Spells.MistyStep)


@attr.dataclass
class PaladinVengeanceLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(paladin_vengeance_features.RelentlessAvenger())


@attr.dataclass
class PaladinVengeanceLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Haste)
        data.add_spell(Spells.ProtectionFromEnergy)


@attr.dataclass
class PaladinVengeanceLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Banishment)
        data.add_spell(Spells.DimensionDoor)


@attr.dataclass
class PaladinVengeanceLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            paladin_vengeance_features.SoulOfVengeance(),
            extends=paladin_vengeance_features.VowOfEnmity,
        )


@attr.dataclass
class PaladinVengeanceLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.HoldMonster)
        data.add_spell(Spells.Scrying)


@attr.dataclass
class PaladinVengeanceLevel20(class_builder.SubclassLevel20):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(paladin_vengeance_features.AvengingAngel())


class PaladinVengeanceCustomStarterClassArgs(PaladinCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=PaladinSubclass.OATH_OF_VENGEANCE.value,
            skills=skills,
        )


class PaladinVengeanceMulticlassBuilder(PaladinMulticlassBuilder):

    def __init__(
        self,
        paladin_level_features: class_builder.BaseClassLevelFeatures,
        paladin_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            paladin_level_features=paladin_level_features,
            paladin_level=paladin_level,
            subclass=PaladinSubclass.OATH_OF_VENGEANCE.value,
            replace_spells=replace_spells,
        )
