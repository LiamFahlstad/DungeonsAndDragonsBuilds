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
    paladin_ancients_features,
)
from character_content.features.class_features.paladin import paladin_features
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class PaladinAncientsLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            paladin_ancients_features.NaturesWrath(),
            extends=paladin_features.ChannelDivinity,
        )
        data.add_spell(Spells.EnsnaringStrike)
        data.add_spell(Spells.SpeakWithAnimals)


@attr.dataclass
class PaladinAncientsLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.MistyStep)
        data.add_spell(Spells.Moonbeam)


@attr.dataclass
class PaladinAncientsLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            paladin_ancients_features.AuraOfWarding(),
            extends=paladin_features.AuraOfProtection,
        )


@attr.dataclass
class PaladinAncientsLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.PlantGrowth)
        data.add_spell(Spells.ProtectionFromEnergy)


@attr.dataclass
class PaladinAncientsLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.IceStorm)
        data.add_spell(Spells.Stoneskin)


@attr.dataclass
class PaladinAncientsLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(paladin_ancients_features.UndyingSentinel())


@attr.dataclass
class PaladinAncientsLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.CommuneWithNature)
        data.add_spell(Spells.TreeStride)


@attr.dataclass
class PaladinAncientsLevel20(class_builder.SubclassLevel20):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            paladin_ancients_features.ElderChampion(),
            extends=paladin_features.AuraOfProtection,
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
        paladin_level_features: class_builder.BaseClassLevelFeatures,
        paladin_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            paladin_level_features=paladin_level_features,
            paladin_level=paladin_level,
            subclass=PaladinSubclass.OATH_OF_THE_ANCIENTS.value,
            replace_spells=replace_spells,
        )
