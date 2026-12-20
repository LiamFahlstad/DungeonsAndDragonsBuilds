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
from character_content.features.subclass_features.bard import bard_spirits_features
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class BardSpiritsLevel3(class_builder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(bard_spirits_features.Channeler())
        data.add_feature(bard_spirits_features.SpiritsFromBeyond())
        data.add_cantrip(Spells.Guidance)


@attr.dataclass
class BardSpiritsLevel6(class_builder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(bard_spirits_features.EmpoweredChanneling())
        data.add_spell(Spells.SpiritGuardians)


@attr.dataclass
class BardSpiritsLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            bard_spirits_features.MysticalConnection(),
            extends=bard_spirits_features.SpiritsFromBeyond,
        )


class BardSpiritsCustomStarterClassArgs(BardCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=BardSubclass.SPIRITS.value,
            skills=skills,
        )


class BardSpiritsMulticlassBuilder(BardMulticlassBuilder):

    def __init__(
        self,
        bard_level_features: class_builder.BaseClassLevelFeatures,
        bard_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            bard_level_features=bard_level_features,
            bard_level=bard_level,
            subclass=BardSubclass.SPIRITS.value,
            replace_spells=replace_spells,
        )
