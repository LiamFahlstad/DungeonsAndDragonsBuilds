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
    artificer_battle_smith_features,
)
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class ArtificerBattleSmithLevel3(class_builder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(artificer_battle_smith_features.ToolsOfTheTrade())
        data.add_feature(artificer_battle_smith_features.Spells())
        data.add_feature(artificer_battle_smith_features.BattleReady())
        data.add_feature(artificer_battle_smith_features.SteelDefender())
        data.add_spell(Spells.Heroism)
        data.add_spell(Spells.Shield)


@attr.dataclass
class ArtificerBattleSmithLevel5(class_builder.SubclassLevel5):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(artificer_battle_smith_features.ExtraAttack())
        data.add_spell(Spells.ShiningSmite)
        data.add_spell(Spells.WardingBond)


@attr.dataclass
class ArtificerBattleSmithLevel9(class_builder.SubclassLevel9):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(artificer_battle_smith_features.ArcaneJolt())
        data.add_spell(Spells.AuraOfVitality)
        data.add_spell(Spells.ConjureBarrage)


@attr.dataclass
class ArtificerBattleSmithLevel13(class_builder.SubclassLevel13):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.AuraOfPurity)
        data.add_spell(Spells.FireShield)


@attr.dataclass
class ArtificerBattleSmithLevel15(class_builder.SubclassLevel15):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            artificer_battle_smith_features.ImprovedDefender(),
            extends=artificer_battle_smith_features.ArcaneJolt,
        )


@attr.dataclass
class ArtificerBattleSmithLevel17(class_builder.SubclassLevel17):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.BanishingSmite)
        data.add_spell(Spells.MassCureWounds)


class ArtificerBattleSmithCustomStarterClassArgs(ArtificerCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=ArtificerSubclass.BATTLE_SMITH.value,
            skills=skills,
        )


class ArtificerBattleSmithMulticlassBuilder(ArtificerMulticlassBuilder):

    def __init__(
        self,
        artificer_level_features: class_builder.BaseClassLevelFeatures,
        artificer_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            artificer_level_features=artificer_level_features,
            artificer_level=artificer_level,
            subclass=ArtificerSubclass.BATTLE_SMITH.value,
            replace_spells=replace_spells,
        )
