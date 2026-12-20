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
from character_content.features.class_features.cleric import cleric_features
from character_content.features.subclass_features_2014.cleric import (
    cleric_order_features,
)
from engine.character.feature_grants import IfParentMissing
from engine.spells.spell_list import SpellPick


@attr.dataclass
class ClericOrderLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(cleric_order_features.BonusProficiencies())
        data.add_feature(cleric_order_features.VoiceOfAuthority())
        data.add_feature(cleric_order_features.OrderDomainSpells())
        data.add_feature(cleric_order_features.OrdersDemandChannelDivinity())


@attr.dataclass
class ClericOrderLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(cleric_order_features.EmbodimentOfTheLaw())


@attr.dataclass
class ClericOrderLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        # The 2024 base Cleric's Blessed Strikes replaces the 2014 domain's own
        # Divine Strike, so Order's Wrath rides on that when it was chosen.
        data.add_feature(
            cleric_order_features.OrdersWrath(),
            extends=cleric_features.DivineStrike,
            if_missing=IfParentMissing.STANDALONE,
        )


class ClericOrderCustomStarterClassArgs(ClericCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=ClericSubclass2014.ORDER.value,
            skills=skills,
        )


class ClericOrderMulticlassBuilder(ClericMulticlassBuilder):

    def __init__(
        self,
        cleric_level_features: class_builder.BaseClassLevelFeatures,
        cleric_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            cleric_level_features=cleric_level_features,
            cleric_level=cleric_level,
            subclass=ClericSubclass2014.ORDER.value,
            replace_spells=replace_spells,
        )
