from typing import Annotated, Optional, TypeAlias

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from Model.Grants import Grants
from Core.Definitions import Ability, CharacterClass, Skill
from CharacterContent.Features.CharacterFeats import EpicBoon, GeneralFeats
from CharacterContent.Items import Weapons
from CharacterContent.Items import Packs
from CharacterContent.Features.ClassFeatures import SpellSlots
from CharacterContent.Features.ClassFeatures.Wizard import WizardFeatures
from CharacterContent.Spells.SpellLists import (
    WizardLevel1Spells,
    WizardLevel2Spells,
    WizardLevel3Spells,
    WizardLevel4Spells,
    WizardLevel5Spells,
    WizardLevel6Spells,
    WizardLevel7Spells,
    WizardLevel8Spells,
    WizardLevel9Spells,
)
from Model.CharacterSources import SpellSource
from CharacterContent.Spells import Lists
from Model.Content.SpellList import SpellPick

WizardSpellsUpTo2: TypeAlias = WizardLevel1Spells | WizardLevel2Spells

WizardSpellsUpTo3: TypeAlias = WizardSpellsUpTo2 | WizardLevel3Spells

WizardSpellsUpTo4: TypeAlias = WizardSpellsUpTo3 | WizardLevel4Spells

WizardSpellsUpTo5: TypeAlias = WizardSpellsUpTo4 | WizardLevel5Spells

WizardSpellsUpTo6: TypeAlias = WizardSpellsUpTo5 | WizardLevel6Spells

WizardSpellsUpTo7: TypeAlias = WizardSpellsUpTo6 | WizardLevel7Spells

WizardSpellsUpTo8: TypeAlias = WizardSpellsUpTo7 | WizardLevel8Spells

WizardSpellsUpTo9: TypeAlias = WizardSpellsUpTo8 | WizardLevel9Spells


