from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.ClericBase import (
    ClericMulticlassBuilder,
    ClericCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import ClericSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Cleric import ClericLifeFeatures
from CharacterContent.Features.ClassFeatures.Cleric import ClericFeatures
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class ClericLifeLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Bless)
        data.add_spell(Spells.CureWounds)
        data.add_spell(Spells.Aid)
        data.add_spell(Spells.LesserRestoration)

        data.add_feature(
            ClericLifeFeatures.PreserveLife(), extends=ClericFeatures.ChannelDivinity
        )
        data.add_feature(ClericLifeFeatures.DiscipleOfLife())


@attr.dataclass
class ClericLifeLevel5(ClassBuilder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.MassHealingWord)
        data.add_spell(Spells.Revivify)


@attr.dataclass
class ClericLifeLevel6(ClassBuilder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ClericLifeFeatures.BlessedHealer())


@attr.dataclass
class ClericLifeLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.AuraOfLife)
        data.add_spell(Spells.DeathWard)


@attr.dataclass
class ClericLifeLevel9(ClassBuilder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.GreaterRestoration)
        data.add_spell(Spells.MassCureWounds)


@attr.dataclass
class ClericLifeLevel17(ClassBuilder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ClericLifeFeatures.SupremeHealing())


class ClericLifeCustomStarterClassArgs(ClericCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=ClericSubclass.LIFE.value,
            skills=skills,
        )


class ClericLifeMulticlassBuilder(ClericMulticlassBuilder):

    def __init__(
        self,
        cleric_level_features: ClassBuilder.BaseClassLevelFeatures,
        cleric_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            cleric_level_features=cleric_level_features,
            cleric_level=cleric_level,
            subclass=ClericSubclass.LIFE.value,
            replace_spells=replace_spells,
        )
