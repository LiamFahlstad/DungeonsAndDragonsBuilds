from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.paladin_base import (
    PaladinMulticlassBuilder,
    PaladinCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import PaladinSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.paladin import paladin_genies_features
from character_content.features.class_features.paladin import paladin_features
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class PaladinGeniesLevel3(class_builder.SubclassLevel3):
    # Genie's Splendor: Acrobatics, Intimidation, Performance, or Persuasion.
    skill: Skill

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            paladin_genies_features.ElementalSmite(),
            extends=paladin_features.ChannelDivinity,
        )
        data.add_feature(paladin_genies_features.GeniesSplendor(self.skill))
        data.add_spell(Spells.ChromaticOrb)
        data.add_spell(Spells.Elementalism)
        data.add_spell(Spells.ThunderousSmite)


@attr.dataclass
class PaladinGeniesLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.MirrorImage)
        data.add_spell(Spells.PhantasmalForce)


@attr.dataclass
class PaladinGeniesLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            paladin_genies_features.AuraOfElementalShielding(),
            extends=paladin_features.AuraOfProtection,
        )


@attr.dataclass
class PaladinGeniesLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Fly)
        data.add_spell(Spells.GaseousForm)


@attr.dataclass
class PaladinGeniesLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ConjureMinorElementals)
        data.add_spell(Spells.SummonElemental)


@attr.dataclass
class PaladinGeniesLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(paladin_genies_features.ElementalRebuke())


@attr.dataclass
class PaladinGeniesLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.BanishingSmite)
        data.add_spell(Spells.ContactOtherPlane)


@attr.dataclass
class PaladinGeniesLevel20(class_builder.SubclassLevel20):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(paladin_genies_features.NobleScion())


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
        paladin_level_features: class_builder.BaseClassLevelFeatures,
        paladin_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            paladin_level_features=paladin_level_features,
            paladin_level=paladin_level,
            subclass=PaladinSubclass.OATH_OF_GENIES.value,
            replace_spells=replace_spells,
        )
