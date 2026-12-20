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
    artificer_cartographer_features,
)
from character_content.features.class_features.artificer import artificer_features
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class ArtificerCartographerLevel3(class_builder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(artificer_cartographer_features.CartographerToolsOfTheTrade())
        data.add_feature(artificer_cartographer_features.CartographerSpells())
        data.add_feature(artificer_cartographer_features.AdventurersAtlas())
        data.add_feature(artificer_cartographer_features.MappingMagic())
        data.add_spell(Spells.FaerieFire)
        data.add_spell(Spells.GuidingBolt)
        data.add_spell(Spells.HealingWord)


@attr.dataclass
class ArtificerCartographerLevel5(class_builder.SubclassLevel5):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            artificer_cartographer_features.GuidedPrecision(),
            extends=artificer_cartographer_features.CartographerSpells,
        )
        data.add_spell(Spells.LocateObject)
        data.add_spell(Spells.MindSpike)


@attr.dataclass
class ArtificerCartographerLevel9(class_builder.SubclassLevel9):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            artificer_cartographer_features.IngeniousMovement(),
            extends=artificer_features.FlashofGenius,
        )
        data.add_spell(Spells.CallLightning)
        data.add_spell(Spells.Clairvoyance)


@attr.dataclass
class ArtificerCartographerLevel13(class_builder.SubclassLevel13):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Banishment)
        data.add_spell(Spells.LocateCreature)


@attr.dataclass
class ArtificerCartographerLevel15(class_builder.SubclassLevel15):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            artificer_cartographer_features.SuperiorAtlas(),
            extends=artificer_cartographer_features.AdventurersAtlas,
        )


@attr.dataclass
class ArtificerCartographerLevel17(class_builder.SubclassLevel17):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Scrying)
        data.add_spell(Spells.TeleportationCircle)


class ArtificerCartographerCustomStarterClassArgs(ArtificerCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=ArtificerSubclass.CARTOGRAPHER.value,
            skills=skills,
        )


class ArtificerCartographerMulticlassBuilder(ArtificerMulticlassBuilder):

    def __init__(
        self,
        artificer_level_features: class_builder.BaseClassLevelFeatures,
        artificer_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            artificer_level_features=artificer_level_features,
            artificer_level=artificer_level,
            subclass=ArtificerSubclass.CARTOGRAPHER.value,
            replace_spells=replace_spells,
        )
