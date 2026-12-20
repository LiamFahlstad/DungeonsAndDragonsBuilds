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
    PaladinConquestFeatures,
)
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class PaladinConquestLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(PaladinConquestFeatures.ConquestSpells())
        data.add_feature(PaladinConquestFeatures.ConqueringPresence())
        data.add_feature(PaladinConquestFeatures.GuidedStrike())
        data.add_spell(Spells.ArmorOfAgathys)
        data.add_spell(Spells.Command)


@attr.dataclass
class PaladinConquestLevel5(ClassBuilder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.HoldPerson)
        data.add_spell(Spells.SpiritualWeapon)


@attr.dataclass
class PaladinConquestLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(PaladinConquestFeatures.AuraOfConquest())


@attr.dataclass
class PaladinConquestLevel9(ClassBuilder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.BestowCurse)
        data.add_spell(Spells.Fear)


@attr.dataclass
class PaladinConquestLevel13(ClassBuilder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DominateBeast)
        data.add_spell(Spells.Stoneskin)


@attr.dataclass
class PaladinConquestLevel15(ClassBuilder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(PaladinConquestFeatures.ScornfulRebuke())


@attr.dataclass
class PaladinConquestLevel17(ClassBuilder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Cloudkill)
        data.add_spell(Spells.DominatePerson)


@attr.dataclass
class PaladinConquestLevel18(ClassBuilder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            PaladinConquestFeatures.AuraOfConquestExpansion(),
            extends=PaladinConquestFeatures.AuraOfConquest,
        )


@attr.dataclass
class PaladinConquestLevel20(ClassBuilder.SubclassLevel20):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(PaladinConquestFeatures.InvincibleConqueror())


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
        paladin_level_features: ClassBuilder.BaseClassLevelFeatures,
        paladin_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            paladin_level_features=paladin_level_features,
            paladin_level=paladin_level,
            subclass=PaladinSubclass2014.CONQUEST.value,
            replace_spells=replace_spells,
        )
