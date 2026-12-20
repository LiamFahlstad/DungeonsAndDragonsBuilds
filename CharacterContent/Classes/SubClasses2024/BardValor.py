from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.BardBase import (
    BardMulticlassBuilder,
    BardCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import BardSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Bard import BardValorFeatures
from CharacterContent.Features.ClassFeatures.Bard import BardFeatures
from model.content.spell_list import SpellPick


@attr.dataclass
class BardValorLevel3(ClassBuilder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            BardValorFeatures.CombatInspiration(),
            extends=BardFeatures.BardicInspiration,
        )
        data.add_feature(BardValorFeatures.MartialTraining())


@attr.dataclass
class BardValorLevel6(ClassBuilder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(BardValorFeatures.ExtraAttack())


@attr.dataclass
class BardValorLevel14(ClassBuilder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(BardValorFeatures.BattleMagic())


class BardValorCustomStarterClassArgs(BardCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=BardSubclass.VALOR.value,
            skills=skills,
        )


class BardValorMulticlassBuilder(BardMulticlassBuilder):

    def __init__(
        self,
        bard_level_features: ClassBuilder.BaseClassLevelFeatures,
        bard_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            bard_level_features=bard_level_features,
            bard_level=bard_level,
            subclass=BardSubclass.VALOR.value,
            replace_spells=replace_spells,
        )
