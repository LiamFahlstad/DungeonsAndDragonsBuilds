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
from character_content.features.class_features import spell_slots
from character_content.features.class_features.monk import monk_features
from character_content.features.subclass_features.monk import monk_mystic_arts_features
from engine.spells.spell_list import SpellPick


@attr.dataclass
class MonkMysticArtsLevel3(class_builder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(monk_mystic_arts_features.MysticArtsSpellcasting())


@attr.dataclass
class MonkMysticArtsLevel6(class_builder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(monk_mystic_arts_features.MysticFightingStyle())
        data.add_feature(
            monk_mystic_arts_features.MysticFocus(), extends=monk_features.MonksFocus
        )


@attr.dataclass
class MonkMysticArtsLevel11(class_builder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(monk_mystic_arts_features.FocusedStrike())


@attr.dataclass
class MonkMysticArtsLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            monk_mystic_arts_features.ImprovedMysticFightingStyle(),
            extends=monk_mystic_arts_features.MysticFightingStyle,
        )


class MonkMysticArtsCustomStarterClassArgs(MonkCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
        monk_level: int,
        unarmed_strike: Ability,
    ):
        super().__init__(
            subclass=MonkSubclass.MYSTIC_ARTS.value,
            skills=skills,
            monk_level=monk_level,
            unarmed_strike=unarmed_strike,
            caster_type=spell_slots.CasterType.THIRD_CASTER,
        )


class MonkMysticArtsMulticlassBuilder(MonkMulticlassBuilder):

    def __init__(
        self,
        monk_level_features: class_builder.BaseClassLevelFeatures,
        monk_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            monk_level_features=monk_level_features,
            monk_level=monk_level,
            subclass=MonkSubclass.MYSTIC_ARTS.value,
            replace_spells=replace_spells,
            caster_type=spell_slots.CasterType.THIRD_CASTER,
        )
