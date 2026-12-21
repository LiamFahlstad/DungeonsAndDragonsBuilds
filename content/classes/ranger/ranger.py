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
from content.classes.ranger import ranger_features
from engine.character.character_sources import SpellSource
from content.spells import lists, spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class RangerLevel1(class_builder.BaseClassLevel1):
    weapon_mastery_1: weapons.AbstractWeapon
    weapon_mastery_2: weapons.AbstractWeapon
    spell_1: Annotated[SpellPick, lists.RANGER[1]]
    spell_2: Annotated[SpellPick, lists.RANGER[1]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_weapon_mastery(self.weapon_mastery_1)
        data.add_weapon_mastery(self.weapon_mastery_2)

        data.add_feature(ranger_features.Spellcasting())
        data.add_feature(ranger_features.ReplacingWeaponMasteries())
        data.add_feature(ranger_features.FavoredEnemy())

        # Add/Change prepared spells:
        data.add_spell(Spells.HuntersMark)
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class RangerLevel2(class_builder.BaseClassLevel2):
    skill_expertise: Skill
    fighting_style: fighting_styles.FightingStyle
    spell: Annotated[SpellPick, lists.RANGER[1]]

    def add_features(self, data: Grants) -> None:
        data.add_feature(ranger_features.DeftExplorerLanguages())
        data.add_feature(ranger_features.DeftExplorerExpertise(self.skill_expertise))
        data.add_fighting_style(self.fighting_style)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RangerLevel3(class_builder.BaseClassLevel3):
    spell: Annotated[SpellPick, lists.RANGER[1]]

    def add_features(self, data: Grants) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RangerLevel4(class_builder.BaseClassLevel4):
    general_feat: general_feats.GeneralFeat
    spell: Annotated[SpellPick, lists.RANGER[1]]

    def add_features(self, data: Grants) -> None:

        self.general_feat.grant_to(data)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RangerLevel5(class_builder.BaseClassLevel5):
    spell: Annotated[SpellPick, lists.RANGER.up_to(2)]

    def add_features(self, data: Grants) -> None:
        data.add_feature(ranger_features.ExtraAttack())
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RangerLevel6(class_builder.BaseClassLevel6):

    def add_features(self, data: Grants) -> None:
        data.add_feature(ranger_features.Roving())


@attr.dataclass
class RangerLevel7(class_builder.BaseClassLevel7):
    spell: Annotated[SpellPick, lists.RANGER.up_to(2)]

    def add_features(self, data: Grants) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RangerLevel8(class_builder.BaseClassLevel8):
    general_feat: general_feats.GeneralFeat

    def add_features(self, data: Grants) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class RangerLevel9(class_builder.BaseClassLevel9):
    skill_expertise_1: Skill
    skill_expertise_2: Skill
    spell_1: Annotated[SpellPick, lists.RANGER.up_to(3)]
    spell_2: Annotated[SpellPick, lists.RANGER.up_to(3)]

    def add_features(self, data: Grants) -> None:
        data.add_feature(
            ranger_features.Expertise(self.skill_expertise_1, self.skill_expertise_2)
        )
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class RangerLevel10(class_builder.BaseClassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ranger_features.Tireless())


@attr.dataclass
class RangerLevel11(class_builder.BaseClassLevel11):
    spell: Annotated[SpellPick, lists.RANGER.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RangerLevel12(class_builder.BaseClassLevel12):
    general_feat: general_feats.GeneralFeat

    def add_features(self, data: Grants) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class RangerLevel13(class_builder.BaseClassLevel13):
    spell: Annotated[SpellPick, lists.RANGER.up_to(4)]

    def add_features(self, data: Grants) -> None:
        data.add_feature(
            ranger_features.RelentlessHunter(), extends=ranger_features.FavoredEnemy
        )
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RangerLevel14(class_builder.BaseClassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ranger_features.NaturesVeil())


@attr.dataclass
class RangerLevel15(class_builder.BaseClassLevel15):
    spell: Annotated[SpellPick, lists.RANGER.up_to(4)]

    def add_features(self, data: Grants) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RangerLevel16(class_builder.BaseClassLevel16):
    general_feat: general_feats.GeneralFeat

    def add_features(self, data: Grants) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class RangerLevel17(class_builder.BaseClassLevel17):
    spell_1: Annotated[SpellPick, lists.RANGER.up_to(5)]
    spell_2: Annotated[SpellPick, lists.RANGER.up_to(5)]

    def add_features(self, data: Grants) -> None:
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)
        data.add_feature(
            ranger_features.PreciseHunter(), extends=ranger_features.FavoredEnemy
        )


@attr.dataclass
class RangerLevel18(class_builder.BaseClassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ranger_features.FeralSenses())


@attr.dataclass
class RangerLevel19(class_builder.BaseClassLevel19):
    epic_boon: epic_boons.EpicBoon
    spell: Annotated[SpellPick, lists.RANGER.up_to(5)]

    def add_features(self, data: Grants) -> None:
        data.add_feature(self.epic_boon)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RangerLevel20(class_builder.BaseClassLevel20):

    def add_features(self, data: Grants) -> None:
        data.add_feature(
            ranger_features.FoeSlayer(), extends=ranger_features.FavoredEnemy
        )


class RangerCustomStarterClassArgs(class_builder.CustomStarterClassArgs):
    def __init__(
        self,
        subclass: str,
        skills: list[Skill],
    ):
        super().__init__(
            base_class=CharacterClass.RANGER,
            subclass=subclass,
            default_equipment=[
                armor.StuddedLeatherArmor(),
                weapons.Scimitar(),
                weapons.Shortsword(),
                weapons.Longbow(),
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


class RangerMulticlassBuilder(class_builder.MulticlassBuilder):

    def __init__(
        self,
        ranger_level_features: class_builder.BaseClassLevelFeatures,
        ranger_level: int,
        subclass: str,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            base_class=CharacterClass.RANGER,
            base_class_level_features=ranger_level_features,
            base_class_level=ranger_level,
            subclass=subclass,
            replace_spells=replace_spells,
        )


CLASS = class_builder.ClassEntry(
    character_class=CharacterClass.RANGER,
    args_class=RangerCustomStarterClassArgs,
    levels={
        1: RangerLevel1,
        2: RangerLevel2,
        3: RangerLevel3,
        4: RangerLevel4,
        5: RangerLevel5,
        6: RangerLevel6,
        7: RangerLevel7,
        8: RangerLevel8,
        9: RangerLevel9,
        10: RangerLevel10,
        11: RangerLevel11,
        12: RangerLevel12,
        13: RangerLevel13,
        14: RangerLevel14,
        15: RangerLevel15,
        16: RangerLevel16,
        17: RangerLevel17,
        18: RangerLevel18,
        19: RangerLevel19,
        20: RangerLevel20,
    },
)
