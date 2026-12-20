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
from character_content.features.subclass_features.warlock import (
    warlock_great_old_one_features,
)
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class WarlockGreatOldOneLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(warlock_great_old_one_features.GreatOldOneSpells())
        data.add_feature(warlock_great_old_one_features.AwakenedMind())
        data.add_feature(warlock_great_old_one_features.PsychicSpells())
        data.add_spell(Spells.DetectThoughts)
        data.add_spell(Spells.DissonantWhispers)
        data.add_spell(Spells.PhantasmalForce)
        data.add_spell(Spells.TashasHideousLaughter)


@attr.dataclass
class WarlockGreatOldOneLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Clairvoyance)
        data.add_spell(Spells.HungerOfHadar)


@attr.dataclass
class WarlockGreatOldOneLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            warlock_great_old_one_features.ClairvoyantCombatant(),
            extends=warlock_great_old_one_features.AwakenedMind,
        )


@attr.dataclass
class WarlockGreatOldOneLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Confusion)
        data.add_spell(Spells.SummonAberration)


@attr.dataclass
class WarlockGreatOldOneLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ModifyMemory)
        data.add_spell(Spells.Telekinesis)


@attr.dataclass
class WarlockGreatOldOneLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(warlock_great_old_one_features.EldritchHex())
        data.add_feature(warlock_great_old_one_features.ThoughtShield())


@attr.dataclass
class WarlockGreatOldOneLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(warlock_great_old_one_features.CreateThrall())


class WarlockGreatOldOneCustomStarterClassArgs(WarlockCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=WarlockSubclass.THE_GREAT_OLD_ONE.value,
            skills=skills,
        )


class WarlockGreatOldOneMulticlassBuilder(WarlockMulticlassBuilder):

    def __init__(
        self,
        warlock_level_features: class_builder.BaseClassLevelFeatures,
        warlock_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            warlock_level_features=warlock_level_features,
            warlock_level=warlock_level,
            subclass=WarlockSubclass.THE_GREAT_OLD_ONE.value,
            replace_spells=replace_spells,
        )
