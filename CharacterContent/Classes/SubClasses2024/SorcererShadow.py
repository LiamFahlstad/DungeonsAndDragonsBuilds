from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.SorcererBase import (
    SorcererMulticlassBuilder,
    SorcererCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import SorcererSubclass, Skill
from CharacterContent.Features.ClassFeatures.Sorcerer import SorcererFeatures
from CharacterContent.Features.SubClassFeatures.Sorcerer import SorcererShadowFeatures
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class SorcererShadowLevel3(ClassBuilder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SorcererShadowFeatures.ShadowSpells())
        data.add_spell(Spells.Bane)
        data.add_spell(Spells.Darkness)
        data.add_spell(Spells.InflictWounds)
        data.add_spell(Spells.PassWithoutTrace)
        data.add_feature(SorcererShadowFeatures.PowerOfShadow())


@attr.dataclass
class SorcererShadowLevel5(ClassBuilder.SubclassLevel5):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.HungerOfHadar)
        data.add_spell(Spells.Nondetection)


@attr.dataclass
class SorcererShadowLevel6(ClassBuilder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SorcererShadowFeatures.BeastsOfIllOmen())


@attr.dataclass
class SorcererShadowLevel7(ClassBuilder.SubclassLevel7):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.GreaterInvisibility)
        data.add_spell(Spells.PhantasmalKiller)


@attr.dataclass
class SorcererShadowLevel9(ClassBuilder.SubclassLevel9):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Contagion)
        data.add_spell(Spells.Creation)


@attr.dataclass
class SorcererShadowLevel14(ClassBuilder.SubclassLevel14):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SorcererShadowFeatures.ShadowWalk())


@attr.dataclass
class SorcererShadowLevel18(ClassBuilder.SubclassLevel18):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            SorcererShadowFeatures.UmbralForm(), extends=SorcererFeatures.InnateSorcery
        )


class SorcererShadowCustomStarterClassArgs(SorcererCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=SorcererSubclass.SHADOW.value,
            skills=skills,
        )


class SorcererShadowMulticlassBuilder(SorcererMulticlassBuilder):

    def __init__(
        self,
        sorcerer_level_features: ClassBuilder.BaseClassLevelFeatures,
        sorcerer_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            sorcerer_level_features=sorcerer_level_features,
            sorcerer_level=sorcerer_level,
            subclass=SorcererSubclass.SHADOW.value,
            replace_spells=replace_spells,
        )
