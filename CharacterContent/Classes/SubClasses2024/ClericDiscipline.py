from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.ClericBase import (
    ClericMulticlassBuilder,
    ClericCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import ClericSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Cleric import ClericDisciplineFeatures
from CharacterContent.Features.ClassFeatures.Cleric import ClericFeatures
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class ClericDisciplineLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ArcaneVigor)
        data.add_spell(Spells.GuidingBolt)
        data.add_spell(Spells.MagicWeapon)
        data.add_spell(Spells.ShieldOfFaith)
        data.add_feature(ClericDisciplineFeatures.DisciplineDomainSpells())
        data.add_feature(
            ClericDisciplineFeatures.HolyBolt(),
            extends=ClericFeatures.ChannelDivinity,
        )
        data.add_feature(ClericDisciplineFeatures.Atonement())


@attr.dataclass
class ClericDisciplineLevel5(ClassBuilder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.PrayerOfMending)
        data.add_spell(Spells.ProtectionFromEnergy)


@attr.dataclass
class ClericDisciplineLevel6(ClassBuilder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ClericDisciplineFeatures.LuminousBarrier(),
            extends=ClericFeatures.ChannelDivinity,
        )


@attr.dataclass
class ClericDisciplineLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.GuardianOfFaith)
        data.add_spell(Spells.Stoneskin)


@attr.dataclass
class ClericDisciplineLevel9(ClassBuilder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.CircleOfPower)
        data.add_spell(Spells.DestructiveWave)


@attr.dataclass
class ClericDisciplineLevel17(ClassBuilder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        # Holy Bolt is a Channel Divinity extension, which a type parent can't
        # match, so its upgrade is granted on its own.
        data.add_feature(ClericDisciplineFeatures.UltimatePenitence())


class ClericDisciplineCustomStarterClassArgs(ClericCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=ClericSubclass.DISCIPLINE.value,
            skills=skills,
        )


class ClericDisciplineMulticlassBuilder(ClericMulticlassBuilder):

    def __init__(
        self,
        cleric_level_features: ClassBuilder.BaseClassLevelFeatures,
        cleric_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            cleric_level_features=cleric_level_features,
            cleric_level=cleric_level,
            subclass=ClericSubclass.DISCIPLINE.value,
            replace_spells=replace_spells,
        )
