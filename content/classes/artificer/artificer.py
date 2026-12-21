from typing import Annotated, Optional

import attr

from rules.armor import ArmorType
from engine.character.grants import Grants
from content.classes import class_builder
from rules.classes import CharacterClass
from rules.abilities import Skill
from content.feats import epic_boons, general_feats
from content.classes.artificer import artificer_features
from content.items import armor, weapons, packs
from engine.character.character_sources import SpellSource
from content.spells import lists
from engine.spells.spell_list import SpellPick

# Artificer is a half-caster whose spell slots never exceed 5th level.


@attr.dataclass
class ArtificerLevel1(class_builder.BaseClassLevel1):
    cantrip_1: Annotated[SpellPick, lists.ARTIFICER[0]]
    cantrip_2: Annotated[SpellPick, lists.ARTIFICER[0]]
    spell_1: Annotated[SpellPick, lists.ARTIFICER[1]]
    spell_2: Annotated[SpellPick, lists.ARTIFICER[1]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(artificer_features.Spellcasting())
        data.add_feature(artificer_features.TinkersMagic())
        data.add_cantrip(self.cantrip_1, source=SpellSource.CHOSEN)
        data.add_cantrip(self.cantrip_2, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class ArtificerLevel2(class_builder.BaseClassLevel2):
    spell: Annotated[SpellPick, lists.ARTIFICER[1]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(artificer_features.ReplicateMagicItem())
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ArtificerLevel3(class_builder.BaseClassLevel3):
    spell: Annotated[SpellPick, lists.ARTIFICER[1]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ArtificerLevel4(class_builder.BaseClassLevel4):
    general_feat: general_feats.GeneralFeat
    spell: Annotated[SpellPick, lists.ARTIFICER[1]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ArtificerLevel5(class_builder.BaseClassLevel5):
    spell: Annotated[SpellPick, lists.ARTIFICER.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ArtificerLevel6(class_builder.BaseClassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            artificer_features.MagicItemTinker(),
            extends=artificer_features.ReplicateMagicItem,
        )


@attr.dataclass
class ArtificerLevel7(class_builder.BaseClassLevel7):
    spell: Annotated[SpellPick, lists.ARTIFICER.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(artificer_features.FlashofGenius())
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ArtificerLevel8(class_builder.BaseClassLevel8):
    general_feat: general_feats.GeneralFeat

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class ArtificerLevel9(class_builder.BaseClassLevel9):
    spell_1: Annotated[SpellPick, lists.ARTIFICER.up_to(3)]
    spell_2: Annotated[SpellPick, lists.ARTIFICER.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class ArtificerLevel10(class_builder.BaseClassLevel10):
    cantrip: Annotated[SpellPick, lists.ARTIFICER[0]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(artificer_features.MagicItemAdept())
        data.add_cantrip(self.cantrip, source=SpellSource.CHOSEN)


@attr.dataclass
class ArtificerLevel11(class_builder.BaseClassLevel11):
    spell: Annotated[SpellPick, lists.ARTIFICER.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(artificer_features.SpellStoringItem())
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ArtificerLevel12(class_builder.BaseClassLevel12):
    general_feat: general_feats.GeneralFeat

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class ArtificerLevel13(class_builder.BaseClassLevel13):
    spell: Annotated[SpellPick, lists.ARTIFICER.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ArtificerLevel14(class_builder.BaseClassLevel14):
    cantrip: Annotated[SpellPick, lists.ARTIFICER[0]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            artificer_features.AdvancedArtifice(),
            extends=artificer_features.FlashofGenius,
        )
        data.add_cantrip(self.cantrip, source=SpellSource.CHOSEN)


@attr.dataclass
class ArtificerLevel15(class_builder.BaseClassLevel15):
    spell: Annotated[SpellPick, lists.ARTIFICER.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ArtificerLevel16(class_builder.BaseClassLevel16):
    general_feat: general_feats.GeneralFeat

    def add_features(self, data: Grants) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class ArtificerLevel17(class_builder.BaseClassLevel17):
    spell_1: Annotated[SpellPick, lists.ARTIFICER.up_to(5)]
    spell_2: Annotated[SpellPick, lists.ARTIFICER.up_to(5)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class ArtificerLevel18(class_builder.BaseClassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(artificer_features.MagicItemMaster())


@attr.dataclass
class ArtificerLevel19(class_builder.BaseClassLevel19):
    epic_boon: epic_boons.EpicBoon
    spell: Annotated[SpellPick, lists.ARTIFICER.up_to(5)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(self.epic_boon)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ArtificerLevel20(class_builder.BaseClassLevel20):

    def add_features(self, data: Grants) -> None:
        data.add_feature(
            artificer_features.SoulOfArtifice(),
            extends=artificer_features.FlashofGenius,
        )


class ArtificerCustomStarterClassArgs(class_builder.CustomStarterClassArgs):
    def __init__(
        self,
        subclass: str,
        skills: list[Skill],
    ):
        super().__init__(
            base_class=CharacterClass.ARTIFICER,
            subclass=subclass,
            default_equipment=[
                armor.StuddedLeatherArmor(),
                weapons.Dagger(),
            ],
            skills=skills,
            armor_proficiencies=[
                ArmorType.LIGHT,
                ArmorType.MEDIUM,
                ArmorType.SHIELD,
            ],
            weapon_proficiencies=[weapons.WeaponProficiency.SIMPLE],
            default_pack=packs.DungeoneersPack(),
        )


class ArtificerMulticlassBuilder(class_builder.MulticlassBuilder):

    def __init__(
        self,
        artificer_level_features: class_builder.BaseClassLevelFeatures,
        artificer_level: int,
        subclass: str,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            base_class=CharacterClass.ARTIFICER,
            base_class_level_features=artificer_level_features,
            base_class_level=artificer_level,
            subclass=subclass,
            replace_spells=replace_spells,
        )


CLASS = class_builder.ClassEntry(
    character_class=CharacterClass.ARTIFICER,
    args_class=ArtificerCustomStarterClassArgs,
    levels={
        1: ArtificerLevel1,
        2: ArtificerLevel2,
        3: ArtificerLevel3,
        4: ArtificerLevel4,
        5: ArtificerLevel5,
        6: ArtificerLevel6,
        7: ArtificerLevel7,
        8: ArtificerLevel8,
        9: ArtificerLevel9,
        10: ArtificerLevel10,
        11: ArtificerLevel11,
        12: ArtificerLevel12,
        13: ArtificerLevel13,
        14: ArtificerLevel14,
        15: ArtificerLevel15,
        16: ArtificerLevel16,
        17: ArtificerLevel17,
        18: ArtificerLevel18,
        19: ArtificerLevel19,
        20: ArtificerLevel20,
    },
)
