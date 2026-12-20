from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.FighterBase import (
    FighterMulticlassBuilder,
    FighterCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import FighterSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Fighter import FighterPsiWarriorFeatures
from model.content.spell_list import SpellPick


@attr.dataclass
class FighterPsiWarriorLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(FighterPsiWarriorFeatures.PsionicPower())


@attr.dataclass
class FighterPsiWarriorLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            FighterPsiWarriorFeatures.TelekineticAdept(),
            extends=FighterPsiWarriorFeatures.PsionicPower,
        )


@attr.dataclass
class FighterPsiWarriorLevel10(ClassBuilder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            FighterPsiWarriorFeatures.GuardedMind(),
            extends=FighterPsiWarriorFeatures.PsionicPower,
        )


@attr.dataclass
class FighterPsiWarriorLevel15(ClassBuilder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(FighterPsiWarriorFeatures.BulwarkOfForce())


@attr.dataclass
class FighterPsiWarriorLevel18(ClassBuilder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(FighterPsiWarriorFeatures.TelekineticMaster())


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
        fighter_level_features: ClassBuilder.BaseClassLevelFeatures,
        fighter_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            fighter_level_features=fighter_level_features,
            fighter_level=fighter_level,
            subclass=FighterSubclass.PSI_WARRIOR.value,
            replace_spells=replace_spells,
        )
