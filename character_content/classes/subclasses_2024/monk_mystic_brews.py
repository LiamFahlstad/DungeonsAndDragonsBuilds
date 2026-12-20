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
from character_content.features.subclass_features.monk import monk_mystic_brews_features
from character_content.features.class_features.monk import monk_features
from engine.spells.spell_list import SpellPick


@attr.dataclass
class MonkMysticBrewsLevel3(class_builder.SubclassLevel3):
    # Performance, or a Monk skill if you already have Performance.
    bonus_skill: Skill = Skill.PERFORMANCE

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            monk_mystic_brews_features.BonusProficiencies(self.bonus_skill)
        )
        data.add_feature(
            monk_mystic_brews_features.DrunkenTechnique(),
            extends=monk_features.MonksFocus,
        )


@attr.dataclass
class MonkMysticBrewsLevel6(class_builder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(monk_mystic_brews_features.TipsySway())
        data.add_feature(monk_mystic_brews_features.MysticBrew())


@attr.dataclass
class MonkMysticBrewsLevel11(class_builder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            monk_mystic_brews_features.WizenedBrewer(),
            extends=monk_mystic_brews_features.MysticBrew,
        )


@attr.dataclass
class MonkMysticBrewsLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            monk_mystic_brews_features.MasterBrewer(),
            extends=monk_mystic_brews_features.MysticBrew,
        )
        data.add_feature(
            monk_mystic_brews_features.IntoxicatedFrenzy(),
            extends=monk_features.MonksFocus,
        )


class MonkMysticBrewsCustomStarterClassArgs(MonkCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
        monk_level: int,
        unarmed_strike: Ability,
    ):
        super().__init__(
            subclass=MonkSubclass.MYSTIC_BREWS.value,
            skills=skills,
            monk_level=monk_level,
            unarmed_strike=unarmed_strike,
        )


class MonkMysticBrewsMulticlassBuilder(MonkMulticlassBuilder):

    def __init__(
        self,
        monk_level_features: class_builder.BaseClassLevelFeatures,
        monk_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            monk_level_features=monk_level_features,
            monk_level=monk_level,
            subclass=MonkSubclass.MYSTIC_BREWS.value,
            replace_spells=replace_spells,
        )
