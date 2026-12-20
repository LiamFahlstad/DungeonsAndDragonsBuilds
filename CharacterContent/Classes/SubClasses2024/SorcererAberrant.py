from typing import Optional

import attr

from model.grants import Grants
from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.SorcererBase import (
    SorcererCustomStarterClassArgs,
    SorcererMulticlassBuilder,
)
from CharacterContent.Features.SubClassFeatures.Sorcerer import SorcererAberrantFeatures
from core.definitions import SorcererSubclass, Skill
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class SorcererAberrantLevel3(ClassBuilder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SorcererAberrantFeatures.PsionicSpells())
        data.add_spell(Spells.ArmsOfHadar)
        data.add_spell(Spells.CalmEmotions)
        data.add_spell(Spells.DetectThoughts)
        data.add_spell(Spells.DissonantWhispers)
        data.add_spell(Spells.MindSliver)
        data.add_feature(SorcererAberrantFeatures.TelepathicSpeech())


@attr.dataclass
class SorcererAberrantLevel5(ClassBuilder.SubclassLevel5):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.HungerOfHadar)
        data.add_spell(Spells.Sending)


@attr.dataclass
class SorcererAberrantLevel6(ClassBuilder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            SorcererAberrantFeatures.PsionicSorcery(),
            extends=SorcererAberrantFeatures.PsionicSpells,
        )
        data.add_feature(SorcererAberrantFeatures.PsychicDefenses())


@attr.dataclass
class SorcererAberrantLevel7(ClassBuilder.SubclassLevel7):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.EvardsBlackTentacles)
        data.add_spell(Spells.SummonAberration)


@attr.dataclass
class SorcererAberrantLevel9(ClassBuilder.SubclassLevel9):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.RarysTelepathicBond)
        data.add_spell(Spells.Telekinesis)


@attr.dataclass
class SorcererAberrantLevel14(ClassBuilder.SubclassLevel14):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SorcererAberrantFeatures.RevelationInFlesh())


@attr.dataclass
class SorcererAberrantLevel18(ClassBuilder.SubclassLevel18):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SorcererAberrantFeatures.WarpingImplosion())


class SorcererAberrantCustomStarterClassArgs(SorcererCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=SorcererSubclass.ABERRANT.value,
            skills=skills,
        )


class SorcererAberrantMulticlassBuilder(SorcererMulticlassBuilder):

    def __init__(
        self,
        sorcerer_level_features: ClassBuilder.BaseClassLevelFeatures,
        sorcerer_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            sorcerer_level_features=sorcerer_level_features,
            sorcerer_level=sorcerer_level,
            subclass=SorcererSubclass.ABERRANT.value,
            replace_spells=replace_spells,
        )
