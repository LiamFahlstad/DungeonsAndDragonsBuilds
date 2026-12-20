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
from character_content.features.subclass_features.cleric import cleric_shadow_features
from character_content.features.class_features.cleric import cleric_features
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class ClericShadowLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.CrownOfMadness)
        data.add_spell(Spells.DissonantWhispers)
        data.add_spell(Spells.MindSpike)
        data.add_spell(Spells.ShadowWordPain)
        data.add_feature(cleric_shadow_features.ShadowDomainSpells())
        data.add_feature(
            cleric_shadow_features.Shadowform(),
            extends=cleric_features.ChannelDivinity,
        )
        data.add_feature(cleric_shadow_features.DevouringPlague())


@attr.dataclass
class ClericShadowLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.SummonUndead)
        data.add_spell(Spells.VampiricTouch)


@attr.dataclass
class ClericShadowLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(cleric_shadow_features.Dispersion())


@attr.dataclass
class ClericShadowLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.EvardsBlackTentacles)
        data.add_spell(Spells.PsychicHorror)


@attr.dataclass
class ClericShadowLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DominatePerson)
        data.add_spell(Spells.VoidEruption)


@attr.dataclass
class ClericShadowLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        # Shadowform is a Channel Divinity extension, which a type parent
        # can't match, so its upgrade is granted on its own.
        data.add_feature(cleric_shadow_features.VampiricEmbrace())


class ClericShadowCustomStarterClassArgs(ClericCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=ClericSubclass.SHADOW.value,
            skills=skills,
        )


class ClericShadowMulticlassBuilder(ClericMulticlassBuilder):

    def __init__(
        self,
        cleric_level_features: class_builder.BaseClassLevelFeatures,
        cleric_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            cleric_level_features=cleric_level_features,
            cleric_level=cleric_level,
            subclass=ClericSubclass.SHADOW.value,
            replace_spells=replace_spells,
        )
