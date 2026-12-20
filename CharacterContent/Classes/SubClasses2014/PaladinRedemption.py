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
    PaladinRedemptionFeatures,
)
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class PaladinRedemptionLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(PaladinRedemptionFeatures.RedemptionSpells())
        data.add_feature(PaladinRedemptionFeatures.EmissaryOfPeace())
        data.add_feature(PaladinRedemptionFeatures.RebukeTheViolent())
        data.add_spell(Spells.Sanctuary)
        data.add_spell(Spells.Sleep)


@attr.dataclass
class PaladinRedemptionLevel5(ClassBuilder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.CalmEmotions)
        data.add_spell(Spells.HoldPerson)


@attr.dataclass
class PaladinRedemptionLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(PaladinRedemptionFeatures.AuraOfTheGuardian())


@attr.dataclass
class PaladinRedemptionLevel9(ClassBuilder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Counterspell)
        data.add_spell(Spells.HypnoticPattern)


@attr.dataclass
class PaladinRedemptionLevel13(ClassBuilder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.OtilukesResilientSphere)
        data.add_spell(Spells.Stoneskin)


@attr.dataclass
class PaladinRedemptionLevel15(ClassBuilder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(PaladinRedemptionFeatures.ProtectiveSpirit())


@attr.dataclass
class PaladinRedemptionLevel17(ClassBuilder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.HoldMonster)
        data.add_spell(Spells.WallOfForce)


@attr.dataclass
class PaladinRedemptionLevel18(ClassBuilder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            PaladinRedemptionFeatures.AuraOfTheGuardianExpansion(),
            extends=PaladinRedemptionFeatures.AuraOfTheGuardian,
        )


@attr.dataclass
class PaladinRedemptionLevel20(ClassBuilder.SubclassLevel20):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(PaladinRedemptionFeatures.EmissaryOfRedemption())


class PaladinRedemptionCustomStarterClassArgs(PaladinCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=PaladinSubclass2014.REDEMPTION.value,
            skills=skills,
        )


class PaladinRedemptionMulticlassBuilder(PaladinMulticlassBuilder):

    def __init__(
        self,
        paladin_level_features: ClassBuilder.BaseClassLevelFeatures,
        paladin_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            paladin_level_features=paladin_level_features,
            paladin_level=paladin_level,
            subclass=PaladinSubclass2014.REDEMPTION.value,
            replace_spells=replace_spells,
        )
