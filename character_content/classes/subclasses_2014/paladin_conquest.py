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
    paladin_conquest_features,
)
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class PaladinConquestLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(paladin_conquest_features.ConquestSpells())
        data.add_feature(paladin_conquest_features.ConqueringPresence())
        data.add_feature(paladin_conquest_features.GuidedStrike())
        data.add_spell(Spells.ArmorOfAgathys)
        data.add_spell(Spells.Command)


@attr.dataclass
class PaladinConquestLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.HoldPerson)
        data.add_spell(Spells.SpiritualWeapon)


@attr.dataclass
class PaladinConquestLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(paladin_conquest_features.AuraOfConquest())


@attr.dataclass
class PaladinConquestLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.BestowCurse)
        data.add_spell(Spells.Fear)


@attr.dataclass
class PaladinConquestLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DominateBeast)
        data.add_spell(Spells.Stoneskin)


@attr.dataclass
class PaladinConquestLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(paladin_conquest_features.ScornfulRebuke())


@attr.dataclass
class PaladinConquestLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Cloudkill)
        data.add_spell(Spells.DominatePerson)


@attr.dataclass
class PaladinConquestLevel18(class_builder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            paladin_conquest_features.AuraOfConquestExpansion(),
            extends=paladin_conquest_features.AuraOfConquest,
        )


@attr.dataclass
class PaladinConquestLevel20(class_builder.SubclassLevel20):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(paladin_conquest_features.InvincibleConqueror())


class PaladinConquestCustomStarterClassArgs(PaladinCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=PaladinSubclass2014.CONQUEST.value,
            skills=skills,
        )


class PaladinConquestMulticlassBuilder(PaladinMulticlassBuilder):

    def __init__(
        self,
        paladin_level_features: class_builder.BaseClassLevelFeatures,
        paladin_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            paladin_level_features=paladin_level_features,
            paladin_level=paladin_level,
            subclass=PaladinSubclass2014.CONQUEST.value,
            replace_spells=replace_spells,
        )
