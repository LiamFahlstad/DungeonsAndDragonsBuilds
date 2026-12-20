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
    artificer_alchemist_features,
)
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class ArtificerAlchemistLevel3(class_builder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(artificer_alchemist_features.ToolsOfTheTrade())
        data.add_feature(artificer_alchemist_features.Spells())
        data.add_feature(artificer_alchemist_features.ExperimentalElixir())
        data.add_spell(Spells.HealingWord)
        data.add_spell(Spells.RayOfSickness)


@attr.dataclass
class ArtificerAlchemistLevel5(class_builder.SubclassLevel5):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(artificer_alchemist_features.AlchemicalSavant())
        data.add_spell(Spells.FlamingSphere)
        data.add_spell(Spells.MelfsAcidArrow)


@attr.dataclass
class ArtificerAlchemistLevel9(class_builder.SubclassLevel9):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(artificer_alchemist_features.RestorativeReagents())
        data.add_spell(Spells.GaseousForm)
        data.add_spell(Spells.MassHealingWord)


@attr.dataclass
class ArtificerAlchemistLevel13(class_builder.SubclassLevel13):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DeathWard)
        data.add_spell(Spells.VitriolicSphere)


@attr.dataclass
class ArtificerAlchemistLevel15(class_builder.SubclassLevel15):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(artificer_alchemist_features.ChemicalMastery())


@attr.dataclass
class ArtificerAlchemistLevel17(class_builder.SubclassLevel17):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Cloudkill)
        data.add_spell(Spells.RaiseDead)


class ArtificerAlchemistCustomStarterClassArgs(ArtificerCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=ArtificerSubclass.ALCHEMIST.value,
            skills=skills,
        )


class ArtificerAlchemistMulticlassBuilder(ArtificerMulticlassBuilder):

    def __init__(
        self,
        artificer_level_features: class_builder.BaseClassLevelFeatures,
        artificer_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            artificer_level_features=artificer_level_features,
            artificer_level=artificer_level,
            subclass=ArtificerSubclass.ALCHEMIST.value,
            replace_spells=replace_spells,
        )
