from typing import Annotated, Optional, TypeAlias

import attr

import Core.Definitions as Definitions
from CharacterContent.Classes.BaseClasses import ClassBuilder
from Model.Grants import Grants
from Core.Definitions import Ability, CharacterClass, Skill
from CharacterContent.Features.CharacterFeats import EpicBoon, GeneralFeats
from CharacterContent.Items import Armor, Weapons
from CharacterContent.Items import Packs
from CharacterContent.Features.ClassFeatures import SpellSlots
from CharacterContent.Features.ClassFeatures.Bard import BardFeatures
from CharacterContent.Spells.SpellLists import (
    BardLevel1Spells,
    BardLevel2Spells,
    BardLevel3Spells,
    BardLevel4Spells,
    BardLevel5Spells,
    BardLevel6Spells,
    BardLevel7Spells,
    BardLevel8Spells,
    BardLevel9Spells,
)
from Model.CharacterSources import SpellSource
from CharacterContent.Spells import Lists
from Model.Content.SpellList import SpellPick
from CharacterContent.Spells import SpellClasses as Spells

BardSpellsUpTo2: TypeAlias = BardLevel1Spells | BardLevel2Spells

BardSpellsUpTo3: TypeAlias = BardSpellsUpTo2 | BardLevel3Spells

BardSpellsUpTo4: TypeAlias = BardSpellsUpTo3 | BardLevel4Spells

BardSpellsUpTo5: TypeAlias = BardSpellsUpTo4 | BardLevel5Spells

BardSpellsUpTo6: TypeAlias = BardSpellsUpTo5 | BardLevel6Spells

BardSpellsUpTo7: TypeAlias = BardSpellsUpTo6 | BardLevel7Spells

BardSpellsUpTo8: TypeAlias = BardSpellsUpTo7 | BardLevel8Spells

BardSpellsUpTo9: TypeAlias = BardSpellsUpTo8 | BardLevel9Spells


