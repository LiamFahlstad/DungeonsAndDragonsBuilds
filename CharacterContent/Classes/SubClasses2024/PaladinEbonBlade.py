from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.PaladinBase import (
    PaladinMulticlassBuilder,
    PaladinCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import PaladinEbonBladeRune, PaladinSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Paladin import PaladinEbonBladeFeatures
from CharacterContent.Features.ClassFeatures.Paladin import PaladinFeatures
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellClass, SpellPick

# Oath of the Ebon Blade Spells table, rune columns: (rune, Paladin level) ->
# spell. Each level builder takes the rune inscribed with Runeforging at that
# level and grants that column's spell.
_RUNE_SPELLS: dict[PaladinEbonBladeRune, dict[int, SpellClass]] = {
    PaladinEbonBladeRune.BLOOD: {
        3: Spells.VampiricBlood,
        5: Spells.SpiritualWeapon,
        9: Spells.LeechingStrike,
        13: Spells.EvardsBlackTentacles,
        17: Spells.Bonestorm,
    },
    PaladinEbonBladeRune.FROST: {
        3: Spells.ChainsOfIce,
        5: Spells.Frostscythe,
        9: Spells.RemorselessWinter,
        13: Spells.IceStorm,
        17: Spells.ConeOfCold,
    },
    PaladinEbonBladeRune.UNHOLY: {
        3: Spells.ScourgeStrike,
        5: Spells.RayOfEnfeeblement,
        9: Spells.BestowCurse,
        13: Spells.Blight,
        17: Spells.Contagion,
    },
}


@attr.dataclass
class PaladinEbonBladeLevel3(ClassBuilder.SubclassLevel3):
    rune: PaladinEbonBladeRune

    def add_features(
        self,
        data: Grants,
    ) -> None:
        # Death Coil (source level 1) and Runic Smite (source level 2) come
        # with the level-3 subclass grant.
        data.add_feature(PaladinEbonBladeFeatures.DeathCoil())
        data.add_feature(PaladinEbonBladeFeatures.RunicSmite())
        data.add_feature(PaladinEbonBladeFeatures.EbonBladeSpells())
        data.add_feature(PaladinEbonBladeFeatures.Runeforging())
        data.add_feature(
            PaladinEbonBladeFeatures.RunicPower(),
            extends=PaladinFeatures.ChannelDivinity,
        )
        data.add_spell(Spells.DeathGrip)
        data.add_spell(_RUNE_SPELLS[self.rune][3])


@attr.dataclass
class PaladinEbonBladeLevel5(ClassBuilder.SubclassLevel5):
    rune: PaladinEbonBladeRune

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            PaladinEbonBladeFeatures.UndeadSteed(),
            extends=PaladinFeatures.FaithfulSteed,
        )
        data.add_spell(Spells.DeathAndDecay)
        data.add_spell(_RUNE_SPELLS[self.rune][5])


@attr.dataclass
class PaladinEbonBladeLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            PaladinEbonBladeFeatures.AuraOfDeathlyEndurance(),
            extends=PaladinFeatures.AuraOfProtection,
        )


@attr.dataclass
class PaladinEbonBladeLevel9(ClassBuilder.SubclassLevel9):
    rune: PaladinEbonBladeRune

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.SummonUndead)
        data.add_spell(_RUNE_SPELLS[self.rune][9])


@attr.dataclass
class PaladinEbonBladeLevel11(ClassBuilder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(PaladinEbonBladeFeatures.RunicStrikes())


@attr.dataclass
class PaladinEbonBladeLevel13(ClassBuilder.SubclassLevel13):
    rune: PaladinEbonBladeRune

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.FreedomOfMovement)
        data.add_spell(_RUNE_SPELLS[self.rune][13])


@attr.dataclass
class PaladinEbonBladeLevel14(ClassBuilder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            PaladinEbonBladeFeatures.ImprovedDeathCoil(),
            extends=PaladinEbonBladeFeatures.DeathCoil,
        )


@attr.dataclass
class PaladinEbonBladeLevel15(ClassBuilder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(PaladinEbonBladeFeatures.RunicMastery())


@attr.dataclass
class PaladinEbonBladeLevel17(ClassBuilder.SubclassLevel17):
    rune: PaladinEbonBladeRune

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.CircleOfPower)
        data.add_spell(_RUNE_SPELLS[self.rune][17])


@attr.dataclass
class PaladinEbonBladeLevel20(ClassBuilder.SubclassLevel20):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(PaladinEbonBladeFeatures.AspectOfTheHorsemen())


class PaladinEbonBladeCustomStarterClassArgs(PaladinCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=PaladinSubclass.OATH_OF_THE_EBON_BLADE.value,
            skills=skills,
        )


class PaladinEbonBladeMulticlassBuilder(PaladinMulticlassBuilder):

    def __init__(
        self,
        paladin_level_features: ClassBuilder.BaseClassLevelFeatures,
        paladin_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            paladin_level_features=paladin_level_features,
            paladin_level=paladin_level,
            subclass=PaladinSubclass.OATH_OF_THE_EBON_BLADE.value,
            replace_spells=replace_spells,
        )
