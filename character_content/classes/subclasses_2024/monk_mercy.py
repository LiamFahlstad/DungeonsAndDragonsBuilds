from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.monk_base import (
    MonkMulticlassBuilder,
    MonkCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.abilities import Ability, Skill
from rules.classes import MonkSubclass
from character_content.features.subclass_features.monk import monk_mercy_features
from character_content.features.class_features.monk import monk_features
from engine.spells.spell_list import SpellPick


@attr.dataclass
class MonkMercyLevel3(class_builder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            monk_mercy_features.HandOfHarm(), extends=monk_features.MonksFocus
        )
        data.add_feature(
            monk_mercy_features.HandOfHealing(), extends=monk_features.MonksFocus
        )
        data.add_feature(monk_mercy_features.ImplementsOfMercy())


@attr.dataclass
class MonkMercyLevel6(class_builder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            monk_mercy_features.PhysiciansTouch(),
            extends=monk_mercy_features.HandOfHarm,
        )


@attr.dataclass
class MonkMercyLevel11(class_builder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(monk_mercy_features.FlurryOfHealingAndHarm())


@attr.dataclass
class MonkMercyLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            monk_mercy_features.HandOfUltimateMercy(), extends=monk_features.MonksFocus
        )


class MonkMercyCustomStarterClassArgs(MonkCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
        monk_level: int,
        unarmed_strike: Ability,
    ):
        super().__init__(
            subclass=MonkSubclass.MERCY.value,
            skills=skills,
            monk_level=monk_level,
            unarmed_strike=unarmed_strike,
        )


class MonkMercyMulticlassBuilder(MonkMulticlassBuilder):

    def __init__(
        self,
        monk_level_features: class_builder.BaseClassLevelFeatures,
        monk_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            monk_level_features=monk_level_features,
            monk_level=monk_level,
            subclass=MonkSubclass.MERCY.value,
            replace_spells=replace_spells,
        )
