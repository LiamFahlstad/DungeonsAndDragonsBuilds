from typing import Annotated, Optional, TypeAlias

import attr

import Core.Definitions as Definitions
from Model.Grants import Grants
from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Features.CharacterFeats import EpicBoon, GeneralFeats
from CharacterContent.Features.ClassFeatures import SpellSlots
from CharacterContent.Features.ClassFeatures.Cleric import ClericFeatures
from CharacterContent.Items import Armor, Packs, Weapons
from CharacterContent.Spells.SpellLists import (
    ClericLevel1Spells,
    ClericLevel2Spells,
    ClericLevel3Spells,
    ClericLevel4Spells,
    ClericLevel5Spells,
    ClericLevel6Spells,
    ClericLevel7Spells,
    ClericLevel8Spells,
    ClericLevel9Spells,
)
from Core.Definitions import Ability, CharacterClass, Skill
from Model.FeatureGrants import IfParentMissing
from Model.CharacterSources import SpellSource
from CharacterContent.Spells import Lists
from Model.Content.SpellList import SpellChoices, SpellPick

ClericSpellsUpTo2: TypeAlias = ClericLevel1Spells | ClericLevel2Spells

ClericSpellsUpTo3: TypeAlias = ClericSpellsUpTo2 | ClericLevel3Spells

ClericSpellsUpTo4: TypeAlias = ClericSpellsUpTo3 | ClericLevel4Spells

ClericSpellsUpTo5: TypeAlias = ClericSpellsUpTo4 | ClericLevel5Spells

ClericSpellsUpTo6: TypeAlias = ClericSpellsUpTo5 | ClericLevel6Spells

ClericSpellsUpTo7: TypeAlias = ClericSpellsUpTo6 | ClericLevel7Spells

ClericSpellsUpTo8: TypeAlias = ClericSpellsUpTo7 | ClericLevel8Spells

ClericSpellsUpTo9: TypeAlias = ClericSpellsUpTo8 | ClericLevel9Spells


@attr.dataclass
class DivineOrderProtectorChoice:
    pass


@attr.dataclass
class DivineOrderThaumaturgeChoice(SpellChoices):
    extra_cantrip: Annotated[SpellPick, Lists.CLERIC[0]]


@attr.dataclass
class DivineStrikeChoice:
    pass


@attr.dataclass
class PotentSpellcastingChoice:
    pass


@attr.dataclass
class ClericLevel1(ClassBuilder.BaseClassLevel1):
    cantrip_1: Annotated[SpellPick, Lists.CLERIC[0]]
    cantrip_2: Annotated[SpellPick, Lists.CLERIC[0]]
    cantrip_3: Annotated[SpellPick, Lists.CLERIC[0]]
    spell_1: Annotated[SpellPick, Lists.CLERIC[1]]
    spell_2: Annotated[SpellPick, Lists.CLERIC[1]]
    spell_3: Annotated[SpellPick, Lists.CLERIC[1]]
    spell_4: Annotated[SpellPick, Lists.CLERIC[1]]
    divine_order: DivineOrderProtectorChoice | DivineOrderThaumaturgeChoice

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ClericFeatures.Spellcasting())
        if isinstance(self.divine_order, DivineOrderThaumaturgeChoice):
            data.add_feature(
                ClericFeatures.DivineOrderThaumaturge(
                    extra_cantrip=self.divine_order.extra_cantrip
                )
            )
        else:
            data.add_feature(ClericFeatures.DivineOrderProtector())
        data.add_cantrip(self.cantrip_1, source=SpellSource.CHOSEN)
        data.add_cantrip(self.cantrip_2, source=SpellSource.CHOSEN)
        data.add_cantrip(self.cantrip_3, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_3, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_4, source=SpellSource.CHOSEN)


