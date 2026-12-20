from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.ClericBase import (
    ClericMulticlassBuilder,
    ClericCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import ClericSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Cleric import ClericWarFeatures
from CharacterContent.Features.ClassFeatures.Cleric import ClericFeatures
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class ClericWarLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.GuidingBolt)
        data.add_spell(Spells.MagicWeapon)
        data.add_spell(Spells.ShieldOfFaith)
        data.add_spell(Spells.SpiritualWeapon)

        data.add_feature(
            ClericWarFeatures.GuidedStrike(), extends=ClericFeatures.ChannelDivinity
        )
        data.add_feature(ClericWarFeatures.WarPriest())


@attr.dataclass
class ClericWarLevel5(ClassBuilder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.CrusadersMantle)
        data.add_spell(Spells.SpiritGuardians)


@attr.dataclass
class ClericWarLevel6(ClassBuilder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ClericWarFeatures.WarGodsBlessing(), extends=ClericFeatures.ChannelDivinity
        )


@attr.dataclass
class ClericWarLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.FireShield)
        data.add_spell(Spells.FreedomOfMovement)


@attr.dataclass
class ClericWarLevel9(ClassBuilder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.HoldMonster)
        data.add_spell(Spells.SteelWindStrike)


@attr.dataclass
class ClericWarLevel17(ClassBuilder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ClericWarFeatures.AvatarOfBattle())


class ClericWarCustomStarterClassArgs(ClericCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=ClericSubclass.WAR.value,
            skills=skills,
        )


class ClericWarMulticlassBuilder(ClericMulticlassBuilder):

    def __init__(
        self,
        cleric_level_features: ClassBuilder.BaseClassLevelFeatures,
        cleric_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            cleric_level_features=cleric_level_features,
            cleric_level=cleric_level,
            subclass=ClericSubclass.WAR.value,
            replace_spells=replace_spells,
        )
