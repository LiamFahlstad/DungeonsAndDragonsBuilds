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
    paladin_redemption_features,
)
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class PaladinRedemptionLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(paladin_redemption_features.RedemptionSpells())
        data.add_feature(paladin_redemption_features.EmissaryOfPeace())
        data.add_feature(paladin_redemption_features.RebukeTheViolent())
        data.add_spell(Spells.Sanctuary)
        data.add_spell(Spells.Sleep)


@attr.dataclass
class PaladinRedemptionLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.CalmEmotions)
        data.add_spell(Spells.HoldPerson)


@attr.dataclass
class PaladinRedemptionLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(paladin_redemption_features.AuraOfTheGuardian())


@attr.dataclass
class PaladinRedemptionLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Counterspell)
        data.add_spell(Spells.HypnoticPattern)


@attr.dataclass
class PaladinRedemptionLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.OtilukesResilientSphere)
        data.add_spell(Spells.Stoneskin)


@attr.dataclass
class PaladinRedemptionLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(paladin_redemption_features.ProtectiveSpirit())


@attr.dataclass
class PaladinRedemptionLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.HoldMonster)
        data.add_spell(Spells.WallOfForce)


@attr.dataclass
class PaladinRedemptionLevel18(class_builder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            paladin_redemption_features.AuraOfTheGuardianExpansion(),
            extends=paladin_redemption_features.AuraOfTheGuardian,
        )


@attr.dataclass
class PaladinRedemptionLevel20(class_builder.SubclassLevel20):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(paladin_redemption_features.EmissaryOfRedemption())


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
        paladin_level_features: class_builder.BaseClassLevelFeatures,
        paladin_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            paladin_level_features=paladin_level_features,
            paladin_level=paladin_level,
            subclass=PaladinSubclass2014.REDEMPTION.value,
            replace_spells=replace_spells,
        )
