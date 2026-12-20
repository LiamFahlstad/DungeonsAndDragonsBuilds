from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.ArtificerBase import (
    ArtificerMulticlassBuilder,
    ArtificerCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import ArtificerSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Artificer import (
    ArtificerReanimatorFeatures,
)
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class ArtificerReanimatorLevel3(ClassBuilder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ArtificerReanimatorFeatures.ReanimatorSpells())
        data.add_feature(ArtificerReanimatorFeatures.ReanimatorSkillSet())
        data.add_feature(ArtificerReanimatorFeatures.ReanimatedCompanion())
        data.add_cantrip(Spells.SpareTheDying)
        data.add_spell(Spells.FalseLife)
        data.add_spell(Spells.WitchBolt)


@attr.dataclass
class ArtificerReanimatorLevel5(ClassBuilder.SubclassLevel5):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ArtificerReanimatorFeatures.StrangeModifications(),
            extends=ArtificerReanimatorFeatures.ReanimatedCompanion,
        )
        data.add_spell(Spells.BlindnessDeafness)
        data.add_spell(Spells.EnhanceAbility)


@attr.dataclass
class ArtificerReanimatorLevel9(ClassBuilder.SubclassLevel9):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ArtificerReanimatorFeatures.ImprovedReanimation(),
            extends=ArtificerReanimatorFeatures.ReanimatedCompanion,
        )
        data.add_feature(
            ArtificerReanimatorFeatures.MacabreModifications(),
            extends=ArtificerReanimatorFeatures.ReanimatedCompanion,
        )
        data.add_spell(Spells.AnimateDead)
        data.add_spell(Spells.LightningBolt)


@attr.dataclass
class ArtificerReanimatorLevel13(ClassBuilder.SubclassLevel13):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Blight)
        data.add_spell(Spells.DeathWard)


@attr.dataclass
class ArtificerReanimatorLevel15(ClassBuilder.SubclassLevel15):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ArtificerReanimatorFeatures.RefinedReanimation())


@attr.dataclass
class ArtificerReanimatorLevel17(ClassBuilder.SubclassLevel17):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.AntilifeShell)
        data.add_spell(Spells.RaiseDead)


class ArtificerReanimatorCustomStarterClassArgs(ArtificerCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=ArtificerSubclass.REANIMATOR.value,
            skills=skills,
        )


class ArtificerReanimatorMulticlassBuilder(ArtificerMulticlassBuilder):

    def __init__(
        self,
        artificer_level_features: ClassBuilder.BaseClassLevelFeatures,
        artificer_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            artificer_level_features=artificer_level_features,
            artificer_level=artificer_level,
            subclass=ArtificerSubclass.REANIMATOR.value,
            replace_spells=replace_spells,
        )
