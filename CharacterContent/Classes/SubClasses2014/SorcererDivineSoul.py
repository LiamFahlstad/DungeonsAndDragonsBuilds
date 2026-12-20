from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.SorcererBase import (
    SorcererMulticlassBuilder,
    SorcererCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import SorcererSubclass2014, Skill
from CharacterContent.Features.SubClassFeatures2014.Sorcerer import (
    SorcererDivineSoulFeatures,
)
from CharacterContent.Features.ClassFeatures.Sorcerer import SorcererFeatures
from model.content.spell_list import SpellPick


@attr.dataclass
class SorcererDivineSoulLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            SorcererDivineSoulFeatures.DivineMagic(),
            extends=SorcererFeatures.Spellcasting,
        )
        data.add_feature(SorcererDivineSoulFeatures.FavoredByTheGods())


@attr.dataclass
class SorcererDivineSoulLevel6(ClassBuilder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SorcererDivineSoulFeatures.EmpoweredHealing())


@attr.dataclass
class SorcererDivineSoulLevel14(ClassBuilder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SorcererDivineSoulFeatures.AngelicForm())


@attr.dataclass
class SorcererDivineSoulLevel18(ClassBuilder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SorcererDivineSoulFeatures.UnearthlyRecovery())


class SorcererDivineSoulCustomStarterClassArgs(SorcererCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=SorcererSubclass2014.DIVINE_SOUL.value,
            skills=skills,
        )


class SorcererDivineSoulMulticlassBuilder(SorcererMulticlassBuilder):

    def __init__(
        self,
        sorcerer_level_features: ClassBuilder.BaseClassLevelFeatures,
        sorcerer_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            sorcerer_level_features=sorcerer_level_features,
            sorcerer_level=sorcerer_level,
            subclass=SorcererSubclass2014.DIVINE_SOUL.value,
            replace_spells=replace_spells,
        )
