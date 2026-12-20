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
    ArtificerBattleSmithFeatures,
)
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class ArtificerBattleSmithLevel3(ClassBuilder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ArtificerBattleSmithFeatures.ToolsOfTheTrade())
        data.add_feature(ArtificerBattleSmithFeatures.Spells())
        data.add_feature(ArtificerBattleSmithFeatures.BattleReady())
        data.add_feature(ArtificerBattleSmithFeatures.SteelDefender())
        data.add_spell(Spells.Heroism)
        data.add_spell(Spells.Shield)


@attr.dataclass
class ArtificerBattleSmithLevel5(ClassBuilder.SubclassLevel5):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ArtificerBattleSmithFeatures.ExtraAttack())
        data.add_spell(Spells.ShiningSmite)
        data.add_spell(Spells.WardingBond)


@attr.dataclass
class ArtificerBattleSmithLevel9(ClassBuilder.SubclassLevel9):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ArtificerBattleSmithFeatures.ArcaneJolt())
        data.add_spell(Spells.AuraOfVitality)
        data.add_spell(Spells.ConjureBarrage)


@attr.dataclass
class ArtificerBattleSmithLevel13(ClassBuilder.SubclassLevel13):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.AuraOfPurity)
        data.add_spell(Spells.FireShield)


@attr.dataclass
class ArtificerBattleSmithLevel15(ClassBuilder.SubclassLevel15):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ArtificerBattleSmithFeatures.ImprovedDefender(),
            extends=ArtificerBattleSmithFeatures.ArcaneJolt,
        )


@attr.dataclass
class ArtificerBattleSmithLevel17(ClassBuilder.SubclassLevel17):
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
        artificer_level_features: ClassBuilder.BaseClassLevelFeatures,
        artificer_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            artificer_level_features=artificer_level_features,
            artificer_level=artificer_level,
            subclass=ArtificerSubclass.BATTLE_SMITH.value,
            replace_spells=replace_spells,
        )
