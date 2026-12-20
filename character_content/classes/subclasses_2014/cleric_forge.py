from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.cleric_base import (
    ClericMulticlassBuilder,
    ClericCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import ClericSubclass2014
from rules.abilities import Skill
from character_content.features.subclass_features_2014.cleric import (
    cleric_forge_features,
)
from engine.spells.spell_list import SpellPick


@attr.dataclass
class ClericForgeLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(cleric_forge_features.BonusProficiencies())
        data.add_feature(cleric_forge_features.BlessingOfTheForge())
        data.add_feature(cleric_forge_features.ForgeDomainSpells())
        data.add_feature(cleric_forge_features.ArtisansBlessingChannelDivinity())


@attr.dataclass
class ClericForgeLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(cleric_forge_features.SoulOfTheForge())


@attr.dataclass
class ClericForgeLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            cleric_forge_features.SaintOfForgeAndFire(),
            extends=cleric_forge_features.SoulOfTheForge,
        )


class ClericForgeCustomStarterClassArgs(ClericCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=ClericSubclass2014.FORGE.value,
            skills=skills,
        )


class ClericForgeMulticlassBuilder(ClericMulticlassBuilder):

    def __init__(
        self,
        cleric_level_features: class_builder.BaseClassLevelFeatures,
        cleric_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            cleric_level_features=cleric_level_features,
            cleric_level=cleric_level,
            subclass=ClericSubclass2014.FORGE.value,
            replace_spells=replace_spells,
        )
