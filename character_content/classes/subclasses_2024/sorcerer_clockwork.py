from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.sorcerer_base import (
    SorcererMulticlassBuilder,
    SorcererCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import SorcererSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.sorcerer import (
    sorcerer_clockwork_features,
)
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class SorcererClockworkLevel3(class_builder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(sorcerer_clockwork_features.ClockworkSpells())
        data.add_spell(Spells.Aid)
        data.add_spell(Spells.Alarm)
        data.add_spell(Spells.LesserRestoration)
        data.add_spell(Spells.ProtectionFromEvilAndGood)
        data.add_feature(sorcerer_clockwork_features.RestoreBalance())


@attr.dataclass
class SorcererClockworkLevel5(class_builder.SubclassLevel5):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DispelMagic)
        data.add_spell(Spells.ProtectionFromEnergy)


@attr.dataclass
class SorcererClockworkLevel6(class_builder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(sorcerer_clockwork_features.BastionOfLaw())


@attr.dataclass
class SorcererClockworkLevel7(class_builder.SubclassLevel7):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.FreedomOfMovement)
        data.add_spell(Spells.SummonConstruct)


@attr.dataclass
class SorcererClockworkLevel9(class_builder.SubclassLevel9):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.GreaterRestoration)
        data.add_spell(Spells.WallOfForce)


@attr.dataclass
class SorcererClockworkLevel14(class_builder.SubclassLevel14):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(sorcerer_clockwork_features.TranceOfOrder())


@attr.dataclass
class SorcererClockworkLevel18(class_builder.SubclassLevel18):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(sorcerer_clockwork_features.ClockworkCavalcade())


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
        sorcerer_level_features: class_builder.BaseClassLevelFeatures,
        sorcerer_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            sorcerer_level_features=sorcerer_level_features,
            sorcerer_level=sorcerer_level,
            subclass=SorcererSubclass.CLOCKWORK.value,
            replace_spells=replace_spells,
        )
