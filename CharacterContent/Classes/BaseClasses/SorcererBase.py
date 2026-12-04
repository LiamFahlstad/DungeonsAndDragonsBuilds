from typing import Annotated, Optional, TypeAlias

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from Model.Grants import Grants
from Core.Definitions import Ability, CharacterClass, Skill
from CharacterContent.Features.CharacterFeats import EpicBoon, GeneralFeats
from CharacterContent.Items import Weapons
from CharacterContent.Items import Packs
from CharacterContent.Features.ClassFeatures import SpellSlots
from CharacterContent.Features.ClassFeatures.Sorcerer import SorcererFeatures
from CharacterContent.Spells.SpellLists import (
    SorcererLevel1Spells,
    SorcererLevel2Spells,
    SorcererLevel3Spells,
    SorcererLevel4Spells,
    SorcererLevel5Spells,
    SorcererLevel6Spells,
    SorcererLevel7Spells,
    SorcererLevel8Spells,
    SorcererLevel9Spells,
)
from Model.CharacterSources import SpellSource
from CharacterContent.Spells import Lists
from Model.Content.SpellList import SpellPick

SorcererSpellsUpTo2: TypeAlias = SorcererLevel1Spells | SorcererLevel2Spells

SorcererSpellsUpTo3: TypeAlias = SorcererSpellsUpTo2 | SorcererLevel3Spells

SorcererSpellsUpTo4: TypeAlias = SorcererSpellsUpTo3 | SorcererLevel4Spells

SorcererSpellsUpTo5: TypeAlias = SorcererSpellsUpTo4 | SorcererLevel5Spells

SorcererSpellsUpTo6: TypeAlias = SorcererSpellsUpTo5 | SorcererLevel6Spells

SorcererSpellsUpTo7: TypeAlias = SorcererSpellsUpTo6 | SorcererLevel7Spells

SorcererSpellsUpTo8: TypeAlias = SorcererSpellsUpTo7 | SorcererLevel8Spells

SorcererSpellsUpTo9: TypeAlias = SorcererSpellsUpTo8 | SorcererLevel9Spells


