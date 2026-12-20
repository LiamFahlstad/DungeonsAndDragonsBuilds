from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.RangerBase import (
    RangerMulticlassBuilder,
    RangerCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import RangerSubclass2014, Skill
from CharacterContent.Features.SubClassFeatures2014.Ranger import (
    RangerMonsterSlayerFeatures,
)
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class RangerMonsterSlayerLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(RangerMonsterSlayerFeatures.MonsterSlayerMagic())
        data.add_feature(RangerMonsterSlayerFeatures.HuntersSense())
        data.add_feature(RangerMonsterSlayerFeatures.SlayersPrey())
        data.add_spell(Spells.ProtectionFromEvilAndGood)


@attr.dataclass
class RangerMonsterSlayerLevel5(ClassBuilder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ZoneOfTruth)


@attr.dataclass
class RangerMonsterSlayerLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            RangerMonsterSlayerFeatures.SupernaturalDefense(),
            extends=RangerMonsterSlayerFeatures.SlayersPrey,
        )


@attr.dataclass
class RangerMonsterSlayerLevel9(ClassBuilder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.MagicCircle)


@attr.dataclass
class RangerMonsterSlayerLevel11(ClassBuilder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(RangerMonsterSlayerFeatures.MagicUsersNemesis())


@attr.dataclass
class RangerMonsterSlayerLevel13(ClassBuilder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Banishment)


@attr.dataclass
class RangerMonsterSlayerLevel15(ClassBuilder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            RangerMonsterSlayerFeatures.SlayersCounter(),
            extends=RangerMonsterSlayerFeatures.SlayersPrey,
        )


@attr.dataclass
class RangerMonsterSlayerLevel17(ClassBuilder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.HoldMonster)


class RangerMonsterSlayerCustomStarterClassArgs(RangerCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=RangerSubclass2014.MONSTER_SLAYER.value,
            skills=skills,
        )


class RangerMonsterSlayerMulticlassBuilder(RangerMulticlassBuilder):

    def __init__(
        self,
        ranger_level_features: ClassBuilder.BaseClassLevelFeatures,
        ranger_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            ranger_level_features=ranger_level_features,
            ranger_level=ranger_level,
            subclass=RangerSubclass2014.MONSTER_SLAYER.value,
            replace_spells=replace_spells,
        )