@attr.dataclass
class BardLevel1(ClassBuilder.BaseClassLevel1):
    cantrip_1: Annotated[SpellPick, Lists.BARD[0]]
    cantrip_2: Annotated[SpellPick, Lists.BARD[0]]
    spell_1: Annotated[SpellPick, Lists.BARD[1]]
    spell_2: Annotated[SpellPick, Lists.BARD[1]]
    spell_3: Annotated[SpellPick, Lists.BARD[1]]
    spell_4: Annotated[SpellPick, Lists.BARD[1]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(BardFeatures.Spellcasting())
        data.add_feature(BardFeatures.BardicInspiration())
        data.add_cantrip(self.cantrip_1, source=SpellSource.CHOSEN)
        data.add_cantrip(self.cantrip_2, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_3, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_4, source=SpellSource.CHOSEN)


@attr.dataclass
class BardLevel2(ClassBuilder.BaseClassLevel2):
    spell: Annotated[SpellPick, Lists.BARD[1]]
    skill_expertise_1: Skill
    skill_expertise_2: Skill

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(BardFeatures.JackOfAllTrades())
        data.add_spell(self.spell, source=SpellSource.CHOSEN)
        data.add_feature(
            BardFeatures.ExpertiseLevel1(
                skill_1=self.skill_expertise_1, skill_2=self.skill_expertise_2
            )
        )


@attr.dataclass
class BardLevel3(ClassBuilder.BaseClassLevel3):
    spell: Annotated[SpellPick, Lists.BARD.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class BardLevel4(ClassBuilder.BaseClassLevel4):
    general_feat: GeneralFeats.GeneralFeat
    cantrip: Annotated[SpellPick, Lists.BARD[0]]
    spell: Annotated[SpellPick, Lists.BARD.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)
        data.add_cantrip(self.cantrip, source=SpellSource.CHOSEN)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class BardLevel5(ClassBuilder.BaseClassLevel5):
    spell_1: Annotated[SpellPick, Lists.BARD.up_to(3)]
    spell_2: Annotated[SpellPick, Lists.BARD.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            BardFeatures.FontOfInspiration(), extends=BardFeatures.BardicInspiration
        )
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class BardLevel6(ClassBuilder.BaseClassLevel6):
    spell: Annotated[SpellPick, Lists.BARD.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class BardLevel7(ClassBuilder.BaseClassLevel7):
    spell: Annotated[SpellPick, Lists.BARD.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(BardFeatures.Countercharm())
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class BardLevel8(ClassBuilder.BaseClassLevel8):
    general_feat: GeneralFeats.GeneralFeat
    spell: Annotated[SpellPick, Lists.BARD.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class BardLevel9(ClassBuilder.BaseClassLevel9):
    spell_1: Annotated[SpellPick, Lists.BARD.up_to(5)]
    spell_2: Annotated[SpellPick, Lists.BARD.up_to(5)]
    skill_expertise_1: Skill
    skill_expertise_2: Skill

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)
        data.add_feature(
            BardFeatures.ExpertiseLevel1(
                skill_1=self.skill_expertise_1, skill_2=self.skill_expertise_2
            )
        )


@attr.dataclass
class BardLevel10(ClassBuilder.BaseClassLevel10):
    cantrip: Annotated[SpellPick, Lists.BARD[0]]
    spell: Annotated[SpellPick, Lists.BARD.up_to(5)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_cantrip(self.cantrip, source=SpellSource.CHOSEN)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)
        data.add_feature(BardFeatures.MagicalSecrets())


@attr.dataclass
class BardLevel11(ClassBuilder.BaseClassLevel11):
    spell: Annotated[SpellPick, Lists.BARD.up_to(6)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class BardLevel12(ClassBuilder.BaseClassLevel12):
    general_feat: GeneralFeats.GeneralFeat

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class BardLevel13(ClassBuilder.BaseClassLevel13):
    spell: Annotated[SpellPick, Lists.BARD.up_to(7)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class BardLevel14(ClassBuilder.BaseClassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        pass


@attr.dataclass
class BardLevel15(ClassBuilder.BaseClassLevel15):
    spell: Annotated[SpellPick, Lists.BARD.up_to(8)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class BardLevel16(ClassBuilder.BaseClassLevel16):
    general_feat: GeneralFeats.GeneralFeat

    def add_features(self, data: Grants) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class BardLevel17(ClassBuilder.BaseClassLevel17):
    spell: Annotated[SpellPick, Lists.BARD.up_to(9)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class BardLevel18(ClassBuilder.BaseClassLevel18):
    spell: Annotated[SpellPick, Lists.BARD.up_to(9)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            BardFeatures.SuperiorInspiration(), extends=BardFeatures.BardicInspiration
        )

        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class BardLevel19(ClassBuilder.BaseClassLevel19):
    epic_boon: EpicBoon.EpicBoon
    spell: Annotated[SpellPick, Lists.BARD.up_to(9)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(self.epic_boon)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class BardLevel20(ClassBuilder.BaseClassLevel20):
    spell: Annotated[SpellPick, Lists.BARD.up_to(9)]

    def add_features(self, data: Grants) -> None:
        data.add_feature(BardFeatures.WordsOfCreation())
        data.add_spell(self.spell, source=SpellSource.CHOSEN)
        data.add_spell(Spells.PowerWordHeal)
        data.add_spell(Spells.PowerWordKill)


class BardCustomStarterClassArgs(ClassBuilder.CustomStarterClassArgs):
    def __init__(
        self,
        subclass: str,
        skills: list[Skill],
    ):
        super().__init__(
            base_class=CharacterClass.BARD,
            subclass=subclass,
            default_equipment=[
                Armor.LeatherArmor(),
                Weapons.Dagger(),
            ],
            skills=skills,
            armor_proficiencies=[Definitions.ArmorType.LIGHT],
            weapon_proficiencies=[Weapons.WeaponProficiency.SIMPLE],
            spell_casting_ability=Ability.CHARISMA,
            caster_type=SpellSlots.CasterType.FULL_CASTER,
            default_pack=Packs.EntertainersPack(),
        )


class BardMulticlassBuilder(ClassBuilder.MulticlassBuilder):

    def __init__(
        self,
        bard_level_features: ClassBuilder.BaseClassLevelFeatures,
        bard_level: int,
        subclass: str,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        self.subclass = subclass
        super().__init__(
            base_class=CharacterClass.BARD,
            base_class_level_features=bard_level_features,
            base_class_level=bard_level,
            subclass=subclass,
            replace_spells=replace_spells,
            spell_casting_ability=Ability.CHARISMA,
            caster_type=SpellSlots.CasterType.FULL_CASTER,
        )
