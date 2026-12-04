from typing import Annotated, Optional, TypeAlias

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.WizardBase import (
    WizardMulticlassBuilder,
    WizardCustomStarterClassArgs,
)
from Model.Grants import Grants
from Core.Definitions import WizardSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Wizard import WizardEvokerFeatures
from CharacterContent.Spells.SpellLists import (
    EvocationLevel1Spells,
    EvocationLevel2Spells,
    EvocationLevel3Spells,
    EvocationLevel4Spells,
    EvocationLevel5Spells,
    EvocationLevel6Spells,
    EvocationLevel7Spells,
    EvocationLevel8Spells,
    EvocationLevel9Spells,
)
from Model.CharacterSources import SpellSource
from CharacterContent.Spells import Lists
from Model.Content.SpellList import SpellPick

EvocationSpellsUpTo2: TypeAlias = EvocationLevel1Spells | EvocationLevel2Spells

EvocationSpellsUpTo3: TypeAlias = EvocationSpellsUpTo2 | EvocationLevel3Spells

EvocationSpellsUpTo4: TypeAlias = EvocationSpellsUpTo3 | EvocationLevel4Spells

EvocationSpellsUpTo5: TypeAlias = EvocationSpellsUpTo4 | EvocationLevel5Spells

EvocationSpellsUpTo6: TypeAlias = EvocationSpellsUpTo5 | EvocationLevel6Spells

EvocationSpellsUpTo7: TypeAlias = EvocationSpellsUpTo6 | EvocationLevel7Spells

EvocationSpellsUpTo8: TypeAlias = EvocationSpellsUpTo7 | EvocationLevel8Spells

EvocationSpellsUpTo9: TypeAlias = EvocationSpellsUpTo8 | EvocationLevel9Spells


@attr.dataclass
class EvokerWizardLevel3(ClassBuilder.SubclassLevel3):
    spell_1: Annotated[SpellPick, Lists.EVOCATION.up_to(2)]
    spell_2: Annotated[SpellPick, Lists.EVOCATION.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WizardEvokerFeatures.EvocationSavant())
        data.add_feature(WizardEvokerFeatures.PotentCantrip())
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class EvokerWizardLevel5(ClassBuilder.SubclassLevel5):
    spell: Annotated[SpellPick, Lists.EVOCATION.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class EvokerWizardLevel6(ClassBuilder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WizardEvokerFeatures.SculptSpells())


@attr.dataclass
class EvokerWizardLevel7(ClassBuilder.SubclassLevel7):
    spell: Annotated[SpellPick, Lists.EVOCATION.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class EvokerWizardLevel9(ClassBuilder.SubclassLevel9):
    spell: Annotated[SpellPick, Lists.EVOCATION.up_to(5)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class EvokerWizardLevel10(ClassBuilder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WizardEvokerFeatures.EmpoweredEvocation())


@attr.dataclass
class EvokerWizardLevel11(ClassBuilder.SubclassLevel11):
    spell: Annotated[SpellPick, Lists.EVOCATION.up_to(6)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class EvokerWizardLevel13(ClassBuilder.SubclassLevel13):
    spell: Annotated[SpellPick, Lists.EVOCATION.up_to(7)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class EvokerWizardLevel14(ClassBuilder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WizardEvokerFeatures.Overchannel())


@attr.dataclass
class EvokerWizardLevel15(ClassBuilder.SubclassLevel15):
    spell: Annotated[SpellPick, Lists.EVOCATION.up_to(8)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class EvokerWizardLevel17(ClassBuilder.SubclassLevel17):
    spell: Annotated[SpellPick, Lists.EVOCATION.up_to(8)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


class EvokerWizardCustomStarterClassArgs(WizardCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=WizardSubclass.EVOKER.value,
            skills=skills,
        )


class EvokerWizardMulticlassBuilder(WizardMulticlassBuilder):

    def __init__(
        self,
        wizard_level_features: ClassBuilder.BaseClassLevelFeatures,
        wizard_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            wizard_level_features=wizard_level_features,
            wizard_level=wizard_level,
            subclass=WizardSubclass.EVOKER.value,
            replace_spells=replace_spells,
        )
