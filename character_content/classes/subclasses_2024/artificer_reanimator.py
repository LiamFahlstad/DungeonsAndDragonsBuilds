from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.artificer_base import (
    ArtificerMulticlassBuilder,
    ArtificerCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import ArtificerSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.artificer import (
    artificer_reanimator_features,
)
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class ArtificerReanimatorLevel3(class_builder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(artificer_reanimator_features.ReanimatorSpells())
        data.add_feature(artificer_reanimator_features.ReanimatorSkillSet())
        data.add_feature(artificer_reanimator_features.ReanimatedCompanion())
        data.add_cantrip(Spells.SpareTheDying)
        data.add_spell(Spells.FalseLife)
        data.add_spell(Spells.WitchBolt)


@attr.dataclass
class ArtificerReanimatorLevel5(class_builder.SubclassLevel5):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            artificer_reanimator_features.StrangeModifications(),
            extends=artificer_reanimator_features.ReanimatedCompanion,
        )
        data.add_spell(Spells.BlindnessDeafness)
        data.add_spell(Spells.EnhanceAbility)


@attr.dataclass
class ArtificerReanimatorLevel9(class_builder.SubclassLevel9):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            artificer_reanimator_features.ImprovedReanimation(),
            extends=artificer_reanimator_features.ReanimatedCompanion,
        )
        data.add_feature(
            artificer_reanimator_features.MacabreModifications(),
            extends=artificer_reanimator_features.ReanimatedCompanion,
        )
        data.add_spell(Spells.AnimateDead)
        data.add_spell(Spells.LightningBolt)


@attr.dataclass
class ArtificerReanimatorLevel13(class_builder.SubclassLevel13):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Blight)
        data.add_spell(Spells.DeathWard)


@attr.dataclass
class ArtificerReanimatorLevel15(class_builder.SubclassLevel15):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(artificer_reanimator_features.RefinedReanimation())


@attr.dataclass
class ArtificerReanimatorLevel17(class_builder.SubclassLevel17):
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
        artificer_level_features: class_builder.BaseClassLevelFeatures,
        artificer_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            artificer_level_features=artificer_level_features,
            artificer_level=artificer_level,
            subclass=ArtificerSubclass.REANIMATOR.value,
            replace_spells=replace_spells,
        )
