from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.PaladinBase import (
    PaladinMulticlassBuilder,
    PaladinCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import PaladinSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Paladin import PaladinGeniesFeatures
from CharacterContent.Features.ClassFeatures.Paladin import PaladinFeatures
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class PaladinGeniesLevel3(ClassBuilder.SubclassLevel3):
    # Genie's Splendor: Acrobatics, Intimidation, Performance, or Persuasion.
    skill: Skill

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            PaladinGeniesFeatures.ElementalSmite(),
            extends=PaladinFeatures.ChannelDivinity,
        )
        data.add_feature(PaladinGeniesFeatures.GeniesSplendor(self.skill))
        data.add_spell(Spells.ChromaticOrb)
        data.add_spell(Spells.Elementalism)
        data.add_spell(Spells.ThunderousSmite)


@attr.dataclass
class PaladinGeniesLevel5(ClassBuilder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.MirrorImage)
        data.add_spell(Spells.PhantasmalForce)


@attr.dataclass
class PaladinGeniesLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            PaladinGeniesFeatures.AuraOfElementalShielding(),
            extends=PaladinFeatures.AuraOfProtection,
        )


@attr.dataclass
class PaladinGeniesLevel9(ClassBuilder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Fly)
        data.add_spell(Spells.GaseousForm)


@attr.dataclass
class PaladinGeniesLevel13(ClassBuilder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ConjureMinorElementals)
        data.add_spell(Spells.SummonElemental)


@attr.dataclass
class PaladinGeniesLevel15(ClassBuilder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(PaladinGeniesFeatures.ElementalRebuke())


@attr.dataclass
class PaladinGeniesLevel17(ClassBuilder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.BanishingSmite)
        data.add_spell(Spells.ContactOtherPlane)


@attr.dataclass
class PaladinGeniesLevel20(ClassBuilder.SubclassLevel20):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(PaladinGeniesFeatures.NobleScion())


class PaladinGeniesCustomStarterClassArgs(PaladinCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=PaladinSubclass.OATH_OF_GENIES.value,
            skills=skills,
        )


class PaladinGeniesMulticlassBuilder(PaladinMulticlassBuilder):

    def __init__(
        self,
        paladin_level_features: ClassBuilder.BaseClassLevelFeatures,
        paladin_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            paladin_level_features=paladin_level_features,
            paladin_level=paladin_level,
            subclass=PaladinSubclass.OATH_OF_GENIES.value,
            replace_spells=replace_spells,
        )
