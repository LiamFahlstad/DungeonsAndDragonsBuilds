from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.bard_base import (
    BardMulticlassBuilder,
    BardCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import BardSubclass2014
from rules.abilities import Skill
from character_content.features.combat_features import fighting_styles
from character_content.features.subclass_features_2014.bard import bard_swords_features
from engine.spells.spell_list import SpellPick


@attr.dataclass
class BardSwordsLevel3(class_builder.SubclassLevel3):
    fighting_style: fighting_styles.FightingStyle

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(bard_swords_features.BonusProficiencies())
        data.add_feature(bard_swords_features.BladeFlourish())
        data.add_fighting_style(self.fighting_style)


@attr.dataclass
class BardSwordsLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(bard_swords_features.ExtraAttack())


@attr.dataclass
class BardSwordsLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            bard_swords_features.MastersFlourish(),
            extends=bard_swords_features.BladeFlourish,
        )


class BardSwordsCustomStarterClassArgs(BardCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=BardSubclass2014.SWORD.value,
            skills=skills,
        )


class BardSwordsMulticlassBuilder(BardMulticlassBuilder):

    def __init__(
        self,
        bard_level_features: class_builder.BaseClassLevelFeatures,
        bard_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            bard_level_features=bard_level_features,
            bard_level=bard_level,
            subclass=BardSubclass2014.SWORD.value,
            replace_spells=replace_spells,
        )
