from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.paladin_base import (
    PaladinMulticlassBuilder,
    PaladinCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import PaladinEbonBladeRune, PaladinSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.paladin import (
    paladin_ebon_blade_features,
)
from character_content.features.class_features.paladin import paladin_features
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellClass, SpellPick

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
class PaladinEbonBladeLevel3(class_builder.SubclassLevel3):
    rune: PaladinEbonBladeRune

    def add_features(
        self,
        data: Grants,
    ) -> None:
        # Death Coil (source level 1) and Runic Smite (source level 2) come
        # with the level-3 subclass grant.
        data.add_feature(paladin_ebon_blade_features.DeathCoil())
        data.add_feature(paladin_ebon_blade_features.RunicSmite())
        data.add_feature(paladin_ebon_blade_features.EbonBladeSpells())
        data.add_feature(paladin_ebon_blade_features.Runeforging())
        data.add_feature(
            paladin_ebon_blade_features.RunicPower(),
            extends=paladin_features.ChannelDivinity,
        )
        data.add_spell(Spells.DeathGrip)
        data.add_spell(_RUNE_SPELLS[self.rune][3])


@attr.dataclass
class PaladinEbonBladeLevel5(class_builder.SubclassLevel5):
    rune: PaladinEbonBladeRune

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            paladin_ebon_blade_features.UndeadSteed(),
            extends=paladin_features.FaithfulSteed,
        )
        data.add_spell(Spells.DeathAndDecay)
        data.add_spell(_RUNE_SPELLS[self.rune][5])


@attr.dataclass
class PaladinEbonBladeLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            paladin_ebon_blade_features.AuraOfDeathlyEndurance(),
            extends=paladin_features.AuraOfProtection,
        )


@attr.dataclass
class PaladinEbonBladeLevel9(class_builder.SubclassLevel9):
    rune: PaladinEbonBladeRune

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.SummonUndead)
        data.add_spell(_RUNE_SPELLS[self.rune][9])


@attr.dataclass
class PaladinEbonBladeLevel11(class_builder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(paladin_ebon_blade_features.RunicStrikes())


@attr.dataclass
class PaladinEbonBladeLevel13(class_builder.SubclassLevel13):
    rune: PaladinEbonBladeRune

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.FreedomOfMovement)
        data.add_spell(_RUNE_SPELLS[self.rune][13])


@attr.dataclass
class PaladinEbonBladeLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            paladin_ebon_blade_features.ImprovedDeathCoil(),
            extends=paladin_ebon_blade_features.DeathCoil,
        )


@attr.dataclass
class PaladinEbonBladeLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(paladin_ebon_blade_features.RunicMastery())


@attr.dataclass
class PaladinEbonBladeLevel17(class_builder.SubclassLevel17):
    rune: PaladinEbonBladeRune

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.CircleOfPower)
        data.add_spell(_RUNE_SPELLS[self.rune][17])


@attr.dataclass
class PaladinEbonBladeLevel20(class_builder.SubclassLevel20):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(paladin_ebon_blade_features.AspectOfTheHorsemen())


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
        paladin_level_features: class_builder.BaseClassLevelFeatures,
        paladin_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            paladin_level_features=paladin_level_features,
            paladin_level=paladin_level,
            subclass=PaladinSubclass.OATH_OF_THE_EBON_BLADE.value,
            replace_spells=replace_spells,
        )
