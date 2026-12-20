from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.WarlockBase import (
    WarlockMulticlassBuilder,
    WarlockCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import WarlockSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Warlock import WarlockArchfeyFeatures
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class WarlockArchfeyLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WarlockArchfeyFeatures.ArchfeySpells())
        data.add_feature(WarlockArchfeyFeatures.StepsOfTheFey())
        data.add_spell(Spells.FaerieFire)
        data.add_spell(Spells.CalmEmotions)
        data.add_spell(Spells.MistyStep)
        data.add_spell(Spells.PhantasmalForce)
        data.add_spell(Spells.Sleep)


@attr.dataclass
class WarlockArchfeyLevel5(ClassBuilder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Blink)
        data.add_spell(Spells.PlantGrowth)


@attr.dataclass
class WarlockArchfeyLevel6(ClassBuilder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            WarlockArchfeyFeatures.MistyEscape(),
            extends=WarlockArchfeyFeatures.StepsOfTheFey,
        )


@attr.dataclass
class WarlockArchfeyLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DominateBeast)
        data.add_spell(Spells.GreaterInvisibility)


@attr.dataclass
class WarlockArchfeyLevel9(ClassBuilder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DominatePerson)
        data.add_spell(Spells.Seeming)


@attr.dataclass
class WarlockArchfeyLevel10(ClassBuilder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WarlockArchfeyFeatures.BeguilingDefenses())


@attr.dataclass
class WarlockArchfeyLevel14(ClassBuilder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WarlockArchfeyFeatures.BewitchingMagic())


class WarlockArchfeyCustomStarterClassArgs(WarlockCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=WarlockSubclass.THE_ARCHFEY.value,
            skills=skills,
        )


class WarlockArchfeyMulticlassBuilder(WarlockMulticlassBuilder):

    def __init__(
        self,
        warlock_level_features: ClassBuilder.BaseClassLevelFeatures,
        warlock_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            warlock_level_features=warlock_level_features,
            warlock_level=warlock_level,
            subclass=WarlockSubclass.THE_ARCHFEY.value,
            replace_spells=replace_spells,
        )
