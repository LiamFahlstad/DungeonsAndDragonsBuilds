from typing import Optional

import attr

from engine.character.grants import Grants
from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.sorcerer_base import (
    SorcererCustomStarterClassArgs,
    SorcererMulticlassBuilder,
)
from character_content.features.subclass_features.sorcerer import (
    sorcerer_aberrant_features,
)
from rules.classes import SorcererSubclass
from rules.abilities import Skill
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class SorcererAberrantLevel3(class_builder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(sorcerer_aberrant_features.PsionicSpells())
        data.add_spell(Spells.ArmsOfHadar)
        data.add_spell(Spells.CalmEmotions)
        data.add_spell(Spells.DetectThoughts)
        data.add_spell(Spells.DissonantWhispers)
        data.add_spell(Spells.MindSliver)
        data.add_feature(sorcerer_aberrant_features.TelepathicSpeech())


@attr.dataclass
class SorcererAberrantLevel5(class_builder.SubclassLevel5):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.HungerOfHadar)
        data.add_spell(Spells.Sending)


@attr.dataclass
class SorcererAberrantLevel6(class_builder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            sorcerer_aberrant_features.PsionicSorcery(),
            extends=sorcerer_aberrant_features.PsionicSpells,
        )
        data.add_feature(sorcerer_aberrant_features.PsychicDefenses())


@attr.dataclass
class SorcererAberrantLevel7(class_builder.SubclassLevel7):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.EvardsBlackTentacles)
        data.add_spell(Spells.SummonAberration)


@attr.dataclass
class SorcererAberrantLevel9(class_builder.SubclassLevel9):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.RarysTelepathicBond)
        data.add_spell(Spells.Telekinesis)


@attr.dataclass
class SorcererAberrantLevel14(class_builder.SubclassLevel14):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(sorcerer_aberrant_features.RevelationInFlesh())


@attr.dataclass
class SorcererAberrantLevel18(class_builder.SubclassLevel18):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(sorcerer_aberrant_features.WarpingImplosion())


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
        sorcerer_level_features: class_builder.BaseClassLevelFeatures,
        sorcerer_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            sorcerer_level_features=sorcerer_level_features,
            sorcerer_level=sorcerer_level,
            subclass=SorcererSubclass.ABERRANT.value,
            replace_spells=replace_spells,
        )
