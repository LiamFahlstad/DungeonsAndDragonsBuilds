from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.artificer_base import (
    ArtificerMulticlassBuilder,
    ArtificerCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import ArtificerSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.artificer import (
    artificer_armorer_features,
)
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class ArtificerArmorerLevel3(class_builder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(artificer_armorer_features.ToolsOfTheTrade())
        data.add_feature(artificer_armorer_features.Spells())
        data.add_feature(artificer_armorer_features.ArcaneArmor())
        data.add_feature(artificer_armorer_features.ArmorModel())
        data.add_spell(Spells.MagicMissile)
        data.add_spell(Spells.Thunderwave)


@attr.dataclass
class ArtificerArmorerLevel5(class_builder.SubclassLevel5):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(artificer_armorer_features.ExtraAttack())
        data.add_spell(Spells.MirrorImage)
        data.add_spell(Spells.Shatter)


@attr.dataclass
class ArtificerArmorerLevel9(class_builder.SubclassLevel9):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            artificer_armorer_features.ImprovedArmorer(),
            extends=artificer_armorer_features.ArmorModel,
        )
        data.add_spell(Spells.HypnoticPattern)
        data.add_spell(Spells.LightningBolt)


@attr.dataclass
class ArtificerArmorerLevel13(class_builder.SubclassLevel13):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.FireShield)
        data.add_spell(Spells.GreaterInvisibility)


@attr.dataclass
class ArtificerArmorerLevel15(class_builder.SubclassLevel15):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            artificer_armorer_features.PerfectedArmor(),
            extends=artificer_armorer_features.ArmorModel,
        )


@attr.dataclass
class ArtificerArmorerLevel17(class_builder.SubclassLevel17):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Passwall)
        data.add_spell(Spells.WallOfForce)


class ArtificerArmorerCustomStarterClassArgs(ArtificerCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=ArtificerSubclass.ARMORER.value,
            skills=skills,
        )


class ArtificerArmorerMulticlassBuilder(ArtificerMulticlassBuilder):

    def __init__(
        self,
        artificer_level_features: class_builder.BaseClassLevelFeatures,
        artificer_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            artificer_level_features=artificer_level_features,
            artificer_level=artificer_level,
            subclass=ArtificerSubclass.ARMORER.value,
            replace_spells=replace_spells,
        )
