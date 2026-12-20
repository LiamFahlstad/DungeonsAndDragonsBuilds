from typing import Optional

import attr

import core.definitions as Definitions
from character_content.classes.base_classes import class_builder
from model.grants import Grants
from core.definitions import CharacterClass, Skill
from character_content.features.character_feats import (
    epic_boon as epic_boons,
    general_feats,
)
from character_content.items import armor, weapons
from character_content.items import packs
from character_content.features.class_features import spell_slots
from character_content.features.class_features.fighter import fighter_features
from model.content.fighting_style import FightingStyle
from model.content.spell_list import SpellPick


@attr.dataclass
class FighterLevel1(class_builder.BaseClassLevel1):
    weapon_mastery_1: weapons.AbstractWeapon
    weapon_mastery_2: weapons.AbstractWeapon
    weapon_mastery_3: weapons.AbstractWeapon
    fighting_style: FightingStyle

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_weapon_mastery(self.weapon_mastery_1)
        data.add_weapon_mastery(self.weapon_mastery_2)
        data.add_weapon_mastery(self.weapon_mastery_3)
        data.add_fighting_style(self.fighting_style)

        data.add_feature(fighter_features.SecondWind())
        data.add_feature(fighter_features.FightingStyle())
        data.add_feature(fighter_features.WeaponMastery())


@attr.dataclass
class FighterLevel2(class_builder.BaseClassLevel2):

    def add_features(self, data: Grants) -> None:
        data.add_feature(fighter_features.ActionSurge())
        data.add_feature(
            fighter_features.TacticalMind(), extends=fighter_features.SecondWind
        )


@attr.dataclass
class FighterLevel3(class_builder.BaseClassLevel3):

    def add_features(self, data: Grants) -> None:
        pass


@attr.dataclass
class FighterLevel4(class_builder.BaseClassLevel4):
    general_feat: general_feats.GeneralFeat
    weapon_mastery: weapons.AbstractWeapon

    def add_features(self, data: Grants) -> None:
        data.add_weapon_mastery(self.weapon_mastery)
        self.general_feat.grant_to(data)


@attr.dataclass
class FighterLevel5(class_builder.BaseClassLevel5):

    def add_features(self, data: Grants) -> None:
        data.add_feature(fighter_features.ExtraAttack())
        data.add_feature(
            fighter_features.TacticalShift(), extends=fighter_features.SecondWind
        )


@attr.dataclass
class FighterLevel6(class_builder.BaseClassLevel6):
    general_feat: general_feats.GeneralFeat

    def add_features(self, data: Grants) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class FighterLevel7(class_builder.BaseClassLevel7):

    def add_features(self, data: Grants) -> None:
        pass


@attr.dataclass
class FighterLevel8(class_builder.BaseClassLevel8):
    general_feat: general_feats.GeneralFeat

    def add_features(self, data: Grants) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class FighterLevel9(class_builder.BaseClassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(fighter_features.Indomitable())
        data.add_feature(
            fighter_features.TacticalMaster(), extends=fighter_features.WeaponMastery
        )


@attr.dataclass
class FighterLevel10(class_builder.BaseClassLevel10):
    weapon_mastery: weapons.AbstractWeapon

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_weapon_mastery(self.weapon_mastery)


@attr.dataclass
class FighterLevel11(class_builder.BaseClassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            fighter_features.TwoExtraAttacks(), extends=fighter_features.ExtraAttack
        )


@attr.dataclass
class FighterLevel12(class_builder.BaseClassLevel12):
    general_feat: general_feats.GeneralFeat

    def add_features(self, data: Grants) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class FighterLevel13(class_builder.BaseClassLevel13):

    def add_features(self, data: Grants) -> None:
        data.add_feature(fighter_features.StudiedAttacks())


@attr.dataclass
class FighterLevel14(class_builder.BaseClassLevel14):
    general_feat: general_feats.GeneralFeat

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class FighterLevel15(class_builder.BaseClassLevel15):

    def add_features(self, data: Grants) -> None:
        pass


@attr.dataclass
class FighterLevel16(class_builder.BaseClassLevel16):
    general_feat: general_feats.GeneralFeat
    weapon_mastery: weapons.AbstractWeapon

    def add_features(self, data: Grants) -> None:
        data.add_weapon_mastery(self.weapon_mastery)
        self.general_feat.grant_to(data)


@attr.dataclass
class FighterLevel17(class_builder.BaseClassLevel17):

    def add_features(self, data: Grants) -> None:
        pass


@attr.dataclass
class FighterLevel18(class_builder.BaseClassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        pass


@attr.dataclass
class FighterLevel19(class_builder.BaseClassLevel19):
    epic_boon: epic_boons.EpicBoon

    def add_features(self, data: Grants) -> None:
        data.add_feature(self.epic_boon)


@attr.dataclass
class FighterLevel20(class_builder.BaseClassLevel20):

    def add_features(self, data: Grants) -> None:
        data.add_feature(
            fighter_features.ThreeExtraAttacks(), extends=fighter_features.ExtraAttack
        )


class FighterCustomStarterClassArgs(class_builder.CustomStarterClassArgs):
    def __init__(
        self,
        subclass: str,
        skills: list[Skill],
        caster_type: Optional[spell_slots.CasterType] = None,
    ):
        super().__init__(
            base_class=CharacterClass.FIGHTER,
            subclass=subclass,
            default_equipment=[
                weapons.Greatsword(),
                weapons.Flail(),
                armor.ChainMailArmor(),
                armor.ShieldArmor(),
            ],
            skills=skills,
            armor_proficiencies=[
                Definitions.ArmorType.LIGHT,
                Definitions.ArmorType.MEDIUM,
                Definitions.ArmorType.HEAVY,
                Definitions.ArmorType.SHIELD,
            ],
            weapon_proficiencies=[
                weapons.WeaponProficiency.SIMPLE,
                weapons.WeaponProficiency.MARTIAL,
            ],
            caster_type=caster_type,
            default_pack=packs.DungeoneersPack(),
        )


class FighterMulticlassBuilder(class_builder.MulticlassBuilder):

    def __init__(
        self,
        fighter_level_features: class_builder.BaseClassLevelFeatures,
        fighter_level: int,
        subclass: str,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
        caster_type: Optional[spell_slots.CasterType] = None,
    ):
        super().__init__(
            base_class=CharacterClass.FIGHTER,
            base_class_level_features=fighter_level_features,
            base_class_level=fighter_level,
            subclass=subclass,
            replace_spells=replace_spells,
            caster_type=caster_type,
        )
