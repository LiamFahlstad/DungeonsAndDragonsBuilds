from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.sorcerer_base import (
    SorcererMulticlassBuilder,
    SorcererCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import SorcererSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.sorcerer import (
    sorcerer_wild_magic_features,
)
from engine.spells.spell_list import SpellPick


@attr.dataclass
class SorcererWildMagicLevel3(class_builder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(sorcerer_wild_magic_features.WildMagicSurge())
        data.add_feature(
            sorcerer_wild_magic_features.WildMagicSurgeTable(),
            extends=sorcerer_wild_magic_features.WildMagicSurge,
        )
        data.add_feature(sorcerer_wild_magic_features.TidesOfChaos())


@attr.dataclass
class SorcererWildMagicLevel6(class_builder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(sorcerer_wild_magic_features.BendLuck())


@attr.dataclass
class SorcererWildMagicLevel14(class_builder.SubclassLevel14):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            sorcerer_wild_magic_features.ControlledChaos(),
            extends=sorcerer_wild_magic_features.WildMagicSurge,
        )


@attr.dataclass
class SorcererWildMagicLevel18(class_builder.SubclassLevel18):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            sorcerer_wild_magic_features.TamedSurge(),
            extends=sorcerer_wild_magic_features.WildMagicSurge,
        )


class SorcererWildMagicCustomStarterClassArgs(SorcererCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=SorcererSubclass.WILD_MAGIC.value,
            skills=skills,
        )


class SorcererWildMagicMulticlassBuilder(SorcererMulticlassBuilder):

    def __init__(
        self,
        sorcerer_level_features: class_builder.BaseClassLevelFeatures,
        sorcerer_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            sorcerer_level_features=sorcerer_level_features,
            sorcerer_level=sorcerer_level,
            subclass=SorcererSubclass.WILD_MAGIC.value,
            replace_spells=replace_spells,
        )
