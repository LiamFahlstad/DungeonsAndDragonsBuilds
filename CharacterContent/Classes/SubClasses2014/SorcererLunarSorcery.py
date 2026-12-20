from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.SorcererBase import (
    SorcererMulticlassBuilder,
    SorcererCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import SorcererSubclass2014, Skill
from CharacterContent.Features.ClassFeatures.Sorcerer import SorcererFeatures
from CharacterContent.Features.SubClassFeatures2014.Sorcerer import (
    SorcererLunarSorceryFeatures,
)
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class SorcererLunarSorceryLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SorcererLunarSorceryFeatures.LunarEmbodiment())
        data.add_feature(SorcererLunarSorceryFeatures.MoonFire())
        data.add_cantrip(Spells.SacredFlame)
        data.add_spell(Spells.Shield)
        data.add_spell(Spells.RayOfSickness)
        data.add_spell(Spells.ColorSpray)
        data.add_spell(Spells.LesserRestoration)
        data.add_spell(Spells.BlindnessDeafness)
        data.add_spell(Spells.AlterSelf)


@attr.dataclass
class SorcererLunarSorceryLevel5(ClassBuilder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DispelMagic)
        data.add_spell(Spells.VampiricTouch)
        data.add_spell(Spells.PhantomSteed)


@attr.dataclass
class SorcererLunarSorceryLevel6(ClassBuilder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            SorcererLunarSorceryFeatures.LunarBoons(),
            extends=SorcererFeatures.Metamagic,
        )

        data.add_feature(
            SorcererLunarSorceryFeatures.WaxingAndWaning(),
            extends=SorcererLunarSorceryFeatures.LunarEmbodiment,
        )


@attr.dataclass
class SorcererLunarSorceryLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DeathWard)
        data.add_spell(Spells.Confusion)
        data.add_spell(Spells.HallucinatoryTerrain)


@attr.dataclass
class SorcererLunarSorceryLevel9(ClassBuilder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.RarysTelepathicBond)
        data.add_spell(Spells.HoldMonster)
        data.add_spell(Spells.Mislead)


@attr.dataclass
class SorcererLunarSorceryLevel14(ClassBuilder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            SorcererLunarSorceryFeatures.LunarEmpowerment(),
            extends=SorcererLunarSorceryFeatures.LunarEmbodiment,
        )


@attr.dataclass
class SorcererLunarSorceryLevel18(ClassBuilder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            SorcererLunarSorceryFeatures.LunarPhenomenon(),
            extends=SorcererLunarSorceryFeatures.LunarEmbodiment,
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
        sorcerer_level_features: ClassBuilder.BaseClassLevelFeatures,
        sorcerer_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            sorcerer_level_features=sorcerer_level_features,
            sorcerer_level=sorcerer_level,
            subclass=SorcererSubclass2014.LUNAR_SORCERY.value,
            replace_spells=replace_spells,
        )
