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
from character_content.features.subclass_features.fighter import (
    fighter_psi_warrior_features,
)
from engine.spells.spell_list import SpellPick


@attr.dataclass
class FighterPsiWarriorLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(fighter_psi_warrior_features.PsionicPower())


@attr.dataclass
class FighterPsiWarriorLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            fighter_psi_warrior_features.TelekineticAdept(),
            extends=fighter_psi_warrior_features.PsionicPower,
        )


@attr.dataclass
class FighterPsiWarriorLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            fighter_psi_warrior_features.GuardedMind(),
            extends=fighter_psi_warrior_features.PsionicPower,
        )


@attr.dataclass
class FighterPsiWarriorLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(fighter_psi_warrior_features.BulwarkOfForce())


@attr.dataclass
class FighterPsiWarriorLevel18(class_builder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(fighter_psi_warrior_features.TelekineticMaster())


class FighterPsiWarriorCustomStarterClassArgs(FighterCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=FighterSubclass.PSI_WARRIOR.value,
            skills=skills,
        )


class FighterPsiWarriorMulticlassBuilder(FighterMulticlassBuilder):

    def __init__(
        self,
        fighter_level_features: class_builder.BaseClassLevelFeatures,
        fighter_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            fighter_level_features=fighter_level_features,
            fighter_level=fighter_level,
            subclass=FighterSubclass.PSI_WARRIOR.value,
            replace_spells=replace_spells,
        )
