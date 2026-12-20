from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.sorcerer_base import (
    SorcererMulticlassBuilder,
    SorcererCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.damage import DamageType
from rules.classes import SorcererSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.sorcerer import (
    sorcerer_draconic_features,
)
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class SorcererDraconicLevel3(class_builder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(sorcerer_draconic_features.DraconicSpells())
        data.add_feature(sorcerer_draconic_features.DraconicResilience())
        data.add_spell(Spells.ChromaticOrb)
        data.add_spell(Spells.AlterSelf)
        data.add_spell(Spells.Command)
        data.add_spell(Spells.DragonsBreath)


@attr.dataclass
class SorcererDraconicLevel5(class_builder.SubclassLevel5):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Fear)
        data.add_spell(Spells.Fly)


@attr.dataclass
class SorcererDraconicLevel6(class_builder.SubclassLevel6):
    elemental_affinity: DamageType

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            sorcerer_draconic_features.ElementalAffinity(self.elemental_affinity)
        )


@attr.dataclass
class SorcererDraconicLevel7(class_builder.SubclassLevel7):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ArcaneEye)
        data.add_spell(Spells.CharmMonster)


@attr.dataclass
class SorcererDraconicLevel9(class_builder.SubclassLevel9):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.LegendLore)
        data.add_spell(Spells.SummonDragon)


@attr.dataclass
class SorcererDraconicLevel14(class_builder.SubclassLevel14):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(sorcerer_draconic_features.DragonWings())


@attr.dataclass
class SorcererDraconicLevel18(class_builder.SubclassLevel18):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(sorcerer_draconic_features.DragonCompanion())


class SorcererDraconicCustomStarterClassArgs(SorcererCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=SorcererSubclass.DRACONIC.value,
            skills=skills,
        )


class SorcererDraconicMulticlassBuilder(SorcererMulticlassBuilder):

    def __init__(
        self,
        sorcerer_level_features: class_builder.BaseClassLevelFeatures,
        sorcerer_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            sorcerer_level_features=sorcerer_level_features,
            sorcerer_level=sorcerer_level,
            subclass=SorcererSubclass.DRACONIC.value,
            replace_spells=replace_spells,
        )
