from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.fighter_base import (
    FighterMulticlassBuilder,
    FighterCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import FighterSubclass
from rules.abilities import Skill
from character_content.features.combat_features import maneuvers
from character_content.features.subclass_features.fighter import (
    fighter_battle_master_features,
)
from engine.spells.spell_list import SpellPick


@attr.dataclass
class FighterBattleMasterLevel3(class_builder.SubclassLevel3):
    maneuver_1: maneuvers.Maneuver
    maneuver_2: maneuvers.Maneuver
    maneuver_3: maneuvers.Maneuver

    def add_features(
        self,
        data: Grants,
    ) -> None:
        superiority_dice = fighter_battle_master_features.SuperiorityDice()
        data.add_feature(self.maneuver_1, extends=superiority_dice)
        data.add_feature(self.maneuver_2, extends=superiority_dice)
        data.add_feature(self.maneuver_3, extends=superiority_dice)
        data.add_feature(superiority_dice)
        data.add_feature(fighter_battle_master_features.StudentOfWar())


@attr.dataclass
class FighterBattleMasterLevel7(class_builder.SubclassLevel7):
    maneuver_1: maneuvers.Maneuver
    maneuver_2: maneuvers.Maneuver

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            self.maneuver_1, extends=fighter_battle_master_features.SuperiorityDice
        )
        data.add_feature(
            self.maneuver_2, extends=fighter_battle_master_features.SuperiorityDice
        )
        data.add_feature(fighter_battle_master_features.KnowYourEnemy())


@attr.dataclass
class FighterBattleMasterLevel10(class_builder.SubclassLevel10):
    maneuver_1: maneuvers.Maneuver
    maneuver_2: maneuvers.Maneuver

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            self.maneuver_1, extends=fighter_battle_master_features.SuperiorityDice
        )
        data.add_feature(
            self.maneuver_2, extends=fighter_battle_master_features.SuperiorityDice
        )
        data.add_feature(
            fighter_battle_master_features.ImprovedCombatSuperiority(),
            extends=fighter_battle_master_features.SuperiorityDice,
        )


@attr.dataclass
class FighterBattleMasterLevel15(class_builder.SubclassLevel15):
    maneuver_1: maneuvers.Maneuver
    maneuver_2: maneuvers.Maneuver

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            self.maneuver_1, extends=fighter_battle_master_features.SuperiorityDice
        )
        data.add_feature(
            self.maneuver_2, extends=fighter_battle_master_features.SuperiorityDice
        )
        data.add_feature(
            fighter_battle_master_features.Relentless(),
            extends=fighter_battle_master_features.SuperiorityDice,
        )


@attr.dataclass
class FighterBattleMasterLevel18(class_builder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            fighter_battle_master_features.UltimateCombatSuperiority(),
            extends=fighter_battle_master_features.SuperiorityDice,
        )


class FighterBattleMasterCustomStarterClassArgs(FighterCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=FighterSubclass.BATTLE_MASTER.value,
            skills=skills,
        )


class FighterBattleMasterMulticlassBuilder(FighterMulticlassBuilder):

    def __init__(
        self,
        fighter_level_features: class_builder.BaseClassLevelFeatures,
        fighter_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            fighter_level_features=fighter_level_features,
            fighter_level=fighter_level,
            subclass=FighterSubclass.BATTLE_MASTER.value,
            replace_spells=replace_spells,
        )
