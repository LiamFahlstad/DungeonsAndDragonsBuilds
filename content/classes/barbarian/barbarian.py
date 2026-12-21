from typing import Optional

import attr

from rules.armor import ArmorType
from content.classes import class_builder
from engine.character.grants import Grants
from rules.classes import CharacterClass
from rules.abilities import Skill
from content.feats import epic_boons, general_feats
from content.items import weapons, packs
from content.classes.barbarian import barbarian_features
from engine.spells.spell_list import SpellPick


@attr.dataclass
class BarbarianLevel1(class_builder.BaseClassLevel1):
    weapon_mastery_1: weapons.AbstractWeapon
    weapon_mastery_2: weapons.AbstractWeapon

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_weapon_mastery(self.weapon_mastery_1)
        data.add_weapon_mastery(self.weapon_mastery_2)

        data.add_feature(barbarian_features.Rage())
        # Its AC formula only applies while no armor is worn (a Shield is
        # fine), so it's granted unconditionally - the gear isn't known yet.
        data.add_feature(barbarian_features.UnarmoredDefense())
        data.add_feature(barbarian_features.UnarmoredDefenseText())
        data.add_feature(barbarian_features.WeaponMastery())


@attr.dataclass
class BarbarianLevel2(class_builder.BaseClassLevel2):

    def add_features(self, data: Grants) -> None:
        data.add_feature(barbarian_features.DangerSenseText())
        data.add_feature(barbarian_features.DangerSense())
        data.add_feature(barbarian_features.RecklessAttack())


@attr.dataclass
class BarbarianLevel3(class_builder.BaseClassLevel3):
    skill_proficiency: Skill

    def add_features(self, data: Grants) -> None:
        data.add_feature(
            barbarian_features.PrimalKnowledgeSkillProficiency(self.skill_proficiency)
        )
        data.add_feature(barbarian_features.PrimalKnowledge())


@attr.dataclass
class BarbarianLevel4(class_builder.BaseClassLevel4):
    general_feat: general_feats.GeneralFeat

    def add_features(self, data: Grants) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class BarbarianLevel5(class_builder.BaseClassLevel5):

    def add_features(self, data: Grants) -> None:
        data.add_feature(
            barbarian_features.FastMovement(),
            extends=barbarian_features.UnarmoredDefenseText,
        )
        data.add_feature(barbarian_features.FastMovementBonus())
        data.add_feature(barbarian_features.ExtraAttack())


@attr.dataclass
class BarbarianLevel6(class_builder.BaseClassLevel6):

    def add_features(self, data: Grants) -> None:
        pass


@attr.dataclass
class BarbarianLevel7(class_builder.BaseClassLevel7):

    def add_features(self, data: Grants) -> None:
        data.add_feature(barbarian_features.FeralInstinct())
        data.add_feature(
            barbarian_features.InstinctivePounce(), extends=barbarian_features.Rage
        )


@attr.dataclass
class BarbarianLevel8(class_builder.BaseClassLevel8):
    general_feat: general_feats.GeneralFeat

    def add_features(self, data: Grants) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class BarbarianLevel9(class_builder.BaseClassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            barbarian_features.BrutalStrike(), extends=barbarian_features.RecklessAttack
        )


@attr.dataclass
class BarbarianLevel10(class_builder.BaseClassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        pass


@attr.dataclass
class BarbarianLevel11(class_builder.BaseClassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            barbarian_features.RelentlessRage(), extends=barbarian_features.Rage
        )


@attr.dataclass
class BarbarianLevel12(class_builder.BaseClassLevel12):
    general_feat: general_feats.GeneralFeat

    def add_features(self, data: Grants) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class BarbarianLevel13(class_builder.BaseClassLevel13):

    def add_features(self, data: Grants) -> None:
        data.add_feature(
            barbarian_features.ImprovedBrutalStrikeLevel13(),
            extends=barbarian_features.RecklessAttack,
        )


@attr.dataclass
class BarbarianLevel14(class_builder.BaseClassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        pass


@attr.dataclass
class BarbarianLevel15(class_builder.BaseClassLevel15):

    def add_features(self, data: Grants) -> None:
        data.add_feature(
            barbarian_features.PersistentRage(), extends=barbarian_features.Rage
        )


@attr.dataclass
class BarbarianLevel16(class_builder.BaseClassLevel16):
    general_feat: general_feats.GeneralFeat

    def add_features(self, data: Grants) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class BarbarianLevel17(class_builder.BaseClassLevel17):

    def add_features(self, data: Grants) -> None:
        data.add_feature(
            barbarian_features.ImprovedBrutalStrikeLevel17(),
            extends=barbarian_features.RecklessAttack,
        )


@attr.dataclass
class BarbarianLevel18(class_builder.BaseClassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(barbarian_features.IndomitableMight())


@attr.dataclass
class BarbarianLevel19(class_builder.BaseClassLevel19):
    epic_boon: epic_boons.EpicBoon

    def add_features(self, data: Grants) -> None:
        data.add_feature(self.epic_boon)


@attr.dataclass
class BarbarianLevel20(class_builder.BaseClassLevel20):

    def add_features(self, data: Grants) -> None:
        data.add_feature(barbarian_features.PrimalChampion())


class BarbarianCustomStarterClassArgs(class_builder.CustomStarterClassArgs):
    def __init__(
        self,
        subclass: str,
        skills: list[Skill],
    ):
        super().__init__(
            base_class=CharacterClass.BARBARIAN,
            subclass=subclass,
            default_equipment=[
                weapons.UnarmedStrike(),
                weapons.Greataxe(),
            ],
            skills=skills,
            armor_proficiencies=[
                ArmorType.LIGHT,
                ArmorType.MEDIUM,
                ArmorType.SHIELD,
            ],
            weapon_proficiencies=[
                weapons.WeaponProficiency.SIMPLE,
                weapons.WeaponProficiency.MARTIAL,
            ],
            default_pack=packs.ExplorersPack(),
        )


class BarbarianMulticlassBuilder(class_builder.MulticlassBuilder):

    def __init__(
        self,
        barbarian_level_features: class_builder.BaseClassLevelFeatures,
        barbarian_level: int,
        subclass: str,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            base_class=CharacterClass.BARBARIAN,
            base_class_level_features=barbarian_level_features,
            base_class_level=barbarian_level,
            subclass=subclass,
            replace_spells=replace_spells,
        )


CLASS = class_builder.ClassEntry(
    character_class=CharacterClass.BARBARIAN,
    args_class=BarbarianCustomStarterClassArgs,
    levels={
        1: BarbarianLevel1,
        2: BarbarianLevel2,
        3: BarbarianLevel3,
        4: BarbarianLevel4,
        5: BarbarianLevel5,
        6: BarbarianLevel6,
        7: BarbarianLevel7,
        8: BarbarianLevel8,
        9: BarbarianLevel9,
        10: BarbarianLevel10,
        11: BarbarianLevel11,
        12: BarbarianLevel12,
        13: BarbarianLevel13,
        14: BarbarianLevel14,
        15: BarbarianLevel15,
        16: BarbarianLevel16,
        17: BarbarianLevel17,
        18: BarbarianLevel18,
        19: BarbarianLevel19,
        20: BarbarianLevel20,
    },
)
