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
    ArtificerArtilleristFeatures,
)
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class ArtificerArtilleristLevel3(ClassBuilder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ArtificerArtilleristFeatures.ToolsOfTheTrade())
        data.add_feature(ArtificerArtilleristFeatures.Spells())
        data.add_feature(ArtificerArtilleristFeatures.EldritchCannon())
        data.add_spell(Spells.Shield)
        data.add_spell(Spells.Thunderwave)


@attr.dataclass
class ArtificerArtilleristLevel5(ClassBuilder.SubclassLevel5):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ArtificerArtilleristFeatures.ArcaneFirearm())
        data.add_spell(Spells.ScorchingRay)
        data.add_spell(Spells.Shatter)


@attr.dataclass
class ArtificerArtilleristLevel9(ClassBuilder.SubclassLevel9):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ArtificerArtilleristFeatures.ExplosiveCannon(),
            extends=ArtificerArtilleristFeatures.EldritchCannon,
        )
        data.add_spell(Spells.Fireball)
        data.add_spell(Spells.WindWall)


@attr.dataclass
class ArtificerArtilleristLevel13(ClassBuilder.SubclassLevel13):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.IceStorm)
        data.add_spell(Spells.WallOfFire)


@attr.dataclass
class ArtificerArtilleristLevel15(ClassBuilder.SubclassLevel15):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ArtificerArtilleristFeatures.FortifiedPosition(),
            extends=ArtificerArtilleristFeatures.EldritchCannon,
        )


@attr.dataclass
class ArtificerArtilleristLevel17(ClassBuilder.SubclassLevel17):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ConeOfCold)
        data.add_spell(Spells.WallOfForce)


class ArtificerArtilleristCustomStarterClassArgs(ArtificerCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=ArtificerSubclass.ARTILLERIST.value,
            skills=skills,
        )


class ArtificerArtilleristMulticlassBuilder(ArtificerMulticlassBuilder):

    def __init__(
        self,
        artificer_level_features: ClassBuilder.BaseClassLevelFeatures,
        artificer_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            artificer_level_features=artificer_level_features,
            artificer_level=artificer_level,
            subclass=ArtificerSubclass.ARTILLERIST.value,
            replace_spells=replace_spells,
        )
