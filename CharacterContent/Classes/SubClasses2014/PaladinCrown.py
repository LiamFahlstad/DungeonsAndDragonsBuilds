from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.PaladinBase import (
    PaladinMulticlassBuilder,
    PaladinCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import PaladinSubclass2014, Skill
from CharacterContent.Features.SubClassFeatures2014.Paladin import PaladinCrownFeatures
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class PaladinCrownLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(PaladinCrownFeatures.CrownSpells())
        data.add_feature(PaladinCrownFeatures.ChampionChallenge())
        data.add_feature(PaladinCrownFeatures.TurnTheTide())
        data.add_spell(Spells.Command)
        data.add_spell(Spells.CompelledDuel)


@attr.dataclass
class PaladinCrownLevel5(ClassBuilder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.WardingBond)
        data.add_spell(Spells.ZoneOfTruth)


@attr.dataclass
class PaladinCrownLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(PaladinCrownFeatures.DivineAllegiance())


@attr.dataclass
class PaladinCrownLevel9(ClassBuilder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.AuraOfVitality)
        data.add_spell(Spells.SpiritGuardians)


@attr.dataclass
class PaladinCrownLevel13(ClassBuilder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Banishment)
        data.add_spell(Spells.GuardianOfFaith)


@attr.dataclass
class PaladinCrownLevel15(ClassBuilder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(PaladinCrownFeatures.UnyieldingSaint())


@attr.dataclass
class PaladinCrownLevel17(ClassBuilder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.CircleOfPower)
        data.add_spell(Spells.Geas)


@attr.dataclass
class PaladinCrownLevel20(ClassBuilder.SubclassLevel20):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(PaladinCrownFeatures.ExaltedChampion())


class PaladinCrownCustomStarterClassArgs(PaladinCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=PaladinSubclass2014.CROWN.value,
            skills=skills,
        )


class PaladinCrownMulticlassBuilder(PaladinMulticlassBuilder):

    def __init__(
        self,
        paladin_level_features: ClassBuilder.BaseClassLevelFeatures,
        paladin_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            paladin_level_features=paladin_level_features,
            paladin_level=paladin_level,
            subclass=PaladinSubclass2014.CROWN.value,
            replace_spells=replace_spells,
        )
