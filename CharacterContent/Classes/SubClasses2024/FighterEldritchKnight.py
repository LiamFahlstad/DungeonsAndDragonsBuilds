from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.FighterBase import (
    FighterMulticlassBuilder,
    FighterCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import FighterSubclass, Skill
from CharacterContent.Features.ClassFeatures import SpellSlots
from CharacterContent.Features.SubClassFeatures.Fighter import (
    FighterEldritchKnightFeatures,
)
from model.content.spell_list import SpellPick


@attr.dataclass
class FighterEldritchKnightLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(FighterEldritchKnightFeatures.EldritchKnightSpellcasting())
        data.add_feature(FighterEldritchKnightFeatures.WarBond())


@attr.dataclass
class FighterEldritchKnightLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(FighterEldritchKnightFeatures.WarMagic())


@attr.dataclass
class FighterEldritchKnightLevel10(ClassBuilder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(FighterEldritchKnightFeatures.EldritchStrike())


@attr.dataclass
class FighterEldritchKnightLevel15(ClassBuilder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(FighterEldritchKnightFeatures.ArcaneCharge())


@attr.dataclass
class FighterEldritchKnightLevel18(ClassBuilder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            FighterEldritchKnightFeatures.ImprovedWarMagic(),
            extends=FighterEldritchKnightFeatures.WarMagic,
        )


class FighterEldritchKnightCustomStarterClassArgs(FighterCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=FighterSubclass.ELDRITCH_KNIGHT.value,
            skills=skills,
            caster_type=SpellSlots.CasterType.THIRD_CASTER,
        )


class FighterEldritchKnightMulticlassBuilder(FighterMulticlassBuilder):

    def __init__(
        self,
        fighter_level_features: ClassBuilder.BaseClassLevelFeatures,
        fighter_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            fighter_level_features=fighter_level_features,
            fighter_level=fighter_level,
            subclass=FighterSubclass.ELDRITCH_KNIGHT.value,
            replace_spells=replace_spells,
            caster_type=SpellSlots.CasterType.THIRD_CASTER,
        )
