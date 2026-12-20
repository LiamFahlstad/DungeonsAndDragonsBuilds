from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.WarlockBase import (
    WarlockMulticlassBuilder,
    WarlockCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import WarlockSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Warlock import WarlockUndeadFeatures
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class WarlockUndeadLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WarlockUndeadFeatures.UndeadSpells())
        data.add_feature(WarlockUndeadFeatures.FormOfDread())
        data.add_spell(Spells.Bane)
        data.add_spell(Spells.BlindnessDeafness)
        data.add_spell(Spells.PhantasmalForce)
        data.add_spell(Spells.RayOfSickness)


@attr.dataclass
class WarlockUndeadLevel5(ClassBuilder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.SpeakWithDead)
        data.add_spell(Spells.SummonUndead)


@attr.dataclass
class WarlockUndeadLevel6(ClassBuilder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WarlockUndeadFeatures.GraveTouched())


@attr.dataclass
class WarlockUndeadLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.GreaterInvisibility)
        data.add_spell(Spells.PhantasmalKiller)


@attr.dataclass
class WarlockUndeadLevel9(ClassBuilder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.AntilifeShell)
        data.add_spell(Spells.Cloudkill)


@attr.dataclass
class WarlockUndeadLevel10(ClassBuilder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WarlockUndeadFeatures.NecroticHusk())


@attr.dataclass
class WarlockUndeadLevel14(ClassBuilder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            WarlockUndeadFeatures.SuperiorDread(),
            extends=WarlockUndeadFeatures.FormOfDread,
        )


class WarlockUndeadCustomStarterClassArgs(WarlockCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=WarlockSubclass.THE_UNDEAD.value,
            skills=skills,
        )


class WarlockUndeadMulticlassBuilder(WarlockMulticlassBuilder):

    def __init__(
        self,
        warlock_level_features: ClassBuilder.BaseClassLevelFeatures,
        warlock_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            warlock_level_features=warlock_level_features,
            warlock_level=warlock_level,
            subclass=WarlockSubclass.THE_UNDEAD.value,
            replace_spells=replace_spells,
        )
