from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.ClericBase import (
    ClericMulticlassBuilder,
    ClericCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import ClericSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Cleric import ClericGraveFeatures
from CharacterContent.Features.ClassFeatures.Cleric import ClericFeatures
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class ClericGraveLevel3(ClassBuilder.SubclassLevel3):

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
            ClericGraveFeatures.PathToTheGrave(), extends=ClericFeatures.ChannelDivinity
        )
        data.add_feature(ClericGraveFeatures.CircleOfMortality())


@attr.dataclass
class ClericGraveLevel5(ClassBuilder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Revivify)
        data.add_spell(Spells.VampiricTouch)


@attr.dataclass
class ClericGraveLevel6(ClassBuilder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ClericGraveFeatures.SentinelAtDeathsDoor())


@attr.dataclass
class ClericGraveLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Blight)
        data.add_spell(Spells.DeathWard)


@attr.dataclass
class ClericGraveLevel9(ClassBuilder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DispelEvilAndGood)
        data.add_spell(Spells.RaiseDead)


@attr.dataclass
class ClericGraveLevel17(ClassBuilder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ClericGraveFeatures.DivineReaper())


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
        cleric_level_features: ClassBuilder.BaseClassLevelFeatures,
        cleric_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            cleric_level_features=cleric_level_features,
            cleric_level=cleric_level,
            subclass=ClericSubclass.GRAVE.value,
            replace_spells=replace_spells,
        )
