from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.DruidBase import (
    DruidCustomStarterClassArgs,
    DruidMulticlassBuilder,
)
from model.grants import Grants
from core.definitions import DruidSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Druid import DruidVerminFeatures
from CharacterContent.Features.SubClassFeatures.Druid.DruidVerminFeatures import (
    VERMIN_SPELLS_SOURCE,
)
from CharacterContent.Features.ClassFeatures.Druid import DruidFeatures
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class DruidVerminLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(DruidVerminFeatures.CircleOfVerminSpells())
        data.add_feature(
            DruidVerminFeatures.VerminCompanions(),
            extends=DruidFeatures.WildCompanion,
        )
        data.add_spell(Spells.AnimalFriendship, source=VERMIN_SPELLS_SOURCE)
        data.add_spell(Spells.AnimalMessenger, source=VERMIN_SPELLS_SOURCE)
        data.add_spell(Spells.ExpeditiousRetreat, source=VERMIN_SPELLS_SOURCE)
        data.add_spell(Spells.PassWithoutTrace, source=VERMIN_SPELLS_SOURCE)


@attr.dataclass
class DruidVerminLevel5(ClassBuilder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ConjureAnimals, source=VERMIN_SPELLS_SOURCE)
        data.add_spell(Spells.Fear, source=VERMIN_SPELLS_SOURCE)


@attr.dataclass
class DruidVerminLevel6(ClassBuilder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            DruidVerminFeatures.StrengthenedSwarm(),
            extends=DruidVerminFeatures.VerminCompanions,
        )


@attr.dataclass
class DruidVerminLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ConjureVermin, source=VERMIN_SPELLS_SOURCE)
        data.add_spell(Spells.PhantasmalKiller, source=VERMIN_SPELLS_SOURCE)


@attr.dataclass
class DruidVerminLevel9(ClassBuilder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.InsectPlague, source=VERMIN_SPELLS_SOURCE)
        data.add_spell(Spells.YolandesRegalPresence, source=VERMIN_SPELLS_SOURCE)


@attr.dataclass
class DruidVerminLevel10(ClassBuilder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(DruidVerminFeatures.VerminProtectors())


@attr.dataclass
class DruidVerminLevel14(ClassBuilder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            DruidVerminFeatures.VerminDominion(),
            extends=DruidVerminFeatures.VerminCompanions,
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
        druid_level_features: ClassBuilder.BaseClassLevelFeatures,
        druid_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            druid_level_features=druid_level_features,
            druid_level=druid_level,
            subclass=DruidSubclass.VERMIN.value,
            replace_spells=replace_spells,
        )