@attr.dataclass
class ClericLevel2(ClassBuilder.BaseClassLevel2):
    spell: Annotated[SpellPick, Lists.CLERIC[1]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ClericFeatures.ChannelDivinity())
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ClericLevel3(ClassBuilder.BaseClassLevel3):
    spell: Annotated[SpellPick, Lists.CLERIC.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ClericLevel4(ClassBuilder.BaseClassLevel4):
    general_feat: GeneralFeats.GeneralFeat
    cantrip: Annotated[SpellPick, Lists.CLERIC[0]]
    spell: Annotated[SpellPick, Lists.CLERIC.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)
        data.add_cantrip(self.cantrip, source=SpellSource.CHOSEN)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ClericLevel5(ClassBuilder.BaseClassLevel5):
    spell_1: Annotated[SpellPick, Lists.CLERIC.up_to(3)]
    spell_2: Annotated[SpellPick, Lists.CLERIC.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ClericFeatures.SearUndead(), extends=ClericFeatures.ChannelDivinity
        )
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class ClericLevel6(ClassBuilder.BaseClassLevel6):
    spell: Annotated[SpellPick, Lists.CLERIC.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ClericLevel7(ClassBuilder.BaseClassLevel7):
    spell: Annotated[SpellPick, Lists.CLERIC.up_to(4)]
    blessed_strikes: DivineStrikeChoice | PotentSpellcastingChoice

    def add_features(
        self,
        data: Grants,
    ) -> None:
        if isinstance(self.blessed_strikes, PotentSpellcastingChoice):
            data.add_feature(ClericFeatures.PotentSpellcasting())
        else:
            data.add_feature(ClericFeatures.DivineStrike())
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ClericLevel8(ClassBuilder.BaseClassLevel8):
    general_feat: GeneralFeats.GeneralFeat
    spell: Annotated[SpellPick, Lists.CLERIC.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ClericLevel9(ClassBuilder.BaseClassLevel9):
    spell_1: Annotated[SpellPick, Lists.CLERIC.up_to(5)]
    spell_2: Annotated[SpellPick, Lists.CLERIC.up_to(5)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class ClericLevel10(ClassBuilder.BaseClassLevel10):
    cantrip: Annotated[SpellPick, Lists.CLERIC[0]]
    spell: Annotated[SpellPick, Lists.CLERIC.up_to(5)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_cantrip(self.cantrip, source=SpellSource.CHOSEN)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)
        data.add_feature(ClericFeatures.DivineIntervention())


@attr.dataclass
class ClericLevel11(ClassBuilder.BaseClassLevel11):
    spell: Annotated[SpellPick, Lists.CLERIC.up_to(6)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ClericLevel12(ClassBuilder.BaseClassLevel12):
    general_feat: GeneralFeats.GeneralFeat

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class ClericLevel13(ClassBuilder.BaseClassLevel13):
    spell: Annotated[SpellPick, Lists.CLERIC.up_to(7)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ClericLevel14(ClassBuilder.BaseClassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        # Upgrades whichever Blessed Strikes option level 7 granted.
        data.add_feature(
            ClericFeatures.ImprovedDivineStrike(),
            extends=ClericFeatures.DivineStrike,
            if_missing=IfParentMissing.DROP,
        )
        data.add_feature(
            ClericFeatures.ImprovedPotentSpellcasting(),
            extends=ClericFeatures.PotentSpellcasting,
            if_missing=IfParentMissing.DROP,
        )


@attr.dataclass
class ClericLevel15(ClassBuilder.BaseClassLevel15):
    spell: Annotated[SpellPick, Lists.CLERIC.up_to(8)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ClericLevel16(ClassBuilder.BaseClassLevel16):
    general_feat: GeneralFeats.GeneralFeat

    def add_features(self, data: Grants) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class ClericLevel17(ClassBuilder.BaseClassLevel17):
    spell: Annotated[SpellPick, Lists.CLERIC.up_to(9)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ClericLevel18(ClassBuilder.BaseClassLevel18):
    spell: Annotated[SpellPick, Lists.CLERIC.up_to(9)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ClericLevel19(ClassBuilder.BaseClassLevel19):
    epic_boon: EpicBoon.EpicBoon
    spell: Annotated[SpellPick, Lists.CLERIC.up_to(9)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(self.epic_boon)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ClericLevel20(ClassBuilder.BaseClassLevel20):
    spell: Annotated[SpellPick, Lists.CLERIC.up_to(9)]

    def add_features(self, data: Grants) -> None:
        data.add_feature(
            ClericFeatures.GreaterDivineIntervention(),
            extends=ClericFeatures.DivineIntervention,
        )
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


class ClericCustomStarterClassArgs(ClassBuilder.CustomStarterClassArgs):
    def __init__(
        self,
        subclass: str,
        skills: list[Skill],
    ):
        super().__init__(
            base_class=CharacterClass.CLERIC,
            subclass=subclass,
            default_equipment=[
                Armor.ChainShirtArmor(),
                Armor.ShieldArmor(),
                Weapons.Mace(),
            ],
            skills=skills,
            armor_proficiencies=[
                Definitions.ArmorType.LIGHT,
                Definitions.ArmorType.MEDIUM,
                Definitions.ArmorType.SHIELD,
            ],
            weapon_proficiencies=[Weapons.WeaponProficiency.SIMPLE],
            spell_casting_ability=Ability.WISDOM,
            caster_type=SpellSlots.CasterType.FULL_CASTER,
            default_pack=Packs.PriestsPack(),
        )


class ClericMulticlassBuilder(ClassBuilder.MulticlassBuilder):

    def __init__(
        self,
        cleric_level_features: ClassBuilder.BaseClassLevelFeatures,
        cleric_level: int,
        subclass: str,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        self.subclass = subclass
        super().__init__(
            base_class=CharacterClass.CLERIC,
            base_class_level_features=cleric_level_features,
            base_class_level=cleric_level,
            subclass=subclass,
            replace_spells=replace_spells,
            spell_casting_ability=Ability.WISDOM,
            caster_type=SpellSlots.CasterType.FULL_CASTER,
        )
