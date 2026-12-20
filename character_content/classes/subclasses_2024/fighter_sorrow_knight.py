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
from character_content.features.class_features.fighter import fighter_features
from character_content.features.subclass_features.fighter import (
    fighter_sorrow_knight_features,
)
from engine.spells.spell_list import SpellPick


@attr.dataclass
class FighterSorrowKnightLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(fighter_sorrow_knight_features.DespairingStrikes())
        data.add_feature(fighter_sorrow_knight_features.SolemnGaze())


@attr.dataclass
class FighterSorrowKnightLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        # A rider on Tactical Shift, which is itself an extension of Second
        # Wind (FighterBase level 5). Extensions only match top-level
        # features, so this rides on Second Wind's card beside Tactical Shift.
        data.add_feature(
            fighter_sorrow_knight_features.DreadedAppearance(),
            extends=fighter_features.SecondWind,
        )


@attr.dataclass
class FighterSorrowKnightLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            fighter_sorrow_knight_features.UnsettledStrikes(),
            extends=fighter_sorrow_knight_features.DespairingStrikes,
        )


@attr.dataclass
class FighterSorrowKnightLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(fighter_sorrow_knight_features.GrimConstitution())


@attr.dataclass
class FighterSorrowKnightLevel18(class_builder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            fighter_sorrow_knight_features.GrievingMantle(),
            extends=fighter_features.ActionSurge,
        )


class FighterSorrowKnightCustomStarterClassArgs(FighterCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=FighterSubclass.SORROW_KNIGHT.value,
            skills=skills,
        )


class FighterSorrowKnightMulticlassBuilder(FighterMulticlassBuilder):

    def __init__(
        self,
        fighter_level_features: class_builder.BaseClassLevelFeatures,
        fighter_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            fighter_level_features=fighter_level_features,
            fighter_level=fighter_level,
            subclass=FighterSubclass.SORROW_KNIGHT.value,
            replace_spells=replace_spells,
        )
