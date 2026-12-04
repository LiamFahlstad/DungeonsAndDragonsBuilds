from typing import Annotated, Optional, TypeAlias

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.WizardBase import (
    WizardMulticlassBuilder,
    WizardCustomStarterClassArgs,
)
from Model.Grants import Grants
from Core.Definitions import WizardSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Wizard import WizardAbjurerFeatures
from CharacterContent.Spells.SpellLists import (
    AbjurationLevel1Spells,
    AbjurationLevel2Spells,
    AbjurationLevel3Spells,
    AbjurationLevel4Spells,
    AbjurationLevel5Spells,
    AbjurationLevel6Spells,
    AbjurationLevel7Spells,
    AbjurationLevel8Spells,
    AbjurationLevel9Spells,
)
from Model.CharacterSources import SpellSource
from CharacterContent.Spells import Lists
from Model.Content.SpellList import SpellPick
from CharacterContent.Spells import SpellClasses as Spells

AbjurationSpellsUpTo2: TypeAlias = AbjurationLevel1Spells | AbjurationLevel2Spells

AbjurationSpellsUpTo3: TypeAlias = AbjurationSpellsUpTo2 | AbjurationLevel3Spells

AbjurationSpellsUpTo4: TypeAlias = AbjurationSpellsUpTo3 | AbjurationLevel4Spells

AbjurationSpellsUpTo5: TypeAlias = AbjurationSpellsUpTo4 | AbjurationLevel5Spells

AbjurationSpellsUpTo6: TypeAlias = AbjurationSpellsUpTo5 | AbjurationLevel6Spells

AbjurationSpellsUpTo7: TypeAlias = AbjurationSpellsUpTo6 | AbjurationLevel7Spells

AbjurationSpellsUpTo8: TypeAlias = AbjurationSpellsUpTo7 | AbjurationLevel8Spells

AbjurationSpellsUpTo9: TypeAlias = AbjurationSpellsUpTo8 | AbjurationLevel9Spells


@attr.dataclass
class AbjurerWizardLevel3(ClassBuilder.SubclassLevel3):
    spell_1: Annotated[SpellPick, Lists.ABJURATION.up_to(2)]
    spell_2: Annotated[SpellPick, Lists.ABJURATION.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WizardAbjurerFeatures.AbjurationSavant())
        data.add_feature(WizardAbjurerFeatures.ArcaneWard())
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class AbjurerWizardLevel5(ClassBuilder.SubclassLevel5):
    spell: Annotated[SpellPick, Lists.ABJURATION.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class AbjurerWizardLevel6(ClassBuilder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            WizardAbjurerFeatures.ProjectedWard(),
            extends=WizardAbjurerFeatures.ArcaneWard,
        )


@attr.dataclass
class AbjurerWizardLevel7(ClassBuilder.SubclassLevel7):
    spell: Annotated[SpellPick, Lists.ABJURATION.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class AbjurerWizardLevel9(ClassBuilder.SubclassLevel9):
    spell: Annotated[SpellPick, Lists.ABJURATION.up_to(5)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class AbjurerWizardLevel10(ClassBuilder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WizardAbjurerFeatures.SpellBreaker())
        data.add_spell(Spells.Counterspell)
        data.add_spell(Spells.DispelMagic)


@attr.dataclass
class AbjurerWizardLevel11(ClassBuilder.SubclassLevel11):
    spell: Annotated[SpellPick, Lists.ABJURATION.up_to(6)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class AbjurerWizardLevel13(ClassBuilder.SubclassLevel13):
    spell: Annotated[SpellPick, Lists.ABJURATION.up_to(7)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class AbjurerWizardLevel14(ClassBuilder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WizardAbjurerFeatures.SpellResistance())


@attr.dataclass
class AbjurerWizardLevel15(ClassBuilder.SubclassLevel15):
    spell: Annotated[SpellPick, Lists.ABJURATION.up_to(8)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class AbjurerWizardLevel17(ClassBuilder.SubclassLevel17):
    spell: Annotated[SpellPick, Lists.ABJURATION.up_to(8)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


class AbjurerWizardCustomStarterClassArgs(WizardCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=WizardSubclass.ABJURER.value,
            skills=skills,
        )


class AbjurerWizardMulticlassBuilder(WizardMulticlassBuilder):

    def __init__(
        self,
        wizard_level_features: ClassBuilder.BaseClassLevelFeatures,
        wizard_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            wizard_level_features=wizard_level_features,
            wizard_level=wizard_level,
            subclass=WizardSubclass.ABJURER.value,
            replace_spells=replace_spells,
        )
