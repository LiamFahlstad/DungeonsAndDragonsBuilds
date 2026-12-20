from typing import Annotated, Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.ClericBase import (
    ClericMulticlassBuilder,
    ClericCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import ClericSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Cleric import ClericArcanaFeatures
from CharacterContent.Features.ClassFeatures.Cleric import ClericFeatures
from model.character_sources import SpellSource
from CharacterContent.Spells import Lists
from model.content.spell_list import SpellPick
from CharacterContent.Spells import SpellClasses as Spells


@attr.dataclass
class ClericArcanaLevel3(ClassBuilder.SubclassLevel3):
    skill: Skill
    cantrip_1: Annotated[SpellPick, Lists.WIZARD[0]]
    cantrip_2: Annotated[SpellPick, Lists.WIZARD[0]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DetectMagic)
        data.add_spell(Spells.MagicMissile)
        data.add_spell(Spells.MagicWeapon)
        data.add_spell(Spells.NystulsMagicAura)
        data.add_feature(
            ClericArcanaFeatures.ModifyMagic(), extends=ClericFeatures.ChannelDivinity
        )
        data.add_feature(
            ClericArcanaFeatures.StudentOfArcana(
                self.skill, self.cantrip_1, self.cantrip_2
            )
        )
        data.add_cantrip(self.cantrip_1, source=SpellSource.CHOSEN)
        data.add_cantrip(self.cantrip_2, source=SpellSource.CHOSEN)


@attr.dataclass
class ClericArcanaLevel5(ClassBuilder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Counterspell)
        data.add_spell(Spells.DispelMagic)


@attr.dataclass
class ClericArcanaLevel6(ClassBuilder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ClericArcanaFeatures.DispellingRecovery())


@attr.dataclass
class ClericArcanaLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ArcaneEye)
        data.add_spell(Spells.LeomundsSecretChest)


@attr.dataclass
class ClericArcanaLevel9(ClassBuilder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.BigbysHand)
        data.add_spell(Spells.TeleportationCircle)


@attr.dataclass
class ClericArcanaLevel17(ClassBuilder.SubclassLevel17):
    spell_6: Annotated[SpellPick, Lists.WIZARD[6]]
    spell_7: Annotated[SpellPick, Lists.WIZARD[7]]
    spell_8: Annotated[SpellPick, Lists.WIZARD[8]]
    spell_9: Annotated[SpellPick, Lists.WIZARD[9]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ClericArcanaFeatures.MagicalMastery(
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
        cleric_level_features: ClassBuilder.BaseClassLevelFeatures,
        cleric_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            cleric_level_features=cleric_level_features,
            cleric_level=cleric_level,
            subclass=ClericSubclass.ARCANA.value,
            replace_spells=replace_spells,
        )
