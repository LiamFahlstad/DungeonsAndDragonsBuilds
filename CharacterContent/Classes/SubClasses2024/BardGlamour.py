from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.BardBase import (
    BardMulticlassBuilder,
    BardCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import BardSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Bard import BardGlamourFeatures
from CharacterContent.Features.ClassFeatures.Bard import BardFeatures
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class BardGlamourLevel3(ClassBuilder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.CharmPerson)
        data.add_spell(Spells.MirrorImage)
        data.add_feature(BardGlamourFeatures.BeguilingMagic())
        data.add_feature(
            BardGlamourFeatures.MantleOfInspiration(),
            extends=BardFeatures.BardicInspiration,
        )


@attr.dataclass
class BardGlamourLevel6(ClassBuilder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Command)
        data.add_feature(
            BardGlamourFeatures.MantleOfMajesty(),
            extends=BardFeatures.BardicInspiration,
        )


@attr.dataclass
class BardGlamourLevel14(ClassBuilder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(BardGlamourFeatures.UnbreakableMajesty())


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
        bard_level_features: ClassBuilder.BaseClassLevelFeatures,
        bard_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            bard_level_features=bard_level_features,
            bard_level=bard_level,
            subclass=BardSubclass.GLAMOUR.value,
            replace_spells=replace_spells,
        )
