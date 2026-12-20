from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.druid_base import (
    DruidMulticlassBuilder,
    DruidCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import DruidSubclass2014
from rules.abilities import Skill
from character_content.features.subclass_features_2014.druid import (
    druid_wildfire_features,
)
from engine.spells.spell_list import SpellPick


@attr.dataclass
class DruidWildfireLevel3(class_builder.SubclassLevel3):
    """Note: the source text grants Circle Spells and Summon Wildfire Spirit at 2nd level; they are
    folded into this 3rd-level grant because 2014-edition subclasses attach onto the shared,
    2024-unified base-class progression, which selects a subclass at 3rd level."""

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(druid_wildfire_features.CircleSpells())
        data.add_feature(druid_wildfire_features.SummonWildfireSpirit())


@attr.dataclass
class DruidWildfireLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            druid_wildfire_features.EnhancedBond(),
            extends=druid_wildfire_features.SummonWildfireSpirit,
        )


@attr.dataclass
class DruidWildfireLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(druid_wildfire_features.CauterizingFlames())


@attr.dataclass
class DruidWildfireLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            druid_wildfire_features.BlazingRevival(),
            extends=druid_wildfire_features.SummonWildfireSpirit,
        )


class DruidWildfireCustomStarterClassArgs(DruidCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=DruidSubclass2014.WILDFIRE.value,
            skills=skills,
        )


class DruidWildfireMulticlassBuilder(DruidMulticlassBuilder):

    def __init__(
        self,
        druid_level_features: class_builder.BaseClassLevelFeatures,
        druid_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            druid_level_features=druid_level_features,
            druid_level=druid_level,
            subclass=DruidSubclass2014.WILDFIRE.value,
            replace_spells=replace_spells,
        )
