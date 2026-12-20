from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.druid_base import (
    DruidCustomStarterClassArgs,
    DruidMulticlassBuilder,
)
from engine.character.grants import Grants
from rules.classes import DruidSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.druid import druid_vermin_features
from character_content.features.subclass_features.druid.druid_vermin_features import (
    VERMIN_SPELLS_SOURCE,
)
from character_content.features.class_features.druid import druid_features
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class DruidVerminLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(druid_vermin_features.CircleOfVerminSpells())
        data.add_feature(
            druid_vermin_features.VerminCompanions(),
            extends=druid_features.WildCompanion,
        )
        data.add_spell(Spells.AnimalFriendship, source=VERMIN_SPELLS_SOURCE)
        data.add_spell(Spells.AnimalMessenger, source=VERMIN_SPELLS_SOURCE)
        data.add_spell(Spells.ExpeditiousRetreat, source=VERMIN_SPELLS_SOURCE)
        data.add_spell(Spells.PassWithoutTrace, source=VERMIN_SPELLS_SOURCE)


@attr.dataclass
class DruidVerminLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ConjureAnimals, source=VERMIN_SPELLS_SOURCE)
        data.add_spell(Spells.Fear, source=VERMIN_SPELLS_SOURCE)


@attr.dataclass
class DruidVerminLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            druid_vermin_features.StrengthenedSwarm(),
            extends=druid_vermin_features.VerminCompanions,
        )


@attr.dataclass
class DruidVerminLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ConjureVermin, source=VERMIN_SPELLS_SOURCE)
        data.add_spell(Spells.PhantasmalKiller, source=VERMIN_SPELLS_SOURCE)


@attr.dataclass
class DruidVerminLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.InsectPlague, source=VERMIN_SPELLS_SOURCE)
        data.add_spell(Spells.YolandesRegalPresence, source=VERMIN_SPELLS_SOURCE)


@attr.dataclass
class DruidVerminLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(druid_vermin_features.VerminProtectors())


@attr.dataclass
class DruidVerminLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            druid_vermin_features.VerminDominion(),
            extends=druid_vermin_features.VerminCompanions,
        )


class DruidVerminCustomStarterClassArgs(DruidCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=DruidSubclass.VERMIN.value,
            skills=skills,
        )


class DruidVerminMulticlassBuilder(DruidMulticlassBuilder):

    def __init__(
        self,
        druid_level_features: class_builder.BaseClassLevelFeatures,
        druid_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            druid_level_features=druid_level_features,
            druid_level=druid_level,
            subclass=DruidSubclass.VERMIN.value,
            replace_spells=replace_spells,
        )
