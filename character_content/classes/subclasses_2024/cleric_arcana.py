from typing import Annotated, Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.cleric_base import (
    ClericMulticlassBuilder,
    ClericCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import ClericSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.cleric import cleric_arcana_features
from character_content.features.class_features.cleric import cleric_features
from engine.character.character_sources import SpellSource
from character_content.spells import lists
from engine.spells.spell_list import SpellPick
from character_content.spells import spell_classes as Spells


@attr.dataclass
class ClericArcanaLevel3(class_builder.SubclassLevel3):
    skill: Skill
    cantrip_1: Annotated[SpellPick, lists.WIZARD[0]]
    cantrip_2: Annotated[SpellPick, lists.WIZARD[0]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DetectMagic)
        data.add_spell(Spells.MagicMissile)
        data.add_spell(Spells.MagicWeapon)
        data.add_spell(Spells.NystulsMagicAura)
        data.add_feature(
            cleric_arcana_features.ModifyMagic(),
            extends=cleric_features.ChannelDivinity,
        )
        data.add_feature(
            cleric_arcana_features.StudentOfArcana(
                self.skill, self.cantrip_1, self.cantrip_2
            )
        )
        data.add_cantrip(self.cantrip_1, source=SpellSource.CHOSEN)
        data.add_cantrip(self.cantrip_2, source=SpellSource.CHOSEN)


@attr.dataclass
class ClericArcanaLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Counterspell)
        data.add_spell(Spells.DispelMagic)


@attr.dataclass
class ClericArcanaLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(cleric_arcana_features.DispellingRecovery())


@attr.dataclass
class ClericArcanaLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ArcaneEye)
        data.add_spell(Spells.LeomundsSecretChest)


@attr.dataclass
class ClericArcanaLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.BigbysHand)
        data.add_spell(Spells.TeleportationCircle)


@attr.dataclass
class ClericArcanaLevel17(class_builder.SubclassLevel17):
    spell_6: Annotated[SpellPick, lists.WIZARD[6]]
    spell_7: Annotated[SpellPick, lists.WIZARD[7]]
    spell_8: Annotated[SpellPick, lists.WIZARD[8]]
    spell_9: Annotated[SpellPick, lists.WIZARD[9]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            cleric_arcana_features.MagicalMastery(
                [self.spell_6, self.spell_7, self.spell_8, self.spell_9]
            )
        )


class ClericArcanaCustomStarterClassArgs(ClericCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=ClericSubclass.ARCANA.value,
            skills=skills,
        )


class ClericArcanaMulticlassBuilder(ClericMulticlassBuilder):

    def __init__(
        self,
        cleric_level_features: class_builder.BaseClassLevelFeatures,
        cleric_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            cleric_level_features=cleric_level_features,
            cleric_level=cleric_level,
            subclass=ClericSubclass.ARCANA.value,
            replace_spells=replace_spells,
        )
