from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.bard_base import (
    BardMulticlassBuilder,
    BardCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import BardSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.bard import bard_valor_features
from character_content.features.class_features.bard import bard_features
from engine.spells.spell_list import SpellPick


@attr.dataclass
class BardValorLevel3(class_builder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            bard_valor_features.CombatInspiration(),
            extends=bard_features.BardicInspiration,
        )
        data.add_feature(bard_valor_features.MartialTraining())


@attr.dataclass
class BardValorLevel6(class_builder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(bard_valor_features.ExtraAttack())


@attr.dataclass
class BardValorLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(bard_valor_features.BattleMagic())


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
        bard_level_features: class_builder.BaseClassLevelFeatures,
        bard_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            bard_level_features=bard_level_features,
            bard_level=bard_level,
            subclass=BardSubclass.VALOR.value,
            replace_spells=replace_spells,
        )
