from typing import Annotated, Optional

import attr

from rules.armor import ArmorType
from content.classes import class_builder
from engine.character.grants import Grants
from rules.classes import CharacterClass
from rules.abilities import Skill
from content.feats import epic_boons, general_feats
from content.feats import fighting_styles
from content.items import armor, weapons, packs
from content.classes.paladin import paladin_features
from engine.character.character_sources import SpellSource
from content.spells import lists, spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class PaladinLevel1(class_builder.BaseClassLevel1):
    weapon_mastery_1: weapons.AbstractWeapon
    weapon_mastery_2: weapons.AbstractWeapon
    spell_1: Annotated[SpellPick, lists.PALADIN[1]]
    spell_2: Annotated[SpellPick, lists.PALADIN[1]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_weapon_mastery(self.weapon_mastery_1)
        data.add_weapon_mastery(self.weapon_mastery_2)
        data.add_feature(paladin_features.WeaponMastery())

        # Lay on Hands
        data.add_feature(paladin_features.LayOnHands())

        # Add/Change prepared spells:
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class PaladinLevel2(class_builder.BaseClassLevel2):
    fighting_style: fighting_styles.FightingStyle
    spell: Annotated[SpellPick, lists.PALADIN[1]]

    def add_features(self, data: Grants) -> None:

        # Choose one Fighting Style
        data.add_fighting_style(self.fighting_style)

        # Automatic feature
        data.add_feature(paladin_features.PaladinsSmite())

        # Add prepared spells:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class PaladinLevel3(class_builder.BaseClassLevel3):
    spell: Annotated[SpellPick, lists.PALADIN[1]]

    def add_features(self, data: Grants) -> None:
        channel_divinity_feature = paladin_features.ChannelDivinity()
        channel_divinity_feature.add_spell("Divine Sense")
        data.add_feature(channel_divinity_feature)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class PaladinLevel4(class_builder.BaseClassLevel4):
    general_feat: general_feats.GeneralFeat
    spell: Annotated[SpellPick, lists.PALADIN[1]]

    def add_features(self, data: Grants) -> None:
        self.general_feat.grant_to(data)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class PaladinLevel5(class_builder.BaseClassLevel5):
    spell: Annotated[SpellPick, lists.PALADIN.up_to(2)]

    def add_features(self, data: Grants) -> None:
        # Automatic feature
        data.add_feature(paladin_features.ExtraAttack())
        data.add_feature(paladin_features.FaithfulSteed())
        data.add_spell(Spells.FindSteed)

        # Add/Change prepared spells:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class PaladinLevel6(class_builder.BaseClassLevel6):

    def add_features(self, data: Grants) -> None:
        data.add_feature(paladin_features.AuraOfProtection())


@attr.dataclass
class PaladinLevel7(class_builder.BaseClassLevel7):
    spell: Annotated[SpellPick, lists.PALADIN.up_to(2)]

    def add_features(self, data: Grants) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class PaladinLevel8(class_builder.BaseClassLevel8):
    general_feat: general_feats.GeneralFeat

    def add_features(self, data: Grants) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class PaladinLevel9(class_builder.BaseClassLevel9):
    spell_1: Annotated[SpellPick, lists.PALADIN.up_to(3)]
    spell_2: Annotated[SpellPick, lists.PALADIN.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        # Abjure Foes joins Channel Divinity's options here; ChannelDivinity
        # works that out from the Paladin level when it's read.
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class PaladinLevel10(class_builder.BaseClassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            paladin_features.AuraOfCourage(), extends=paladin_features.AuraOfProtection
        )


@attr.dataclass
class PaladinLevel11(class_builder.BaseClassLevel11):
    spell: Annotated[SpellPick, lists.PALADIN.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(paladin_features.RadiantStrikes())
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class PaladinLevel12(class_builder.BaseClassLevel12):
    general_feat: general_feats.GeneralFeat

    def add_features(self, data: Grants) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class PaladinLevel13(class_builder.BaseClassLevel13):
    spell: Annotated[SpellPick, lists.PALADIN.up_to(4)]

    def add_features(self, data: Grants) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class PaladinLevel14(class_builder.BaseClassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            paladin_features.RestoringTouch(), extends=paladin_features.LayOnHands
        )


@attr.dataclass
class PaladinLevel15(class_builder.BaseClassLevel15):
    spell: Annotated[SpellPick, lists.PALADIN.up_to(4)]

    def add_features(self, data: Grants) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class PaladinLevel16(class_builder.BaseClassLevel16):
    general_feat: general_feats.GeneralFeat

    def add_features(self, data: Grants) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class PaladinLevel17(class_builder.BaseClassLevel17):
    spell_1: Annotated[SpellPick, lists.PALADIN.up_to(5)]
    spell_2: Annotated[SpellPick, lists.PALADIN.up_to(5)]

    def add_features(self, data: Grants) -> None:
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class PaladinLevel18(class_builder.BaseClassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            paladin_features.AuraExpansion(), extends=paladin_features.AuraOfProtection
        )


@attr.dataclass
class PaladinLevel19(class_builder.BaseClassLevel19):
    epic_boon: epic_boons.EpicBoon
    spell: Annotated[SpellPick, lists.PALADIN.up_to(5)]

    def add_features(self, data: Grants) -> None:
        data.add_feature(self.epic_boon)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class PaladinLevel20(class_builder.BaseClassLevel20):

    def add_features(self, data: Grants) -> None:
        pass


class PaladinCustomStarterClassArgs(class_builder.CustomStarterClassArgs):
    def __init__(
        self,
        subclass: str,
        skills: list[Skill],
    ):
        super().__init__(
            base_class=CharacterClass.PALADIN,
            subclass=subclass,
            default_equipment=[
                armor.ChainMailArmor(),
                armor.ShieldArmor(),
                weapons.Longsword(),
                weapons.Javelin(),
            ],
            skills=skills,
            armor_proficiencies=[
                ArmorType.LIGHT,
                ArmorType.MEDIUM,
                ArmorType.HEAVY,
                ArmorType.SHIELD,
            ],
            weapon_proficiencies=[
                weapons.WeaponProficiency.SIMPLE,
                weapons.WeaponProficiency.MARTIAL,
            ],
            default_pack=packs.PriestsPack(),
        )


class PaladinMulticlassBuilder(class_builder.MulticlassBuilder):

    def __init__(
        self,
        paladin_level_features: class_builder.BaseClassLevelFeatures,
        paladin_level: int,
        subclass: str,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            base_class=CharacterClass.PALADIN,
            base_class_level_features=paladin_level_features,
            base_class_level=paladin_level,
            subclass=subclass,
            replace_spells=replace_spells,
        )


CLASS = class_builder.ClassEntry(
    character_class=CharacterClass.PALADIN,
    args_class=PaladinCustomStarterClassArgs,
    levels={
        1: PaladinLevel1,
        2: PaladinLevel2,
        3: PaladinLevel3,
        4: PaladinLevel4,
        5: PaladinLevel5,
        6: PaladinLevel6,
        7: PaladinLevel7,
        8: PaladinLevel8,
        9: PaladinLevel9,
        10: PaladinLevel10,
        11: PaladinLevel11,
        12: PaladinLevel12,
        13: PaladinLevel13,
        14: PaladinLevel14,
        15: PaladinLevel15,
        16: PaladinLevel16,
        17: PaladinLevel17,
        18: PaladinLevel18,
        19: PaladinLevel19,
        20: PaladinLevel20,
    },
)
