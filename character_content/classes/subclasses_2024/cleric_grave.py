from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.cleric_base import (
    ClericMulticlassBuilder,
    ClericCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import ClericSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.cleric import cleric_grave_features
from character_content.features.class_features.cleric import cleric_features
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class ClericGraveLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DetectEvilAndGood)
        data.add_spell(Spells.FalseLife)
        data.add_spell(Spells.GentleRepose)
        data.add_spell(Spells.RayOfEnfeeblement)
        data.add_spell(Spells.SpareTheDying)
        data.add_feature(
            cleric_grave_features.PathToTheGrave(),
            extends=cleric_features.ChannelDivinity,
        )
        data.add_feature(cleric_grave_features.CircleOfMortality())


@attr.dataclass
class ClericGraveLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Revivify)
        data.add_spell(Spells.VampiricTouch)


@attr.dataclass
class ClericGraveLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(cleric_grave_features.SentinelAtDeathsDoor())


@attr.dataclass
class ClericGraveLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Blight)
        data.add_spell(Spells.DeathWard)


@attr.dataclass
class ClericGraveLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DispelEvilAndGood)
        data.add_spell(Spells.RaiseDead)


@attr.dataclass
class ClericGraveLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(cleric_grave_features.DivineReaper())


class ClericGraveCustomStarterClassArgs(ClericCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=ClericSubclass.GRAVE.value,
            skills=skills,
        )


class ClericGraveMulticlassBuilder(ClericMulticlassBuilder):

    def __init__(
        self,
        cleric_level_features: class_builder.BaseClassLevelFeatures,
        cleric_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            cleric_level_features=cleric_level_features,
            cleric_level=cleric_level,
            subclass=ClericSubclass.GRAVE.value,
            replace_spells=replace_spells,
        )
