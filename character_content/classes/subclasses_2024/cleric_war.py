from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.cleric_base import (
    ClericMulticlassBuilder,
    ClericCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import ClericSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.cleric import cleric_war_features
from character_content.features.class_features.cleric import cleric_features
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class ClericWarLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.GuidingBolt)
        data.add_spell(Spells.MagicWeapon)
        data.add_spell(Spells.ShieldOfFaith)
        data.add_spell(Spells.SpiritualWeapon)

        data.add_feature(
            cleric_war_features.GuidedStrike(), extends=cleric_features.ChannelDivinity
        )
        data.add_feature(cleric_war_features.WarPriest())


@attr.dataclass
class ClericWarLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.CrusadersMantle)
        data.add_spell(Spells.SpiritGuardians)


@attr.dataclass
class ClericWarLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            cleric_war_features.WarGodsBlessing(),
            extends=cleric_features.ChannelDivinity,
        )


@attr.dataclass
class ClericWarLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.FireShield)
        data.add_spell(Spells.FreedomOfMovement)


@attr.dataclass
class ClericWarLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.HoldMonster)
        data.add_spell(Spells.SteelWindStrike)


@attr.dataclass
class ClericWarLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(cleric_war_features.AvatarOfBattle())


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
        cleric_level_features: class_builder.BaseClassLevelFeatures,
        cleric_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            cleric_level_features=cleric_level_features,
            cleric_level=cleric_level,
            subclass=ClericSubclass.WAR.value,
            replace_spells=replace_spells,
        )
