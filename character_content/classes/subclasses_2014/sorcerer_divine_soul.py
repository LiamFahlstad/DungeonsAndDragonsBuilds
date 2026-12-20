from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.sorcerer_base import (
    SorcererMulticlassBuilder,
    SorcererCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import SorcererSubclass2014
from rules.abilities import Skill
from character_content.features.subclass_features_2014.sorcerer import (
    sorcerer_divine_soul_features,
)
from character_content.features.class_features.sorcerer import sorcerer_features
from engine.spells.spell_list import SpellPick


@attr.dataclass
class SorcererDivineSoulLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            sorcerer_divine_soul_features.DivineMagic(),
            extends=sorcerer_features.Spellcasting,
        )
        data.add_feature(sorcerer_divine_soul_features.FavoredByTheGods())


@attr.dataclass
class SorcererDivineSoulLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(sorcerer_divine_soul_features.EmpoweredHealing())


@attr.dataclass
class SorcererDivineSoulLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(sorcerer_divine_soul_features.AngelicForm())


@attr.dataclass
class SorcererDivineSoulLevel18(class_builder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(sorcerer_divine_soul_features.UnearthlyRecovery())


class SorcererDivineSoulCustomStarterClassArgs(SorcererCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=SorcererSubclass2014.DIVINE_SOUL.value,
            skills=skills,
        )


class SorcererDivineSoulMulticlassBuilder(SorcererMulticlassBuilder):

    def __init__(
        self,
        sorcerer_level_features: class_builder.BaseClassLevelFeatures,
        sorcerer_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            sorcerer_level_features=sorcerer_level_features,
            sorcerer_level=sorcerer_level,
            subclass=SorcererSubclass2014.DIVINE_SOUL.value,
            replace_spells=replace_spells,
        )
