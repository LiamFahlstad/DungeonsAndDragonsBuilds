from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.rogue_base import (
    RogueMulticlassBuilder,
    RogueCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import RogueSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.rogue import (
    rogue_scion_of_the_three_features,
)
from character_content.features.class_features.rogue import rogue_features
from engine.spells.spell_list import SpellPick


@attr.dataclass
class RogueScionOfTheThreeLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(rogue_scion_of_the_three_features.Bloodthirst())
        data.add_feature(rogue_scion_of_the_three_features.DreadAllegiance())


@attr.dataclass
class RogueScionOfTheThreeLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            rogue_scion_of_the_three_features.StrikeFear(),
            extends=rogue_features.SneakAttack,
        )


@attr.dataclass
class RogueScionOfTheThreeLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            rogue_scion_of_the_three_features.AuraOfMalevolence(),
            extends=rogue_scion_of_the_three_features.Bloodthirst,
        )


@attr.dataclass
class RogueScionOfTheThreeLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(rogue_scion_of_the_three_features.DreadIncarnate())


class RogueScionOfTheThreeCustomStarterClassArgs(RogueCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=RogueSubclass.SCION_OF_THE_THREE.value,
            skills=skills,
        )


class RogueScionOfTheThreeMulticlassBuilder(RogueMulticlassBuilder):

    def __init__(
        self,
        rogue_level_features: class_builder.BaseClassLevelFeatures,
        rogue_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            rogue_level_features=rogue_level_features,
            rogue_level=rogue_level,
            subclass=RogueSubclass.SCION_OF_THE_THREE.value,
            replace_spells=replace_spells,
        )
