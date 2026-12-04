from typing import Annotated, Optional, TypeAlias

import attr

import Core.Definitions as Definitions
from Model.Grants import Grants
from CharacterContent.Classes.BaseClasses import ClassBuilder
from Core.Definitions import Ability, CharacterClass, Skill
from CharacterContent.Features.CharacterFeats import (
    EpicBoon,
    GeneralFeats,
)
from CharacterContent.Features.ClassFeatures import SpellSlots
from CharacterContent.Features.ClassFeatures.Artificer import ArtificerFeatures
from CharacterContent.Items import Armor, Weapons
from CharacterContent.Items import Packs
from CharacterContent.Spells.SpellLists import (
    ArtificerLevel1Spells,
    ArtificerLevel2Spells,
    ArtificerLevel3Spells,
    ArtificerLevel4Spells,
    ArtificerLevel5Spells,
)
from Model.CharacterSources import SpellSource
from CharacterContent.Spells import Lists
from Model.Content.SpellList import SpellPick

# Artificer is a half-caster whose spell slots never exceed 5th level.
ArtificerSpellsUpTo2: TypeAlias = ArtificerLevel1Spells | ArtificerLevel2Spells

ArtificerSpellsUpTo3: TypeAlias = ArtificerSpellsUpTo2 | ArtificerLevel3Spells

ArtificerSpellsUpTo4: TypeAlias = ArtificerSpellsUpTo3 | ArtificerLevel4Spells

ArtificerSpellsUpTo5: TypeAlias = ArtificerSpellsUpTo4 | ArtificerLevel5Spells


@attr.dataclass
class ArtificerLevel1(ClassBuilder.BaseClassLevel1):
    cantrip_1: Annotated[SpellPick, Lists.ARTIFICER[0]]
    cantrip_2: Annotated[SpellPick, Lists.ARTIFICER[0]]
    spell_1: Annotated[SpellPick, Lists.ARTIFICER[1]]
    spell_2: Annotated[SpellPick, Lists.ARTIFICER[1]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ArtificerFeatures.Spellcasting())
        data.add_feature(ArtificerFeatures.TinkersMagic())
        data.add_cantrip(self.cantrip_1, source=SpellSource.CHOSEN)
        data.add_cantrip(self.cantrip_2, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class ArtificerLevel2(ClassBuilder.BaseClassLevel2):
    spell: Annotated[SpellPick, Lists.ARTIFICER[1]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ArtificerFeatures.ReplicateMagicItem())
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ArtificerLevel3(ClassBuilder.BaseClassLevel3):
    spell: Annotated[SpellPick, Lists.ARTIFICER[1]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ArtificerLevel4(ClassBuilder.BaseClassLevel4):
    general_feat: GeneralFeats.GeneralFeat
    spell: Annotated[SpellPick, Lists.ARTIFICER[1]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ArtificerLevel5(ClassBuilder.BaseClassLevel5):
    spell: Annotated[SpellPick, Lists.ARTIFICER.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ArtificerLevel6(ClassBuilder.BaseClassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ArtificerFeatures.MagicItemTinker(),
            extends=ArtificerFeatures.ReplicateMagicItem,
        )


@attr.dataclass
class ArtificerLevel7(ClassBuilder.BaseClassLevel7):
    spell: Annotated[SpellPick, Lists.ARTIFICER.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ArtificerFeatures.FlashofGenius())
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ArtificerLevel8(ClassBuilder.BaseClassLevel8):
    general_feat: GeneralFeats.GeneralFeat

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class ArtificerLevel9(ClassBuilder.BaseClassLevel9):
    spell_1: Annotated[SpellPick, Lists.ARTIFICER.up_to(3)]
    spell_2: Annotated[SpellPick, Lists.ARTIFICER.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class ArtificerLevel10(ClassBuilder.BaseClassLevel10):
    cantrip: Annotated[SpellPick, Lists.ARTIFICER[0]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ArtificerFeatures.MagicItemAdept())
        data.add_cantrip(self.cantrip, source=SpellSource.CHOSEN)


@attr.dataclass
class ArtificerLevel11(ClassBuilder.BaseClassLevel11):
    spell: Annotated[SpellPick, Lists.ARTIFICER.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ArtificerFeatures.SpellStoringItem())
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ArtificerLevel12(ClassBuilder.BaseClassLevel12):
    general_feat: GeneralFeats.GeneralFeat

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class ArtificerLevel13(ClassBuilder.BaseClassLevel13):
    spell: Annotated[SpellPick, Lists.ARTIFICER.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ArtificerLevel14(ClassBuilder.BaseClassLevel14):
    cantrip: Annotated[SpellPick, Lists.ARTIFICER[0]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ArtificerFeatures.AdvancedArtifice(),
            extends=ArtificerFeatures.FlashofGenius,
        )
        data.add_cantrip(self.cantrip, source=SpellSource.CHOSEN)


@attr.dataclass
class ArtificerLevel15(ClassBuilder.BaseClassLevel15):
    spell: Annotated[SpellPick, Lists.ARTIFICER.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ArtificerLevel16(ClassBuilder.BaseClassLevel16):
    general_feat: GeneralFeats.GeneralFeat

    def add_features(self, data: Grants) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class ArtificerLevel17(ClassBuilder.BaseClassLevel17):
    spell_1: Annotated[SpellPick, Lists.ARTIFICER.up_to(5)]
    spell_2: Annotated[SpellPick, Lists.ARTIFICER.up_to(5)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class ArtificerLevel18(ClassBuilder.BaseClassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ArtificerFeatures.MagicItemMaster())


@attr.dataclass
class ArtificerLevel19(ClassBuilder.BaseClassLevel19):
    epic_boon: EpicBoon.EpicBoon
    spell: Annotated[SpellPick, Lists.ARTIFICER.up_to(5)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(self.epic_boon)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ArtificerLevel20(ClassBuilder.BaseClassLevel20):

    def add_features(self, data: Grants) -> None:
        data.add_feature(
            ArtificerFeatures.SoulOfArtifice(), extends=ArtificerFeatures.FlashofGenius
        )


class ArtificerCustomStarterClassArgs(ClassBuilder.CustomStarterClassArgs):
    def __init__(
        self,
        subclass: str,
        skills: list[Skill],
    ):
        super().__init__(
            base_class=CharacterClass.ARTIFICER,
            subclass=subclass,
            default_equipment=[
                Armor.StuddedLeatherArmor(),
                Weapons.Dagger(),
            ],
            skills=skills,
            armor_proficiencies=[
                Definitions.ArmorType.LIGHT,
                Definitions.ArmorType.MEDIUM,
                Definitions.ArmorType.SHIELD,
            ],
            weapon_proficiencies=[Weapons.WeaponProficiency.SIMPLE],
            spell_casting_ability=Ability.INTELLIGENCE,
            caster_type=SpellSlots.CasterType.HALF_CASTER,
            default_pack=Packs.DungeoneersPack(),
        )


class ArtificerMulticlassBuilder(ClassBuilder.MulticlassBuilder):

    def __init__(
        self,
        artificer_level_features: ClassBuilder.BaseClassLevelFeatures,
        artificer_level: int,
        subclass: str,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        self.subclass = subclass
        super().__init__(
            base_class=CharacterClass.ARTIFICER,
            base_class_level_features=artificer_level_features,
            base_class_level=artificer_level,
            subclass=subclass,
            replace_spells=replace_spells,
            spell_casting_ability=Ability.INTELLIGENCE,
            caster_type=SpellSlots.CasterType.HALF_CASTER,
        )
