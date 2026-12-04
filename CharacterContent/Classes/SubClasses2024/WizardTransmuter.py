from typing import Annotated, Optional, TypeAlias

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.WizardBase import (
    WizardMulticlassBuilder,
    WizardCustomStarterClassArgs,
)
from Model.Grants import Grants
from Core.Definitions import WizardSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Wizard import WizardTransmuterFeatures
from CharacterContent.Spells.SpellLists import (
    TransmutationLevel1Spells,
    TransmutationLevel2Spells,
    TransmutationLevel3Spells,
    TransmutationLevel4Spells,
    TransmutationLevel5Spells,
    TransmutationLevel6Spells,
    TransmutationLevel7Spells,
    TransmutationLevel8Spells,
    TransmutationLevel9Spells,
)
from Model.CharacterSources import SpellSource
from CharacterContent.Spells import Lists
from Model.Content.SpellList import SpellPick

TransmutationSpellsUpTo2: TypeAlias = (
    TransmutationLevel1Spells | TransmutationLevel2Spells
)

TransmutationSpellsUpTo3: TypeAlias = (
    TransmutationSpellsUpTo2 | TransmutationLevel3Spells
)

TransmutationSpellsUpTo4: TypeAlias = (
    TransmutationSpellsUpTo3 | TransmutationLevel4Spells
)

TransmutationSpellsUpTo5: TypeAlias = (
    TransmutationSpellsUpTo4 | TransmutationLevel5Spells
)

TransmutationSpellsUpTo6: TypeAlias = (
    TransmutationSpellsUpTo5 | TransmutationLevel6Spells
)

TransmutationSpellsUpTo7: TypeAlias = (
    TransmutationSpellsUpTo6 | TransmutationLevel7Spells
)

TransmutationSpellsUpTo8: TypeAlias = (
    TransmutationSpellsUpTo7 | TransmutationLevel8Spells
)

TransmutationSpellsUpTo9: TypeAlias = (
    TransmutationSpellsUpTo8 | TransmutationLevel9Spells
)


@attr.dataclass
class WizardTransmuterLevel3(ClassBuilder.SubclassLevel3):
    spell_1: Annotated[SpellPick, Lists.TRANSMUTATION.up_to(2)]
    spell_2: Annotated[SpellPick, Lists.TRANSMUTATION.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WizardTransmuterFeatures.TransmutationSavant())
        data.add_feature(WizardTransmuterFeatures.TransmutersStone())
        data.add_feature(WizardTransmuterFeatures.WondrousAlteration())
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardTransmuterLevel5(ClassBuilder.SubclassLevel5):
    spell: Annotated[SpellPick, Lists.TRANSMUTATION.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardTransmuterLevel6(ClassBuilder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WizardTransmuterFeatures.EmpoweredTransmutation())


@attr.dataclass
class WizardTransmuterLevel7(ClassBuilder.SubclassLevel7):
    spell: Annotated[SpellPick, Lists.TRANSMUTATION.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardTransmuterLevel9(ClassBuilder.SubclassLevel9):
    spell: Annotated[SpellPick, Lists.TRANSMUTATION.up_to(5)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardTransmuterLevel10(ClassBuilder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            WizardTransmuterFeatures.PotentStone(),
            extends=WizardTransmuterFeatures.TransmutersStone,
        )
        data.add_feature(WizardTransmuterFeatures.ShapeShifter())


@attr.dataclass
class WizardTransmuterLevel11(ClassBuilder.SubclassLevel11):
    spell: Annotated[SpellPick, Lists.TRANSMUTATION.up_to(6)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardTransmuterLevel13(ClassBuilder.SubclassLevel13):
    spell: Annotated[SpellPick, Lists.TRANSMUTATION.up_to(7)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardTransmuterLevel14(ClassBuilder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            WizardTransmuterFeatures.MasterTransmuter(),
            extends=WizardTransmuterFeatures.TransmutersStone,
        )


@attr.dataclass
class WizardTransmuterLevel15(ClassBuilder.SubclassLevel15):
    spell: Annotated[SpellPick, Lists.TRANSMUTATION.up_to(8)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardTransmuterLevel17(ClassBuilder.SubclassLevel17):
    spell: Annotated[SpellPick, Lists.TRANSMUTATION.up_to(9)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


class WizardTransmuterCustomStarterClassArgs(WizardCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=WizardSubclass.TRANSMUTER.value,
            skills=skills,
        )


class WizardTransmuterMulticlassBuilder(WizardMulticlassBuilder):

    def __init__(
        self,
        wizard_level_features: ClassBuilder.BaseClassLevelFeatures,
        wizard_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            wizard_level_features=wizard_level_features,
            wizard_level=wizard_level,
            subclass=WizardSubclass.TRANSMUTER.value,
            replace_spells=replace_spells,
        )
