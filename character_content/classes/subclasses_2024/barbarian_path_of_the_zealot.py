from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.barbarian_base import (
    BarbarianMulticlassBuilder,
    BarbarianCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import BarbarianSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.barbarian import (
    barbarian_path_of_the_zealot_features,
)
from character_content.features.class_features.barbarian import barbarian_features
from engine.spells.spell_list import SpellPick


@attr.dataclass
class BarbarianZealotLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            barbarian_path_of_the_zealot_features.DivineFury(),
            extends=barbarian_features.Rage,
        )
        data.add_feature(barbarian_path_of_the_zealot_features.WarriorOfTheGods())


@attr.dataclass
class BarbarianZealotLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            barbarian_path_of_the_zealot_features.FanaticalFocus(),
            extends=barbarian_features.Rage,
        )


@attr.dataclass
class BarbarianZealotLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(barbarian_path_of_the_zealot_features.ZealousPresence())


@attr.dataclass
class BarbarianZealotLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            barbarian_path_of_the_zealot_features.RageOfTheGods(),
            extends=barbarian_features.Rage,
        )


class BarbarianZealotCustomStarterClassArgs(BarbarianCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=BarbarianSubclass.PATH_OF_THE_ZEALOT.value,
            skills=skills,
        )


class BarbarianZealotMulticlassBuilder(BarbarianMulticlassBuilder):

    def __init__(
        self,
        barbarian_level_features: class_builder.BaseClassLevelFeatures,
        barbarian_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            barbarian_level_features=barbarian_level_features,
            barbarian_level=barbarian_level,
            subclass=BarbarianSubclass.PATH_OF_THE_ZEALOT.value,
            replace_spells=replace_spells,
        )
