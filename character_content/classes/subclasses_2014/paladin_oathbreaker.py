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
    paladin_oathbreaker_features,
)
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class PaladinOathbreakerLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(paladin_oathbreaker_features.OathbreakerSpells())
        data.add_feature(paladin_oathbreaker_features.ControlUndead())
        data.add_feature(paladin_oathbreaker_features.DreadfulAspect())
        data.add_spell(Spells.HellishRebuke)
        data.add_spell(Spells.InflictWounds)


@attr.dataclass
class PaladinOathbreakerLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.CrownOfMadness)
        data.add_spell(Spells.Darkness)


@attr.dataclass
class PaladinOathbreakerLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(paladin_oathbreaker_features.AuraOfHate())


@attr.dataclass
class PaladinOathbreakerLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.AnimateDead)
        data.add_spell(Spells.BestowCurse)


@attr.dataclass
class PaladinOathbreakerLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Blight)
        data.add_spell(Spells.Confusion)


@attr.dataclass
class PaladinOathbreakerLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(paladin_oathbreaker_features.SupernaturalResistance())


@attr.dataclass
class PaladinOathbreakerLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Contagion)
        data.add_spell(Spells.DominatePerson)


@attr.dataclass
class PaladinOathbreakerLevel18(class_builder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            paladin_oathbreaker_features.AuraOfHateExpansion(),
            extends=paladin_oathbreaker_features.AuraOfHate,
        )


@attr.dataclass
class PaladinOathbreakerLevel20(class_builder.SubclassLevel20):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(paladin_oathbreaker_features.DreadLord())


class PaladinOathbreakerCustomStarterClassArgs(PaladinCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=PaladinSubclass2014.OATHBREAKER.value,
            skills=skills,
        )


class PaladinOathbreakerMulticlassBuilder(PaladinMulticlassBuilder):

    def __init__(
        self,
        paladin_level_features: class_builder.BaseClassLevelFeatures,
        paladin_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            paladin_level_features=paladin_level_features,
            paladin_level=paladin_level,
            subclass=PaladinSubclass2014.OATHBREAKER.value,
            replace_spells=replace_spells,
        )
