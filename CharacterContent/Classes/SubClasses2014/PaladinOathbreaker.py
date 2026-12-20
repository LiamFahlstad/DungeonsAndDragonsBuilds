from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.PaladinBase import (
    PaladinMulticlassBuilder,
    PaladinCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import PaladinSubclass2014, Skill
from CharacterContent.Features.SubClassFeatures2014.Paladin import (
    PaladinOathbreakerFeatures,
)
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class PaladinOathbreakerLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(PaladinOathbreakerFeatures.OathbreakerSpells())
        data.add_feature(PaladinOathbreakerFeatures.ControlUndead())
        data.add_feature(PaladinOathbreakerFeatures.DreadfulAspect())
        data.add_spell(Spells.HellishRebuke)
        data.add_spell(Spells.InflictWounds)


@attr.dataclass
class PaladinOathbreakerLevel5(ClassBuilder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.CrownOfMadness)
        data.add_spell(Spells.Darkness)


@attr.dataclass
class PaladinOathbreakerLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(PaladinOathbreakerFeatures.AuraOfHate())


@attr.dataclass
class PaladinOathbreakerLevel9(ClassBuilder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.AnimateDead)
        data.add_spell(Spells.BestowCurse)


@attr.dataclass
class PaladinOathbreakerLevel13(ClassBuilder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Blight)
        data.add_spell(Spells.Confusion)


@attr.dataclass
class PaladinOathbreakerLevel15(ClassBuilder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(PaladinOathbreakerFeatures.SupernaturalResistance())


@attr.dataclass
class PaladinOathbreakerLevel17(ClassBuilder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Contagion)
        data.add_spell(Spells.DominatePerson)


@attr.dataclass
class PaladinOathbreakerLevel18(ClassBuilder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            PaladinOathbreakerFeatures.AuraOfHateExpansion(),
            extends=PaladinOathbreakerFeatures.AuraOfHate,
        )


@attr.dataclass
class PaladinOathbreakerLevel20(ClassBuilder.SubclassLevel20):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(PaladinOathbreakerFeatures.DreadLord())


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
        paladin_level_features: ClassBuilder.BaseClassLevelFeatures,
        paladin_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            paladin_level_features=paladin_level_features,
            paladin_level=paladin_level,
            subclass=PaladinSubclass2014.OATHBREAKER.value,
            replace_spells=replace_spells,
        )
