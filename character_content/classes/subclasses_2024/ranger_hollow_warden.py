from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.ranger_base import (
    RangerMulticlassBuilder,
    RangerCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import RangerSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.ranger import (
    ranger_hollow_warden_features,
)
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class RangerHollowWardenLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ranger_hollow_warden_features.HollowWardenSpells())
        data.add_feature(ranger_hollow_warden_features.WrathOfTheWild())
        data.add_spell(Spells.WrathfulSmite)


@attr.dataclass
class RangerHollowWardenLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.AlterSelf)


@attr.dataclass
class RangerHollowWardenLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ranger_hollow_warden_features.HungeringMight(),
            extends=ranger_hollow_warden_features.WrathOfTheWild,
        )


@attr.dataclass
class RangerHollowWardenLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.PhantomSteed)


@attr.dataclass
class RangerHollowWardenLevel11(class_builder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ranger_hollow_warden_features.RotAndViolence(),
            extends=ranger_hollow_warden_features.WrathOfTheWild,
        )


@attr.dataclass
class RangerHollowWardenLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DominateBeast)


@attr.dataclass
class RangerHollowWardenLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ranger_hollow_warden_features.AncientMight(),
            extends=ranger_hollow_warden_features.WrathOfTheWild,
        )


@attr.dataclass
class RangerHollowWardenLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.SteelWindStrike)


class RangerHollowWardenCustomStarterClassArgs(RangerCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=RangerSubclass.HOLLOW_WARDEN.value,
            skills=skills,
        )


class RangerHollowWardenMulticlassBuilder(RangerMulticlassBuilder):

    def __init__(
        self,
        ranger_level_features: class_builder.BaseClassLevelFeatures,
        ranger_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            ranger_level_features=ranger_level_features,
            ranger_level=ranger_level,
            subclass=RangerSubclass.HOLLOW_WARDEN.value,
            replace_spells=replace_spells,
        )
