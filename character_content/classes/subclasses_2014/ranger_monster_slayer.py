from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.ranger_base import (
    RangerMulticlassBuilder,
    RangerCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import RangerSubclass2014
from rules.abilities import Skill
from character_content.features.subclass_features_2014.ranger import (
    ranger_monster_slayer_features,
)
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class RangerMonsterSlayerLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ranger_monster_slayer_features.MonsterSlayerMagic())
        data.add_feature(ranger_monster_slayer_features.HuntersSense())
        data.add_feature(ranger_monster_slayer_features.SlayersPrey())
        data.add_spell(Spells.ProtectionFromEvilAndGood)


@attr.dataclass
class RangerMonsterSlayerLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ZoneOfTruth)


@attr.dataclass
class RangerMonsterSlayerLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ranger_monster_slayer_features.SupernaturalDefense(),
            extends=ranger_monster_slayer_features.SlayersPrey,
        )


@attr.dataclass
class RangerMonsterSlayerLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.MagicCircle)


@attr.dataclass
class RangerMonsterSlayerLevel11(class_builder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ranger_monster_slayer_features.MagicUsersNemesis())


@attr.dataclass
class RangerMonsterSlayerLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Banishment)


@attr.dataclass
class RangerMonsterSlayerLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ranger_monster_slayer_features.SlayersCounter(),
            extends=ranger_monster_slayer_features.SlayersPrey,
        )


@attr.dataclass
class RangerMonsterSlayerLevel17(class_builder.SubclassLevel17):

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
        ranger_level_features: class_builder.BaseClassLevelFeatures,
        ranger_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            ranger_level_features=ranger_level_features,
            ranger_level=ranger_level,
            subclass=RangerSubclass2014.MONSTER_SLAYER.value,
            replace_spells=replace_spells,
        )
