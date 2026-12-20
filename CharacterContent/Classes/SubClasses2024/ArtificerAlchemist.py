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
    ArtificerAlchemistFeatures,
)
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class ArtificerAlchemistLevel3(ClassBuilder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ArtificerAlchemistFeatures.ToolsOfTheTrade())
        data.add_feature(ArtificerAlchemistFeatures.Spells())
        data.add_feature(ArtificerAlchemistFeatures.ExperimentalElixir())
        data.add_spell(Spells.HealingWord)
        data.add_spell(Spells.RayOfSickness)


@attr.dataclass
class ArtificerAlchemistLevel5(ClassBuilder.SubclassLevel5):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ArtificerAlchemistFeatures.AlchemicalSavant())
        data.add_spell(Spells.FlamingSphere)
        data.add_spell(Spells.MelfsAcidArrow)


@attr.dataclass
class ArtificerAlchemistLevel9(ClassBuilder.SubclassLevel9):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ArtificerAlchemistFeatures.RestorativeReagents())
        data.add_spell(Spells.GaseousForm)
        data.add_spell(Spells.MassHealingWord)


@attr.dataclass
class ArtificerAlchemistLevel13(ClassBuilder.SubclassLevel13):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DeathWard)
        data.add_spell(Spells.VitriolicSphere)


@attr.dataclass
class ArtificerAlchemistLevel15(ClassBuilder.SubclassLevel15):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ArtificerAlchemistFeatures.ChemicalMastery())


@attr.dataclass
class ArtificerAlchemistLevel17(ClassBuilder.SubclassLevel17):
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
        artificer_level_features: ClassBuilder.BaseClassLevelFeatures,
        artificer_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            artificer_level_features=artificer_level_features,
            artificer_level=artificer_level,
            subclass=ArtificerSubclass.ALCHEMIST.value,
            replace_spells=replace_spells,
        )
