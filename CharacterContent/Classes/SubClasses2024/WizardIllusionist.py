from typing import Annotated, Optional, TypeAlias

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.WizardBase import (
    WizardMulticlassBuilder,
    WizardCustomStarterClassArgs,
)
from Model.Grants import Grants
from Core.Definitions import WizardSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Wizard import WizardIllusionistFeatures
from CharacterContent.Spells.SpellLists import (
    ConjurationLevel2Spells,
    ConjurationLevel3Spells,
    IllusionLevel0Spells,
    IllusionLevel1Spells,
    IllusionLevel2Spells,
    IllusionLevel3Spells,
    IllusionLevel4Spells,
    IllusionLevel5Spells,
    IllusionLevel6Spells,
    IllusionLevel7Spells,
    IllusionLevel8Spells,
    IllusionLevel9Spells,
)
from Model.CharacterSources import SpellSource
from CharacterContent.Spells import Lists
from Model.Content.SpellList import SpellPick

IllusionSpellsUpTo2: TypeAlias = IllusionLevel1Spells | IllusionLevel2Spells

IllusionSpellsUpTo3: TypeAlias = IllusionSpellsUpTo2 | IllusionLevel3Spells

IllusionSpellsUpTo4: TypeAlias = IllusionSpellsUpTo3 | IllusionLevel4Spells

IllusionSpellsUpTo5: TypeAlias = IllusionSpellsUpTo4 | IllusionLevel5Spells

IllusionSpellsUpTo6: TypeAlias = IllusionSpellsUpTo5 | IllusionLevel6Spells

IllusionSpellsUpTo7: TypeAlias = IllusionSpellsUpTo6 | IllusionLevel7Spells

IllusionSpellsUpTo8: TypeAlias = IllusionSpellsUpTo7 | IllusionLevel8Spells

IllusionSpellsUpTo9: TypeAlias = IllusionSpellsUpTo8 | IllusionLevel9Spells


@attr.dataclass
class IllusionistWizardLevel3(ClassBuilder.SubclassLevel3):
    spell_1: Annotated[SpellPick, Lists.ILLUSION.up_to(2)]
    spell_2: Annotated[SpellPick, Lists.ILLUSION.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WizardIllusionistFeatures.IllusionSavant())
        data.add_feature(WizardIllusionistFeatures.ImprovedIllusions())
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)
        data.add_cantrip(IllusionLevel0Spells.MINOR_ILLUSION)


@attr.dataclass
class IllusionistWizardLevel5(ClassBuilder.SubclassLevel5):
    spell: Annotated[SpellPick, Lists.ILLUSION.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class IllusionistWizardLevel6(ClassBuilder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WizardIllusionistFeatures.PhantasmalCreatures())
        data.add_spell(ConjurationLevel2Spells.SUMMON_BEAST)
        data.add_spell(ConjurationLevel3Spells.SUMMON_FEY)


@attr.dataclass
class IllusionistWizardLevel7(ClassBuilder.SubclassLevel7):
    spell: Annotated[SpellPick, Lists.ILLUSION.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class IllusionistWizardLevel9(ClassBuilder.SubclassLevel9):
    spell: Annotated[SpellPick, Lists.ILLUSION.up_to(5)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class IllusionistWizardLevel10(ClassBuilder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WizardIllusionistFeatures.IllusorySelf())


@attr.dataclass
class IllusionistWizardLevel11(ClassBuilder.SubclassLevel11):
    spell: Annotated[SpellPick, Lists.ILLUSION.up_to(6)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class IllusionistWizardLevel13(ClassBuilder.SubclassLevel13):
    spell: Annotated[SpellPick, Lists.ILLUSION.up_to(7)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class IllusionistWizardLevel14(ClassBuilder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WizardIllusionistFeatures.IllusoryReality())


@attr.dataclass
class IllusionistWizardLevel15(ClassBuilder.SubclassLevel15):
    spell: Annotated[SpellPick, Lists.ILLUSION.up_to(8)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class IllusionistWizardLevel17(ClassBuilder.SubclassLevel17):
    spell: Annotated[SpellPick, Lists.ILLUSION.up_to(8)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


class IllusionistWizardCustomStarterClassArgs(WizardCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=WizardSubclass.ILLUSIONIST.value,
            skills=skills,
        )


class IllusionistWizardMulticlassBuilder(WizardMulticlassBuilder):

    def __init__(
        self,
        wizard_level_features: ClassBuilder.BaseClassLevelFeatures,
        wizard_level: int,
        replace_spells: Optional[dict[str, str]] = None,
    ):
        super().__init__(
            wizard_level_features=wizard_level_features,
            wizard_level=wizard_level,
            subclass=WizardSubclass.ILLUSIONIST.value,
            replace_spells=replace_spells,
        )
