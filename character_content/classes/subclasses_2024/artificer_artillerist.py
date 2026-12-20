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
    artificer_artillerist_features,
)
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class ArtificerArtilleristLevel3(class_builder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(artificer_artillerist_features.ToolsOfTheTrade())
        data.add_feature(artificer_artillerist_features.Spells())
        data.add_feature(artificer_artillerist_features.EldritchCannon())
        data.add_spell(Spells.Shield)
        data.add_spell(Spells.Thunderwave)


@attr.dataclass
class ArtificerArtilleristLevel5(class_builder.SubclassLevel5):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(artificer_artillerist_features.ArcaneFirearm())
        data.add_spell(Spells.ScorchingRay)
        data.add_spell(Spells.Shatter)


@attr.dataclass
class ArtificerArtilleristLevel9(class_builder.SubclassLevel9):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            artificer_artillerist_features.ExplosiveCannon(),
            extends=artificer_artillerist_features.EldritchCannon,
        )
        data.add_spell(Spells.Fireball)
        data.add_spell(Spells.WindWall)


@attr.dataclass
class ArtificerArtilleristLevel13(class_builder.SubclassLevel13):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.IceStorm)
        data.add_spell(Spells.WallOfFire)


@attr.dataclass
class ArtificerArtilleristLevel15(class_builder.SubclassLevel15):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            artificer_artillerist_features.FortifiedPosition(),
            extends=artificer_artillerist_features.EldritchCannon,
        )


@attr.dataclass
class ArtificerArtilleristLevel17(class_builder.SubclassLevel17):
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
        artificer_level_features: class_builder.BaseClassLevelFeatures,
        artificer_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            artificer_level_features=artificer_level_features,
            artificer_level=artificer_level,
            subclass=ArtificerSubclass.ARTILLERIST.value,
            replace_spells=replace_spells,
        )
