from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.paladin_base import (
    PaladinMulticlassBuilder,
    PaladinCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import PaladinSubclass2014
from rules.abilities import Skill
from character_content.features.subclass_features_2014.paladin import (
    paladin_crown_features,
)
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class PaladinCrownLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(paladin_crown_features.CrownSpells())
        data.add_feature(paladin_crown_features.ChampionChallenge())
        data.add_feature(paladin_crown_features.TurnTheTide())
        data.add_spell(Spells.Command)
        data.add_spell(Spells.CompelledDuel)


@attr.dataclass
class PaladinCrownLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.WardingBond)
        data.add_spell(Spells.ZoneOfTruth)


@attr.dataclass
class PaladinCrownLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(paladin_crown_features.DivineAllegiance())


@attr.dataclass
class PaladinCrownLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.AuraOfVitality)
        data.add_spell(Spells.SpiritGuardians)


@attr.dataclass
class PaladinCrownLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Banishment)
        data.add_spell(Spells.GuardianOfFaith)


@attr.dataclass
class PaladinCrownLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(paladin_crown_features.UnyieldingSaint())


@attr.dataclass
class PaladinCrownLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.CircleOfPower)
        data.add_spell(Spells.Geas)


@attr.dataclass
class PaladinCrownLevel20(class_builder.SubclassLevel20):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(paladin_crown_features.ExaltedChampion())


class PaladinCrownCustomStarterClassArgs(PaladinCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=PaladinSubclass2014.CROWN.value,
            skills=skills,
        )


class PaladinCrownMulticlassBuilder(PaladinMulticlassBuilder):

    def __init__(
        self,
        paladin_level_features: class_builder.BaseClassLevelFeatures,
        paladin_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            paladin_level_features=paladin_level_features,
            paladin_level=paladin_level,
            subclass=PaladinSubclass2014.CROWN.value,
            replace_spells=replace_spells,
        )
