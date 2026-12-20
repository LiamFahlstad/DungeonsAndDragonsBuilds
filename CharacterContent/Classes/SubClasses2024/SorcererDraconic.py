from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.SorcererBase import (
    SorcererMulticlassBuilder,
    SorcererCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import DamageType, SorcererSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Sorcerer import SorcererDraconicFeatures
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class SorcererDraconicLevel3(ClassBuilder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SorcererDraconicFeatures.DraconicSpells())
        data.add_feature(SorcererDraconicFeatures.DraconicResilience())
        data.add_spell(Spells.ChromaticOrb)
        data.add_spell(Spells.AlterSelf)
        data.add_spell(Spells.Command)
        data.add_spell(Spells.DragonsBreath)


@attr.dataclass
class SorcererDraconicLevel5(ClassBuilder.SubclassLevel5):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Fear)
        data.add_spell(Spells.Fly)


@attr.dataclass
class SorcererDraconicLevel6(ClassBuilder.SubclassLevel6):
    elemental_affinity: DamageType

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            SorcererDraconicFeatures.ElementalAffinity(self.elemental_affinity)
        )


@attr.dataclass
class SorcererDraconicLevel7(ClassBuilder.SubclassLevel7):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ArcaneEye)
        data.add_spell(Spells.CharmMonster)


@attr.dataclass
class SorcererDraconicLevel9(ClassBuilder.SubclassLevel9):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.LegendLore)
        data.add_spell(Spells.SummonDragon)


@attr.dataclass
class SorcererDraconicLevel14(ClassBuilder.SubclassLevel14):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SorcererDraconicFeatures.DragonWings())


@attr.dataclass
class SorcererDraconicLevel18(ClassBuilder.SubclassLevel18):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SorcererDraconicFeatures.DragonCompanion())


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
        sorcerer_level_features: ClassBuilder.BaseClassLevelFeatures,
        sorcerer_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            sorcerer_level_features=sorcerer_level_features,
            sorcerer_level=sorcerer_level,
            subclass=SorcererSubclass.DRACONIC.value,
            replace_spells=replace_spells,
        )
