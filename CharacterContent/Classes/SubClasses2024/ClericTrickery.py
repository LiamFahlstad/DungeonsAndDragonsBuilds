from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.ClericBase import (
    ClericMulticlassBuilder,
    ClericCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import ClericSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Cleric import ClericTrickeryFeatures
from CharacterContent.Features.ClassFeatures.Cleric import ClericFeatures
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class ClericTrickeryLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.CharmPerson)
        data.add_spell(Spells.DisguiseSelf)
        data.add_spell(Spells.Invisibility)
        data.add_spell(Spells.PassWithoutTrace)

        data.add_feature(
            ClericTrickeryFeatures.InvokeDuplicity(),
            extends=ClericFeatures.ChannelDivinity,
        )
        data.add_feature(ClericTrickeryFeatures.BlessingOfTheTrickster())


@attr.dataclass
class ClericTrickeryLevel5(ClassBuilder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.HypnoticPattern)
        data.add_spell(Spells.Nondetection)


@attr.dataclass
class ClericTrickeryLevel6(ClassBuilder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ClericTrickeryFeatures.TrickstersTransposition(),
            extends=ClericFeatures.ChannelDivinity,
        )


@attr.dataclass
class ClericTrickeryLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Confusion)
        data.add_spell(Spells.DimensionDoor)


@attr.dataclass
class ClericTrickeryLevel9(ClassBuilder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DominatePerson)
        data.add_spell(Spells.ModifyMemory)


@attr.dataclass
class ClericTrickeryLevel17(ClassBuilder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ClericTrickeryFeatures.ImprovedDuplicity(),
            extends=ClericFeatures.ChannelDivinity,
        )


class ClericTrickeryCustomStarterClassArgs(ClericCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=ClericSubclass.TRICKERY.value,
            skills=skills,
        )


class ClericTrickeryMulticlassBuilder(ClericMulticlassBuilder):

    def __init__(
        self,
        cleric_level_features: ClassBuilder.BaseClassLevelFeatures,
        cleric_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            cleric_level_features=cleric_level_features,
            cleric_level=cleric_level,
            subclass=ClericSubclass.TRICKERY.value,
            replace_spells=replace_spells,
        )