@attr.dataclass
class SorcererLevel1(ClassBuilder.BaseClassLevel1):
    cantrip_1: Annotated[SpellPick, Lists.SORCERER[0]]
    cantrip_2: Annotated[SpellPick, Lists.SORCERER[0]]
    cantrip_3: Annotated[SpellPick, Lists.SORCERER[0]]
    cantrip_4: Annotated[SpellPick, Lists.SORCERER[0]]
    spell_1: Annotated[SpellPick, Lists.SORCERER[1]]
    spell_2: Annotated[SpellPick, Lists.SORCERER[1]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SorcererFeatures.Spellcasting())
        data.add_feature(SorcererFeatures.InnateSorcery())
        data.add_cantrip(self.cantrip_1, source=SpellSource.CHOSEN)
        data.add_cantrip(self.cantrip_2, source=SpellSource.CHOSEN)
        data.add_cantrip(self.cantrip_3, source=SpellSource.CHOSEN)
        data.add_cantrip(self.cantrip_4, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class SorcererLevel2(ClassBuilder.BaseClassLevel2):
    spell_1: Annotated[SpellPick, Lists.SORCERER[1]]
    spell_2: Annotated[SpellPick, Lists.SORCERER[1]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SorcererFeatures.FontOfMagic())
        data.add_feature(SorcererFeatures.Metamagic())
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class SorcererLevel3(ClassBuilder.BaseClassLevel3):
    spell_1: Annotated[SpellPick, Lists.SORCERER.up_to(2)]
    spell_2: Annotated[SpellPick, Lists.SORCERER.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class SorcererLevel4(ClassBuilder.BaseClassLevel4):
    general_feat: GeneralFeats.GeneralFeat
    cantrip: Annotated[SpellPick, Lists.SORCERER[0]]
    spell: Annotated[SpellPick, Lists.SORCERER.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)
        data.add_cantrip(self.cantrip, source=SpellSource.CHOSEN)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class SorcererLevel5(ClassBuilder.BaseClassLevel5):
    spell_1: Annotated[SpellPick, Lists.SORCERER.up_to(3)]
    spell_2: Annotated[SpellPick, Lists.SORCERER.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            SorcererFeatures.SorcerousRestoration(),
            extends=SorcererFeatures.FontOfMagic,
        )
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class SorcererLevel6(ClassBuilder.BaseClassLevel6):
    spell: Annotated[SpellPick, Lists.SORCERER.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class SorcererLevel7(ClassBuilder.BaseClassLevel7):
    spell: Annotated[SpellPick, Lists.SORCERER.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            SorcererFeatures.SorceryIncarnate(), extends=SorcererFeatures.InnateSorcery
        )
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class SorcererLevel8(ClassBuilder.BaseClassLevel8):
    general_feat: GeneralFeats.GeneralFeat
    spell: Annotated[SpellPick, Lists.SORCERER.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class SorcererLevel9(ClassBuilder.BaseClassLevel9):
    spell_1: Annotated[SpellPick, Lists.SORCERER.up_to(5)]
    spell_2: Annotated[SpellPick, Lists.SORCERER.up_to(5)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class SorcererLevel10(ClassBuilder.BaseClassLevel10):
    cantrip: Annotated[SpellPick, Lists.SORCERER[0]]
    spell: Annotated[SpellPick, Lists.SORCERER.up_to(5)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_cantrip(self.cantrip, source=SpellSource.CHOSEN)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class SorcererLevel11(ClassBuilder.BaseClassLevel11):
    spell: Annotated[SpellPick, Lists.SORCERER.up_to(6)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class SorcererLevel12(ClassBuilder.BaseClassLevel12):
    general_feat: GeneralFeats.GeneralFeat

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class SorcererLevel13(ClassBuilder.BaseClassLevel13):
    spell: Annotated[SpellPick, Lists.SORCERER.up_to(7)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class SorcererLevel14(ClassBuilder.BaseClassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        pass


@attr.dataclass
class SorcererLevel15(ClassBuilder.BaseClassLevel15):
    spell: Annotated[SpellPick, Lists.SORCERER.up_to(8)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class SorcererLevel16(ClassBuilder.BaseClassLevel16):
    general_feat: GeneralFeats.GeneralFeat

    def add_features(self, data: Grants) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class SorcererLevel17(ClassBuilder.BaseClassLevel17):
    spell: Annotated[SpellPick, Lists.SORCERER.up_to(9)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class SorcererLevel18(ClassBuilder.BaseClassLevel18):
    spell: Annotated[SpellPick, Lists.SORCERER.up_to(9)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class SorcererLevel19(ClassBuilder.BaseClassLevel19):
    epic_boon: EpicBoon.EpicBoon
    spell: Annotated[SpellPick, Lists.SORCERER.up_to(9)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(self.epic_boon)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class SorcererLevel20(ClassBuilder.BaseClassLevel20):
    spell: Annotated[SpellPick, Lists.SORCERER.up_to(9)]

    def add_features(self, data: Grants) -> None:
        data.add_feature(
            SorcererFeatures.ArcaneApotheosis(), extends=SorcererFeatures.InnateSorcery
        )
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


class SorcererCustomStarterClassArgs(ClassBuilder.CustomStarterClassArgs):
    def __init__(
        self,
        subclass: str,
        skills: list[Skill],
    ):
        super().__init__(
            base_class=CharacterClass.SORCERER,
            subclass=subclass,
            default_equipment=[
                Weapons.Dagger(),
                Weapons.Quarterstaff(),
            ],
            skills=skills,
            armor_proficiencies=None,
            weapon_proficiencies=[Weapons.WeaponProficiency.SIMPLE],
            spell_casting_ability=Ability.CHARISMA,
            caster_type=SpellSlots.CasterType.FULL_CASTER,
            default_pack=Packs.DungeoneersPack(),
        )


class SorcererMulticlassBuilder(ClassBuilder.MulticlassBuilder):

    def __init__(
        self,
        sorcerer_level_features: ClassBuilder.BaseClassLevelFeatures,
        sorcerer_level: int,
        subclass: str,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        self.subclass = subclass
        super().__init__(
            base_class=CharacterClass.SORCERER,
            base_class_level_features=sorcerer_level_features,
            base_class_level=sorcerer_level,
            subclass=subclass,
            replace_spells=replace_spells,
            spell_casting_ability=Ability.CHARISMA,
            caster_type=SpellSlots.CasterType.FULL_CASTER,
        )
