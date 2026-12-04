from typing import Annotated, Optional, TypeAlias

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.RogueBase import (
    RogueMulticlassBuilder,
    RogueCustomStarterClassArgs,
)
from Model.Grants import Grants
from Core.Definitions import RogueSubclass, Skill
from CharacterContent.Features.ClassFeatures import SpellSlots
from CharacterContent.Features.ClassFeatures.Rogue import RogueFeatures
from CharacterContent.Features.SubClassFeatures.Rogue import (
    RogueArcaneTricksterFeatures,
)
from CharacterContent.Spells.SpellLists import (
    WizardLevel1Spells,
    WizardLevel2Spells,
    WizardLevel3Spells,
    WizardLevel4Spells,
)
from Model.CharacterSources import SpellSource
from CharacterContent.Spells import Lists
from Model.Content.SpellList import SpellPick
from CharacterContent.Spells import SpellClasses as Spells

# 2024 rules dropped the 2014 Enchantment/Illusion school restriction: prepared
# spells can be any Wizard spell of a level for which the Arcane Trickster has
# spell slots (see SourceTexts/SubclassTexts2024/arcane_trickster.txt).
ArcaneTricksterSpellsUpTo1: TypeAlias = WizardLevel1Spells

ArcaneTricksterSpellsUpTo2: TypeAlias = WizardLevel1Spells | WizardLevel2Spells

ArcaneTricksterSpellsUpTo3: TypeAlias = ArcaneTricksterSpellsUpTo2 | WizardLevel3Spells

ArcaneTricksterSpellsUpTo4: TypeAlias = ArcaneTricksterSpellsUpTo3 | WizardLevel4Spells


@attr.dataclass
class RogueArcaneTricksterLevel3(ClassBuilder.SubclassLevel3):
    cantrip_2: Annotated[SpellPick, Lists.WIZARD[0]]
    cantrip_3: Annotated[SpellPick, Lists.WIZARD[0]]
    spell_1: Annotated[SpellPick, Lists.WIZARD[1]]
    spell_2: Annotated[SpellPick, Lists.WIZARD[1]]
    spell_3: Annotated[SpellPick, Lists.WIZARD[1]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(RogueArcaneTricksterFeatures.Spellcasting())
        data.add_feature(RogueArcaneTricksterFeatures.MageHandLegerdemain())
        data.add_cantrip(Spells.MageHand)
        data.add_cantrip(self.cantrip_2, source=SpellSource.CHOSEN)
        data.add_cantrip(self.cantrip_3, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_3, source=SpellSource.CHOSEN)


@attr.dataclass
class RogueArcaneTricksterLevel4(ClassBuilder.SubclassLevel4):
    spell: Annotated[SpellPick, Lists.WIZARD[1]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RogueArcaneTricksterLevel7(ClassBuilder.SubclassLevel7):
    spell: Annotated[SpellPick, Lists.WIZARD.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RogueArcaneTricksterLevel8(ClassBuilder.SubclassLevel8):
    spell: Annotated[SpellPick, Lists.WIZARD.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RogueArcaneTricksterLevel9(ClassBuilder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(RogueArcaneTricksterFeatures.MagicalAmbush())


@attr.dataclass
class RogueArcaneTricksterLevel10(ClassBuilder.SubclassLevel10):
    cantrip: Annotated[SpellPick, Lists.WIZARD[0]]
    spell: Annotated[SpellPick, Lists.WIZARD.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_cantrip(self.cantrip, source=SpellSource.CHOSEN)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RogueArcaneTricksterLevel11(ClassBuilder.SubclassLevel11):
    spell: Annotated[SpellPick, Lists.WIZARD.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RogueArcaneTricksterLevel13(ClassBuilder.SubclassLevel13):
    spell: Annotated[SpellPick, Lists.WIZARD.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            RogueArcaneTricksterFeatures.VersatileTrickster(),
            extends=RogueFeatures.SneakAttack,
        )
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RogueArcaneTricksterLevel14(ClassBuilder.SubclassLevel14):
    spell: Annotated[SpellPick, Lists.WIZARD.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RogueArcaneTricksterLevel16(ClassBuilder.SubclassLevel16):
    spell: Annotated[SpellPick, Lists.WIZARD.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RogueArcaneTricksterLevel17(ClassBuilder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(RogueArcaneTricksterFeatures.SpellThief())


@attr.dataclass
class RogueArcaneTricksterLevel19(ClassBuilder.SubclassLevel19):
    spell: Annotated[SpellPick, Lists.WIZARD.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RogueArcaneTricksterLevel20(ClassBuilder.SubclassLevel20):
    spell: Annotated[SpellPick, Lists.WIZARD.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


class RogueArcaneTricksterCustomStarterClassArgs(RogueCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=RogueSubclass.ARCANE_TRICKSTER.value,
            skills=skills,
            caster_type=SpellSlots.CasterType.THIRD_CASTER,
        )


class RogueArcaneTricksterMulticlassBuilder(RogueMulticlassBuilder):

    def __init__(
        self,
        rogue_level_features: ClassBuilder.BaseClassLevelFeatures,
        rogue_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            rogue_level_features=rogue_level_features,
            rogue_level=rogue_level,
            subclass=RogueSubclass.ARCANE_TRICKSTER.value,
            replace_spells=replace_spells,
            caster_type=SpellSlots.CasterType.THIRD_CASTER,
        )
