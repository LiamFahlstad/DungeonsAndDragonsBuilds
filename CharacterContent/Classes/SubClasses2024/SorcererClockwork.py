from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.SorcererBase import (
    SorcererMulticlassBuilder,
    SorcererCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import SorcererSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Sorcerer import (
    SorcererClockworkFeatures,
)
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class SorcererClockworkLevel3(ClassBuilder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SorcererClockworkFeatures.ClockworkSpells())
        data.add_spell(Spells.Aid)
        data.add_spell(Spells.Alarm)
        data.add_spell(Spells.LesserRestoration)
        data.add_spell(Spells.ProtectionFromEvilAndGood)
        data.add_feature(SorcererClockworkFeatures.RestoreBalance())


@attr.dataclass
class SorcererClockworkLevel5(ClassBuilder.SubclassLevel5):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DispelMagic)
        data.add_spell(Spells.ProtectionFromEnergy)


@attr.dataclass
class SorcererClockworkLevel6(ClassBuilder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SorcererClockworkFeatures.BastionOfLaw())


@attr.dataclass
class SorcererClockworkLevel7(ClassBuilder.SubclassLevel7):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.FreedomOfMovement)
        data.add_spell(Spells.SummonConstruct)


@attr.dataclass
class SorcererClockworkLevel9(ClassBuilder.SubclassLevel9):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.GreaterRestoration)
        data.add_spell(Spells.WallOfForce)


@attr.dataclass
class SorcererClockworkLevel14(ClassBuilder.SubclassLevel14):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SorcererClockworkFeatures.TranceOfOrder())


@attr.dataclass
class SorcererClockworkLevel18(ClassBuilder.SubclassLevel18):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SorcererClockworkFeatures.ClockworkCavalcade())


class SorcererClockworkCustomStarterClassArgs(SorcererCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=SorcererSubclass.CLOCKWORK.value,
            skills=skills,
        )


class SorcererClockworkMulticlassBuilder(SorcererMulticlassBuilder):

    def __init__(
        self,
        sorcerer_level_features: ClassBuilder.BaseClassLevelFeatures,
        sorcerer_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            sorcerer_level_features=sorcerer_level_features,
            sorcerer_level=sorcerer_level,
            subclass=SorcererSubclass.CLOCKWORK.value,
            replace_spells=replace_spells,
        )
