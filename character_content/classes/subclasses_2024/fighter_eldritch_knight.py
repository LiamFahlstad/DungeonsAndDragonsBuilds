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
from character_content.features.class_features import spell_slots
from character_content.features.subclass_features.fighter import (
    fighter_eldritch_knight_features,
)
from engine.spells.spell_list import SpellPick


@attr.dataclass
class FighterEldritchKnightLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(fighter_eldritch_knight_features.EldritchKnightSpellcasting())
        data.add_feature(fighter_eldritch_knight_features.WarBond())


@attr.dataclass
class FighterEldritchKnightLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(fighter_eldritch_knight_features.WarMagic())


@attr.dataclass
class FighterEldritchKnightLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(fighter_eldritch_knight_features.EldritchStrike())


@attr.dataclass
class FighterEldritchKnightLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(fighter_eldritch_knight_features.ArcaneCharge())


@attr.dataclass
class FighterEldritchKnightLevel18(class_builder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            fighter_eldritch_knight_features.ImprovedWarMagic(),
            extends=fighter_eldritch_knight_features.WarMagic,
        )


class FighterEldritchKnightCustomStarterClassArgs(FighterCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=FighterSubclass.ELDRITCH_KNIGHT.value,
            skills=skills,
            caster_type=spell_slots.CasterType.THIRD_CASTER,
        )


class FighterEldritchKnightMulticlassBuilder(FighterMulticlassBuilder):

    def __init__(
        self,
        fighter_level_features: class_builder.BaseClassLevelFeatures,
        fighter_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            fighter_level_features=fighter_level_features,
            fighter_level=fighter_level,
            subclass=FighterSubclass.ELDRITCH_KNIGHT.value,
            replace_spells=replace_spells,
            caster_type=spell_slots.CasterType.THIRD_CASTER,
        )
