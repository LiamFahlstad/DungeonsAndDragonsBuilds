from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.warlock_base import (
    WarlockMulticlassBuilder,
    WarlockCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import WarlockSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.warlock import warlock_undead_features
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class WarlockUndeadLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(warlock_undead_features.UndeadSpells())
        data.add_feature(warlock_undead_features.FormOfDread())
        data.add_spell(Spells.Bane)
        data.add_spell(Spells.BlindnessDeafness)
        data.add_spell(Spells.PhantasmalForce)
        data.add_spell(Spells.RayOfSickness)


@attr.dataclass
class WarlockUndeadLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.SpeakWithDead)
        data.add_spell(Spells.SummonUndead)


@attr.dataclass
class WarlockUndeadLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(warlock_undead_features.GraveTouched())


@attr.dataclass
class WarlockUndeadLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.GreaterInvisibility)
        data.add_spell(Spells.PhantasmalKiller)


@attr.dataclass
class WarlockUndeadLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.AntilifeShell)
        data.add_spell(Spells.Cloudkill)


@attr.dataclass
class WarlockUndeadLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(warlock_undead_features.NecroticHusk())


@attr.dataclass
class WarlockUndeadLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            warlock_undead_features.SuperiorDread(),
            extends=warlock_undead_features.FormOfDread,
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
        warlock_level_features: class_builder.BaseClassLevelFeatures,
        warlock_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            warlock_level_features=warlock_level_features,
            warlock_level=warlock_level,
            subclass=WarlockSubclass.THE_UNDEAD.value,
            replace_spells=replace_spells,
        )
