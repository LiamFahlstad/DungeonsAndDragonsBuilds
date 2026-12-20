from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.ArtificerBase import (
    ArtificerMulticlassBuilder,
    ArtificerCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import ArtificerSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Artificer import (
    ArtificerArmorerFeatures,
)
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class ArtificerArmorerLevel3(ClassBuilder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ArtificerArmorerFeatures.ToolsOfTheTrade())
        data.add_feature(ArtificerArmorerFeatures.Spells())
        data.add_feature(ArtificerArmorerFeatures.ArcaneArmor())
        data.add_feature(ArtificerArmorerFeatures.ArmorModel())
        data.add_spell(Spells.MagicMissile)
        data.add_spell(Spells.Thunderwave)


@attr.dataclass
class ArtificerArmorerLevel5(ClassBuilder.SubclassLevel5):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ArtificerArmorerFeatures.ExtraAttack())
        data.add_spell(Spells.MirrorImage)
        data.add_spell(Spells.Shatter)


@attr.dataclass
class ArtificerArmorerLevel9(ClassBuilder.SubclassLevel9):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ArtificerArmorerFeatures.ImprovedArmorer(),
            extends=ArtificerArmorerFeatures.ArmorModel,
        )
        data.add_spell(Spells.HypnoticPattern)
        data.add_spell(Spells.LightningBolt)


@attr.dataclass
class ArtificerArmorerLevel13(ClassBuilder.SubclassLevel13):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.FireShield)
        data.add_spell(Spells.GreaterInvisibility)


@attr.dataclass
class ArtificerArmorerLevel15(ClassBuilder.SubclassLevel15):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ArtificerArmorerFeatures.PerfectedArmor(),
            extends=ArtificerArmorerFeatures.ArmorModel,
        )


@attr.dataclass
class ArtificerArmorerLevel17(ClassBuilder.SubclassLevel17):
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
        artificer_level_features: ClassBuilder.BaseClassLevelFeatures,
        artificer_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            artificer_level_features=artificer_level_features,
            artificer_level=artificer_level,
            subclass=ArtificerSubclass.ARMORER.value,
            replace_spells=replace_spells,
        )
