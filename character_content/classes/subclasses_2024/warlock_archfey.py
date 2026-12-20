from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.warlock_base import (
    WarlockMulticlassBuilder,
    WarlockCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import WarlockSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.warlock import (
    warlock_archfey_features,
)
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class WarlockArchfeyLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(warlock_archfey_features.ArchfeySpells())
        data.add_feature(warlock_archfey_features.StepsOfTheFey())
        data.add_spell(Spells.FaerieFire)
        data.add_spell(Spells.CalmEmotions)
        data.add_spell(Spells.MistyStep)
        data.add_spell(Spells.PhantasmalForce)
        data.add_spell(Spells.Sleep)


@attr.dataclass
class WarlockArchfeyLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Blink)
        data.add_spell(Spells.PlantGrowth)


@attr.dataclass
class WarlockArchfeyLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            warlock_archfey_features.MistyEscape(),
            extends=warlock_archfey_features.StepsOfTheFey,
        )


@attr.dataclass
class WarlockArchfeyLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DominateBeast)
        data.add_spell(Spells.GreaterInvisibility)


@attr.dataclass
class WarlockArchfeyLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DominatePerson)
        data.add_spell(Spells.Seeming)


@attr.dataclass
class WarlockArchfeyLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(warlock_archfey_features.BeguilingDefenses())


@attr.dataclass
class WarlockArchfeyLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(warlock_archfey_features.BewitchingMagic())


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
        warlock_level_features: class_builder.BaseClassLevelFeatures,
        warlock_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            warlock_level_features=warlock_level_features,
            warlock_level=warlock_level,
            subclass=WarlockSubclass.THE_ARCHFEY.value,
            replace_spells=replace_spells,
        )
