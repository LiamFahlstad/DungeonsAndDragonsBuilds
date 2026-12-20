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
from character_content.features.class_features import spell_slots
from character_content.items import armor, weapons
from character_content.items import packs
from character_content.features.class_features.rogue import rogue_features
from model.content.spell_list import SpellPick


@attr.dataclass
class RogueLevel1(class_builder.BaseClassLevel1):
    skill_expertise_1: Definitions.Skill
    skill_expertise_2: Definitions.Skill
    weapon_mastery_1: weapons.AbstractWeapon
    weapon_mastery_2: weapons.AbstractWeapon

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_weapon_mastery(self.weapon_mastery_1)
        data.add_weapon_mastery(self.weapon_mastery_2)

        data.add_feature(
            rogue_features.Expertise(self.skill_expertise_1, self.skill_expertise_2)
        )
        data.add_feature(rogue_features.SneakAttack())
        data.add_feature(rogue_features.ThievesCant())
        data.add_feature(rogue_features.WeaponMastery())


@attr.dataclass
class RogueLevel2(class_builder.BaseClassLevel2):

    def add_features(self, data: Grants) -> None:
        data.add_feature(rogue_features.CunningAction())


@attr.dataclass
class RogueLevel3(class_builder.BaseClassLevel3):

    def add_features(self, data: Grants) -> None:
        data.add_feature(rogue_features.SteadyAim())


@attr.dataclass
class RogueLevel4(class_builder.BaseClassLevel4):
    general_feat: general_feats.GeneralFeat

    def add_features(self, data: Grants) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class RogueLevel5(class_builder.BaseClassLevel5):

    def add_features(self, data: Grants) -> None:
        data.add_feature(
            rogue_features.CunningStrike(), extends=rogue_features.SneakAttack
        )
        data.add_feature(rogue_features.UncannyDodge())


@attr.dataclass
class RogueLevel6(class_builder.BaseClassLevel6):
    skill_expertise_1: Definitions.Skill
    skill_expertise_2: Definitions.Skill

    def add_features(self, data: Grants) -> None:
        data.add_feature(
            rogue_features.Expertise(self.skill_expertise_1, self.skill_expertise_2)
        )


@attr.dataclass
class RogueLevel7(class_builder.BaseClassLevel7):

    def add_features(self, data: Grants) -> None:
        data.add_feature(rogue_features.Evasion())
        data.add_feature(rogue_features.ReliableTalent())


@attr.dataclass
class RogueLevel8(class_builder.BaseClassLevel8):
    general_feat: general_feats.GeneralFeat

    def add_features(self, data: Grants) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class RogueLevel9(class_builder.BaseClassLevel9):

    def add_features(self, data: Grants) -> None:
        pass


@attr.dataclass
class RogueLevel10(class_builder.BaseClassLevel10):
    general_feat: general_feats.GeneralFeat

    def add_features(self, data: Grants) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class RogueLevel11(class_builder.BaseClassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            rogue_features.ImprovedCunningStrike(), extends=rogue_features.SneakAttack
        )


@attr.dataclass
class RogueLevel12(class_builder.BaseClassLevel12):
    general_feat: general_feats.GeneralFeat

    def add_features(self, data: Grants) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class RogueLevel13(class_builder.BaseClassLevel13):

    def add_features(self, data: Grants) -> None:
        pass


@attr.dataclass
class RogueLevel14(class_builder.BaseClassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            rogue_features.DeviousStrikes(), extends=rogue_features.SneakAttack
        )


@attr.dataclass
class RogueLevel15(class_builder.BaseClassLevel15):

    def add_features(self, data: Grants) -> None:
        data.add_feature(rogue_features.SlipperyMind())


@attr.dataclass
class RogueLevel16(class_builder.BaseClassLevel16):
    general_feat: general_feats.GeneralFeat

    def add_features(self, data: Grants) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class RogueLevel17(class_builder.BaseClassLevel17):

    def add_features(self, data: Grants) -> None:
        pass


@attr.dataclass
class RogueLevel18(class_builder.BaseClassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(rogue_features.Elusive())


@attr.dataclass
class RogueLevel19(class_builder.BaseClassLevel19):
    epic_boon: epic_boons.EpicBoon

    def add_features(self, data: Grants) -> None:
        data.add_feature(self.epic_boon)


@attr.dataclass
class RogueLevel20(class_builder.BaseClassLevel20):

    def add_features(self, data: Grants) -> None:
        data.add_feature(rogue_features.StrokeOfLuck())


class RogueCustomStarterClassArgs(class_builder.CustomStarterClassArgs):
    def __init__(
        self,
        subclass: str,
        skills: list[Skill],
        caster_type: Optional[spell_slots.CasterType] = None,
    ):
        super().__init__(
            base_class=CharacterClass.ROGUE,
            subclass=subclass,
            default_equipment=[
                weapons.Shortsword(),
                weapons.Dagger(),
                weapons.Scimitar(),
                armor.LeatherArmor(),
            ],
            skills=skills,
            armor_proficiencies=[
                Definitions.ArmorType.LIGHT,
            ],
            weapon_proficiencies=[
                weapons.WeaponProficiency.SIMPLE,
                weapons.WeaponProficiency.MARTIAL_FINESSE_OR_LIGHT,
            ],
            caster_type=caster_type,
            default_pack=packs.BurglarsPack(),
        )


class RogueMulticlassBuilder(class_builder.MulticlassBuilder):

    def __init__(
        self,
        rogue_level_features: class_builder.BaseClassLevelFeatures,
        rogue_level: int,
        subclass: str,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
        caster_type: Optional[spell_slots.CasterType] = None,
    ):
        super().__init__(
            base_class=CharacterClass.ROGUE,
            base_class_level_features=rogue_level_features,
            base_class_level=rogue_level,
            subclass=subclass,
            replace_spells=replace_spells,
            caster_type=caster_type,
        )
