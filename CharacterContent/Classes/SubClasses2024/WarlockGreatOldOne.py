from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.WarlockBase import (
    WarlockMulticlassBuilder,
    WarlockCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import WarlockSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Warlock import (
    WarlockGreatOldOneFeatures,
)
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class WarlockGreatOldOneLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WarlockGreatOldOneFeatures.GreatOldOneSpells())
        data.add_feature(WarlockGreatOldOneFeatures.AwakenedMind())
        data.add_feature(WarlockGreatOldOneFeatures.PsychicSpells())
        data.add_spell(Spells.DetectThoughts)
        data.add_spell(Spells.DissonantWhispers)
        data.add_spell(Spells.PhantasmalForce)
        data.add_spell(Spells.TashasHideousLaughter)


@attr.dataclass
class WarlockGreatOldOneLevel5(ClassBuilder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Clairvoyance)
        data.add_spell(Spells.HungerOfHadar)


@attr.dataclass
class WarlockGreatOldOneLevel6(ClassBuilder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            WarlockGreatOldOneFeatures.ClairvoyantCombatant(),
            extends=WarlockGreatOldOneFeatures.AwakenedMind,
        )


@attr.dataclass
class WarlockGreatOldOneLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Confusion)
        data.add_spell(Spells.SummonAberration)


@attr.dataclass
class WarlockGreatOldOneLevel9(ClassBuilder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ModifyMemory)
        data.add_spell(Spells.Telekinesis)


@attr.dataclass
class WarlockGreatOldOneLevel10(ClassBuilder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WarlockGreatOldOneFeatures.EldritchHex())
        data.add_feature(WarlockGreatOldOneFeatures.ThoughtShield())


@attr.dataclass
class WarlockGreatOldOneLevel14(ClassBuilder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WarlockGreatOldOneFeatures.CreateThrall())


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
        warlock_level_features: ClassBuilder.BaseClassLevelFeatures,
        warlock_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            warlock_level_features=warlock_level_features,
            warlock_level=warlock_level,
            subclass=WarlockSubclass.THE_GREAT_OLD_ONE.value,
            replace_spells=replace_spells,
        )
