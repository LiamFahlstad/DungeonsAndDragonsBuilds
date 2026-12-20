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
from character_content.features.subclass_features.cleric import (
    cleric_discipline_features,
)
from character_content.features.class_features.cleric import cleric_features
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class ClericDisciplineLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ArcaneVigor)
        data.add_spell(Spells.GuidingBolt)
        data.add_spell(Spells.MagicWeapon)
        data.add_spell(Spells.ShieldOfFaith)
        data.add_feature(cleric_discipline_features.DisciplineDomainSpells())
        data.add_feature(
            cleric_discipline_features.HolyBolt(),
            extends=cleric_features.ChannelDivinity,
        )
        data.add_feature(cleric_discipline_features.Atonement())


@attr.dataclass
class ClericDisciplineLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.PrayerOfMending)
        data.add_spell(Spells.ProtectionFromEnergy)


@attr.dataclass
class ClericDisciplineLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            cleric_discipline_features.LuminousBarrier(),
            extends=cleric_features.ChannelDivinity,
        )


@attr.dataclass
class ClericDisciplineLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.GuardianOfFaith)
        data.add_spell(Spells.Stoneskin)


@attr.dataclass
class ClericDisciplineLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.CircleOfPower)
        data.add_spell(Spells.DestructiveWave)


@attr.dataclass
class ClericDisciplineLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        # Holy Bolt is a Channel Divinity extension, which a type parent can't
        # match, so its upgrade is granted on its own.
        data.add_feature(cleric_discipline_features.UltimatePenitence())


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
        cleric_level_features: class_builder.BaseClassLevelFeatures,
        cleric_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            cleric_level_features=cleric_level_features,
            cleric_level=cleric_level,
            subclass=ClericSubclass.DISCIPLINE.value,
            replace_spells=replace_spells,
        )
