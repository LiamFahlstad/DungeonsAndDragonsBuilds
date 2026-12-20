from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.RangerBase import (
    RangerMulticlassBuilder,
    RangerCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import RangerSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Ranger import RangerFeyWandererFeatures
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class RangerFeyWandererLevel3(ClassBuilder.SubclassLevel3):
    # Otherworldly Glamour: Deception, Performance, or Persuasion.
    skill: Skill

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(RangerFeyWandererFeatures.DreadfulStrikes())
        data.add_feature(RangerFeyWandererFeatures.FeyWandererSpells())
        data.add_feature(RangerFeyWandererFeatures.OtherworldlyGlamour(self.skill))
        data.add_spell(Spells.CharmPerson)


@attr.dataclass
class RangerFeyWandererLevel5(ClassBuilder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.MistyStep)


@attr.dataclass
class RangerFeyWandererLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(RangerFeyWandererFeatures.BeguilingTwist())


@attr.dataclass
class RangerFeyWandererLevel9(ClassBuilder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.SummonFey)


@attr.dataclass
class RangerFeyWandererLevel11(ClassBuilder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(RangerFeyWandererFeatures.FeyReinforcements())


@attr.dataclass
class RangerFeyWandererLevel13(ClassBuilder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DimensionDoor)


@attr.dataclass
class RangerFeyWandererLevel15(ClassBuilder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(RangerFeyWandererFeatures.MistyWanderer())


@attr.dataclass
class RangerFeyWandererLevel17(ClassBuilder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Mislead)


class RangerFeyWandererCustomStarterClassArgs(RangerCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=RangerSubclass.FEY_WANDERER.value,
            skills=skills,
        )


class RangerFeyWandererMulticlassBuilder(RangerMulticlassBuilder):

    def __init__(
        self,
        ranger_level_features: ClassBuilder.BaseClassLevelFeatures,
        ranger_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            ranger_level_features=ranger_level_features,
            ranger_level=ranger_level,
            subclass=RangerSubclass.FEY_WANDERER.value,
            replace_spells=replace_spells,
        )
