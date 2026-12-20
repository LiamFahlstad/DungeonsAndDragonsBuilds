from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.fighter_base import (
    FighterMulticlassBuilder,
    FighterCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import FighterSubclass2014
from rules.abilities import Skill
from character_content.features.subclass_features_2014.fighter import (
    fighter_rune_knight_features,
)
from engine.spells.spell_list import SpellPick


@attr.dataclass
class FighterRuneKnightLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(fighter_rune_knight_features.BonusProficiencies())
        data.add_feature(fighter_rune_knight_features.RuneCarver())
        data.add_feature(fighter_rune_knight_features.GiantsMight())


@attr.dataclass
class FighterRuneKnightLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(fighter_rune_knight_features.RunicShield())


@attr.dataclass
class FighterRuneKnightLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            fighter_rune_knight_features.GreatStature(),
            extends=fighter_rune_knight_features.GiantsMight,
        )


@attr.dataclass
class FighterRuneKnightLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            fighter_rune_knight_features.MasterOfRunes(),
            extends=fighter_rune_knight_features.RuneCarver,
        )


@attr.dataclass
class FighterRuneKnightLevel18(class_builder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            fighter_rune_knight_features.RunicJuggernaut(),
            extends=fighter_rune_knight_features.GiantsMight,
        )


class FighterRuneKnightCustomStarterClassArgs(FighterCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=FighterSubclass2014.RUNE_KNIGHT.value,
            skills=skills,
        )


class FighterRuneKnightMulticlassBuilder(FighterMulticlassBuilder):

    def __init__(
        self,
        fighter_level_features: class_builder.BaseClassLevelFeatures,
        fighter_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            fighter_level_features=fighter_level_features,
            fighter_level=fighter_level,
            subclass=FighterSubclass2014.RUNE_KNIGHT.value,
            replace_spells=replace_spells,
        )
