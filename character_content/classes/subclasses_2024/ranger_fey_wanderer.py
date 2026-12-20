from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.ranger_base import (
    RangerMulticlassBuilder,
    RangerCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import RangerSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.ranger import (
    ranger_fey_wanderer_features,
)
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class RangerFeyWandererLevel3(class_builder.SubclassLevel3):
    # Otherworldly Glamour: Deception, Performance, or Persuasion.
    skill: Skill

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ranger_fey_wanderer_features.DreadfulStrikes())
        data.add_feature(ranger_fey_wanderer_features.FeyWandererSpells())
        data.add_feature(ranger_fey_wanderer_features.OtherworldlyGlamour(self.skill))
        data.add_spell(Spells.CharmPerson)


@attr.dataclass
class RangerFeyWandererLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.MistyStep)


@attr.dataclass
class RangerFeyWandererLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ranger_fey_wanderer_features.BeguilingTwist())


@attr.dataclass
class RangerFeyWandererLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.SummonFey)


@attr.dataclass
class RangerFeyWandererLevel11(class_builder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ranger_fey_wanderer_features.FeyReinforcements())


@attr.dataclass
class RangerFeyWandererLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DimensionDoor)


@attr.dataclass
class RangerFeyWandererLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ranger_fey_wanderer_features.MistyWanderer())


@attr.dataclass
class RangerFeyWandererLevel17(class_builder.SubclassLevel17):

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
        ranger_level_features: class_builder.BaseClassLevelFeatures,
        ranger_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            ranger_level_features=ranger_level_features,
            ranger_level=ranger_level,
            subclass=RangerSubclass.FEY_WANDERER.value,
            replace_spells=replace_spells,
        )
