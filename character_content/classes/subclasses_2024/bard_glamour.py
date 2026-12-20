from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.bard_base import (
    BardMulticlassBuilder,
    BardCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import BardSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.bard import bard_glamour_features
from character_content.features.class_features.bard import bard_features
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class BardGlamourLevel3(class_builder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.CharmPerson)
        data.add_spell(Spells.MirrorImage)
        data.add_feature(bard_glamour_features.BeguilingMagic())
        data.add_feature(
            bard_glamour_features.MantleOfInspiration(),
            extends=bard_features.BardicInspiration,
        )


@attr.dataclass
class BardGlamourLevel6(class_builder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Command)
        data.add_feature(
            bard_glamour_features.MantleOfMajesty(),
            extends=bard_features.BardicInspiration,
        )


@attr.dataclass
class BardGlamourLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(bard_glamour_features.UnbreakableMajesty())


class BardGlamourCustomStarterClassArgs(BardCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=BardSubclass.GLAMOUR.value,
            skills=skills,
        )


class BardGlamourMulticlassBuilder(BardMulticlassBuilder):

    def __init__(
        self,
        bard_level_features: class_builder.BaseClassLevelFeatures,
        bard_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            bard_level_features=bard_level_features,
            bard_level=bard_level,
            subclass=BardSubclass.GLAMOUR.value,
            replace_spells=replace_spells,
        )
