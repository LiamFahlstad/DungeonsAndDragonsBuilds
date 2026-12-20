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
from character_content.features.class_features.sorcerer import sorcerer_features
from character_content.features.subclass_features.sorcerer import (
    sorcerer_shadow_features,
)
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class SorcererShadowLevel3(class_builder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(sorcerer_shadow_features.ShadowSpells())
        data.add_spell(Spells.Bane)
        data.add_spell(Spells.Darkness)
        data.add_spell(Spells.InflictWounds)
        data.add_spell(Spells.PassWithoutTrace)
        data.add_feature(sorcerer_shadow_features.PowerOfShadow())


@attr.dataclass
class SorcererShadowLevel5(class_builder.SubclassLevel5):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.HungerOfHadar)
        data.add_spell(Spells.Nondetection)


@attr.dataclass
class SorcererShadowLevel6(class_builder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(sorcerer_shadow_features.BeastsOfIllOmen())


@attr.dataclass
class SorcererShadowLevel7(class_builder.SubclassLevel7):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.GreaterInvisibility)
        data.add_spell(Spells.PhantasmalKiller)


@attr.dataclass
class SorcererShadowLevel9(class_builder.SubclassLevel9):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Contagion)
        data.add_spell(Spells.Creation)


@attr.dataclass
class SorcererShadowLevel14(class_builder.SubclassLevel14):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(sorcerer_shadow_features.ShadowWalk())


@attr.dataclass
class SorcererShadowLevel18(class_builder.SubclassLevel18):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            sorcerer_shadow_features.UmbralForm(),
            extends=sorcerer_features.InnateSorcery,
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
        sorcerer_level_features: class_builder.BaseClassLevelFeatures,
        sorcerer_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            sorcerer_level_features=sorcerer_level_features,
            sorcerer_level=sorcerer_level,
            subclass=SorcererSubclass.SHADOW.value,
            replace_spells=replace_spells,
        )