@attr.dataclass
class WizardLevel1(ClassBuilder.BaseClassLevel1):
    cantrip_1: Annotated[SpellPick, Lists.WIZARD[0]]
    cantrip_2: Annotated[SpellPick, Lists.WIZARD[0]]
    cantrip_3: Annotated[SpellPick, Lists.WIZARD[0]]
    spell_1: Annotated[SpellPick, Lists.WIZARD[1]]
    spell_2: Annotated[SpellPick, Lists.WIZARD[1]]
    spell_3: Annotated[SpellPick, Lists.WIZARD[1]]
    spell_4: Annotated[SpellPick, Lists.WIZARD[1]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WizardFeatures.RitualAdept())
        data.add_feature(WizardFeatures.ArcaneRecovery())
        data.add_cantrip(self.cantrip_1, source=SpellSource.CHOSEN)
        data.add_cantrip(self.cantrip_2, source=SpellSource.CHOSEN)
        data.add_cantrip(self.cantrip_3, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_3, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_4, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel2(ClassBuilder.BaseClassLevel2):
    skill_expertise: Skill
    spell: Annotated[SpellPick, Lists.WIZARD[1]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WizardFeatures.Scholar(self.skill_expertise))
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel3(ClassBuilder.BaseClassLevel3):
    spell: Annotated[SpellPick, Lists.WIZARD.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel4(ClassBuilder.BaseClassLevel4):
    general_feat: GeneralFeats.GeneralFeat
    cantrip: Annotated[SpellPick, Lists.WIZARD[0]]
    spell: Annotated[SpellPick, Lists.WIZARD.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)
        data.add_cantrip(self.cantrip, source=SpellSource.CHOSEN)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel5(ClassBuilder.BaseClassLevel5):
    spell_1: Annotated[SpellPick, Lists.WIZARD.up_to(3)]
    spell_2: Annotated[SpellPick, Lists.WIZARD.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WizardFeatures.MemorizeSpell())
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel6(ClassBuilder.BaseClassLevel6):
    spell: Annotated[SpellPick, Lists.WIZARD.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel7(ClassBuilder.BaseClassLevel7):
    spell: Annotated[SpellPick, Lists.WIZARD.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel8(ClassBuilder.BaseClassLevel8):
    general_feat: GeneralFeats.GeneralFeat
    spell: Annotated[SpellPick, Lists.WIZARD.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel9(ClassBuilder.BaseClassLevel9):
    spell_1: Annotated[SpellPick, Lists.WIZARD.up_to(5)]
    spell_2: Annotated[SpellPick, Lists.WIZARD.up_to(5)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel10(ClassBuilder.BaseClassLevel10):
    cantrip: Annotated[SpellPick, Lists.WIZARD[0]]
    spell: Annotated[SpellPick, Lists.WIZARD.up_to(5)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_cantrip(self.cantrip, source=SpellSource.CHOSEN)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel11(ClassBuilder.BaseClassLevel11):
    spell: Annotated[SpellPick, Lists.WIZARD.up_to(6)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel12(ClassBuilder.BaseClassLevel12):
    general_feat: GeneralFeats.GeneralFeat

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class WizardLevel13(ClassBuilder.BaseClassLevel13):
    spell: Annotated[SpellPick, Lists.WIZARD.up_to(7)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel14(ClassBuilder.BaseClassLevel14):
    spell: Annotated[SpellPick, Lists.WIZARD.up_to(7)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel15(ClassBuilder.BaseClassLevel15):
    spell: Annotated[SpellPick, Lists.WIZARD.up_to(8)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel16(ClassBuilder.BaseClassLevel16):
    general_feat: GeneralFeats.GeneralFeat
    spell_1: Annotated[SpellPick, Lists.WIZARD.up_to(8)]
    spell_2: Annotated[SpellPick, Lists.WIZARD.up_to(8)]

    def add_features(self, data: Grants) -> None:
        self.general_feat.grant_to(data)
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel17(ClassBuilder.BaseClassLevel17):
    spell: Annotated[SpellPick, Lists.WIZARD.up_to(9)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel18(ClassBuilder.BaseClassLevel18):
    spell: Annotated[SpellPick, Lists.WIZARD.up_to(9)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WizardFeatures.SpellMastery())
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel19(ClassBuilder.BaseClassLevel19):
    epic_boon: EpicBoon.EpicBoon
    spell: Annotated[SpellPick, Lists.WIZARD.up_to(9)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(self.epic_boon)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel20(ClassBuilder.BaseClassLevel20):
    spell: Annotated[SpellPick, Lists.WIZARD.up_to(9)]

    def add_features(self, data: Grants) -> None:
        data.add_feature(WizardFeatures.SignatureSpells())
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


class WizardCustomStarterClassArgs(ClassBuilder.CustomStarterClassArgs):
    def __init__(
        self,
        subclass: str,
        skills: list[Skill],
    ):
        super().__init__(
            base_class=CharacterClass.WIZARD,
            subclass=subclass,
            default_equipment=[
                Weapons.Dagger(),
                Weapons.Quarterstaff(),
            ],
            skills=skills,
            armor_proficiencies=None,
            weapon_proficiencies=[Weapons.WeaponProficiency.SIMPLE],
            spell_casting_ability=Ability.INTELLIGENCE,
            caster_type=SpellSlots.CasterType.FULL_CASTER,
            default_pack=Packs.ScholarsPack(),
        )


class WizardMulticlassBuilder(ClassBuilder.MulticlassBuilder):

    def __init__(
        self,
        wizard_level_features: ClassBuilder.BaseClassLevelFeatures,
        wizard_level: int,
        subclass: str,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        self.subclass = subclass
        super().__init__(
            base_class=CharacterClass.WIZARD,
            base_class_level_features=wizard_level_features,
            base_class_level=wizard_level,
            subclass=subclass,
            replace_spells=replace_spells,
            spell_casting_ability=Ability.INTELLIGENCE,
            caster_type=SpellSlots.CasterType.FULL_CASTER,
        )
