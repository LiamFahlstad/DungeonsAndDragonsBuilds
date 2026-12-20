from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.sorcerer_base import (
    SorcererMulticlassBuilder,
    SorcererCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import SorcererSubclass2014
from rules.abilities import Skill
from character_content.features.class_features.sorcerer import sorcerer_features
from character_content.features.subclass_features_2014.sorcerer import (
    sorcerer_lunar_sorcery_features,
)
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class SorcererLunarSorceryLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(sorcerer_lunar_sorcery_features.LunarEmbodiment())
        data.add_feature(sorcerer_lunar_sorcery_features.MoonFire())
        data.add_cantrip(Spells.SacredFlame)
        data.add_spell(Spells.Shield)
        data.add_spell(Spells.RayOfSickness)
        data.add_spell(Spells.ColorSpray)
        data.add_spell(Spells.LesserRestoration)
        data.add_spell(Spells.BlindnessDeafness)
        data.add_spell(Spells.AlterSelf)


@attr.dataclass
class SorcererLunarSorceryLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DispelMagic)
        data.add_spell(Spells.VampiricTouch)
        data.add_spell(Spells.PhantomSteed)


@attr.dataclass
class SorcererLunarSorceryLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            sorcerer_lunar_sorcery_features.LunarBoons(),
            extends=sorcerer_features.Metamagic,
        )

        data.add_feature(
            sorcerer_lunar_sorcery_features.WaxingAndWaning(),
            extends=sorcerer_lunar_sorcery_features.LunarEmbodiment,
        )


@attr.dataclass
class SorcererLunarSorceryLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DeathWard)
        data.add_spell(Spells.Confusion)
        data.add_spell(Spells.HallucinatoryTerrain)


@attr.dataclass
class SorcererLunarSorceryLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.RarysTelepathicBond)
        data.add_spell(Spells.HoldMonster)
        data.add_spell(Spells.Mislead)


@attr.dataclass
class SorcererLunarSorceryLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            sorcerer_lunar_sorcery_features.LunarEmpowerment(),
            extends=sorcerer_lunar_sorcery_features.LunarEmbodiment,
        )


@attr.dataclass
class SorcererLunarSorceryLevel18(class_builder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            sorcerer_lunar_sorcery_features.LunarPhenomenon(),
            extends=sorcerer_lunar_sorcery_features.LunarEmbodiment,
        )


class SorcererLunarSorceryCustomStarterClassArgs(SorcererCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=SorcererSubclass2014.LUNAR_SORCERY.value,
            skills=skills,
        )


class SorcererLunarSorceryMulticlassBuilder(SorcererMulticlassBuilder):

    def __init__(
        self,
        sorcerer_level_features: class_builder.BaseClassLevelFeatures,
        sorcerer_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            sorcerer_level_features=sorcerer_level_features,
            sorcerer_level=sorcerer_level,
            subclass=SorcererSubclass2014.LUNAR_SORCERY.value,
            replace_spells=replace_spells,
        )
