from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.cleric_base import (
    ClericMulticlassBuilder,
    ClericCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import ClericSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.cleric import cleric_life_features
from character_content.features.class_features.cleric import cleric_features
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class ClericLifeLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Bless)
        data.add_spell(Spells.CureWounds)
        data.add_spell(Spells.Aid)
        data.add_spell(Spells.LesserRestoration)

        data.add_feature(
            cleric_life_features.PreserveLife(), extends=cleric_features.ChannelDivinity
        )
        data.add_feature(cleric_life_features.DiscipleOfLife())


@attr.dataclass
class ClericLifeLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.MassHealingWord)
        data.add_spell(Spells.Revivify)


@attr.dataclass
class ClericLifeLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(cleric_life_features.BlessedHealer())


@attr.dataclass
class ClericLifeLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.AuraOfLife)
        data.add_spell(Spells.DeathWard)


@attr.dataclass
class ClericLifeLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.GreaterRestoration)
        data.add_spell(Spells.MassCureWounds)


@attr.dataclass
class ClericLifeLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(cleric_life_features.SupremeHealing())


class ClericLifeCustomStarterClassArgs(ClericCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=ClericSubclass.LIFE.value,
            skills=skills,
        )


class ClericLifeMulticlassBuilder(ClericMulticlassBuilder):

    def __init__(
        self,
        cleric_level_features: class_builder.BaseClassLevelFeatures,
        cleric_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            cleric_level_features=cleric_level_features,
            cleric_level=cleric_level,
            subclass=ClericSubclass.LIFE.value,
            replace_spells=replace_spells,
        )
