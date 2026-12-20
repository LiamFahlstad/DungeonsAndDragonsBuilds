from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.cleric_base import (
    ClericMulticlassBuilder,
    ClericCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import ClericSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.cleric import cleric_trickery_features
from character_content.features.class_features.cleric import cleric_features
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class ClericTrickeryLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.CharmPerson)
        data.add_spell(Spells.DisguiseSelf)
        data.add_spell(Spells.Invisibility)
        data.add_spell(Spells.PassWithoutTrace)

        data.add_feature(
            cleric_trickery_features.InvokeDuplicity(),
            extends=cleric_features.ChannelDivinity,
        )
        data.add_feature(cleric_trickery_features.BlessingOfTheTrickster())


@attr.dataclass
class ClericTrickeryLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.HypnoticPattern)
        data.add_spell(Spells.Nondetection)


@attr.dataclass
class ClericTrickeryLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            cleric_trickery_features.TrickstersTransposition(),
            extends=cleric_features.ChannelDivinity,
        )


@attr.dataclass
class ClericTrickeryLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Confusion)
        data.add_spell(Spells.DimensionDoor)


@attr.dataclass
class ClericTrickeryLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DominatePerson)
        data.add_spell(Spells.ModifyMemory)


@attr.dataclass
class ClericTrickeryLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            cleric_trickery_features.ImprovedDuplicity(),
            extends=cleric_features.ChannelDivinity,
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
        cleric_level_features: class_builder.BaseClassLevelFeatures,
        cleric_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            cleric_level_features=cleric_level_features,
            cleric_level=cleric_level,
            subclass=ClericSubclass.TRICKERY.value,
            replace_spells=replace_spells,
        )
