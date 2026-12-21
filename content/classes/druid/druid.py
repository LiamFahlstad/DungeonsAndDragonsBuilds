from typing import Annotated, Optional

import attr

from rules.armor import ArmorType
from content.classes import class_builder
from engine.character.character_sources import SpellSource
from rules.classes import CharacterClass
from rules.abilities import Skill
from content.feats import epic_boons, general_feats
from content.items import armor, weapons, packs
from content.classes.druid import druid_features
from engine.character.grants import Grants
from engine.character.feature_grants import IfParentMissing
from content.spells import lists
from engine.spells.spell_list import SpellPick


@attr.dataclass
class PotentSpellcastingChoice:
    pass


@attr.dataclass
class PrimalStrikeChoice:
    pass


@attr.dataclass
class DruidLevel1(class_builder.BaseClassLevel1):
    cantrip_1: Annotated[SpellPick, lists.DRUID[0]]
    cantrip_2: Annotated[SpellPick, lists.DRUID[0]]
    spell_1: Annotated[SpellPick, lists.DRUID[1]]
    spell_2: Annotated[SpellPick, lists.DRUID[1]]
    spell_3: Annotated[SpellPick, lists.DRUID[1]]
    spell_4: Annotated[SpellPick, lists.DRUID[1]]
    primal_order: druid_features.PrimalOrderType = (
        druid_features.PrimalOrderType.MAGICIAN
    )

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(druid_features.Spellcasting())
        data.add_feature(druid_features.Druidic())
        data.add_feature(druid_features.PrimalOrder(order=self.primal_order))
        data.add_cantrip(self.cantrip_1, source=SpellSource.CHOSEN)
        data.add_cantrip(self.cantrip_2, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_3, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_4, source=SpellSource.CHOSEN)


@attr.dataclass
class DruidLevel2(class_builder.BaseClassLevel2):
    spell: Annotated[SpellPick, lists.DRUID[1]]
    known_forms: list

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(druid_features.WildShape(known_forms=self.known_forms))
        data.add_feature(
            druid_features.WildCompanion(), extends=druid_features.WildShape
        )
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class DruidLevel3(class_builder.BaseClassLevel3):
    spell: Annotated[SpellPick, lists.DRUID.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class DruidLevel4(class_builder.BaseClassLevel4):
    general_feat: general_feats.GeneralFeat
    cantrip: Annotated[SpellPick, lists.DRUID[0]]
    spell: Annotated[SpellPick, lists.DRUID.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)
        data.add_cantrip(self.cantrip, source=SpellSource.CHOSEN)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class DruidLevel5(class_builder.BaseClassLevel5):
    spell_1: Annotated[SpellPick, lists.DRUID.up_to(3)]
    spell_2: Annotated[SpellPick, lists.DRUID.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            druid_features.WildResurgence(), extends=druid_features.WildShape
        )
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class DruidLevel6(class_builder.BaseClassLevel6):
    spell: Annotated[SpellPick, lists.DRUID.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class DruidLevel7(class_builder.BaseClassLevel7):
    spell: Annotated[SpellPick, lists.DRUID.up_to(4)]
    elemental_fury: PotentSpellcastingChoice | PrimalStrikeChoice

    def add_features(
        self,
        data: Grants,
    ) -> None:
        if isinstance(self.elemental_fury, PrimalStrikeChoice):
            data.add_feature(druid_features.PrimalStrike())
        else:
            data.add_feature(druid_features.PotentSpellcasting())
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class DruidLevel8(class_builder.BaseClassLevel8):
    general_feat: general_feats.GeneralFeat
    spell: Annotated[SpellPick, lists.DRUID.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class DruidLevel9(class_builder.BaseClassLevel9):
    spell_1: Annotated[SpellPick, lists.DRUID.up_to(5)]
    spell_2: Annotated[SpellPick, lists.DRUID.up_to(5)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class DruidLevel10(class_builder.BaseClassLevel10):
    cantrip: Annotated[SpellPick, lists.DRUID[0]]
    spell: Annotated[SpellPick, lists.DRUID.up_to(5)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_cantrip(self.cantrip, source=SpellSource.CHOSEN)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class DruidLevel11(class_builder.BaseClassLevel11):
    spell: Annotated[SpellPick, lists.DRUID.up_to(6)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class DruidLevel12(class_builder.BaseClassLevel12):
    general_feat: general_feats.GeneralFeat

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class DruidLevel13(class_builder.BaseClassLevel13):
    spell: Annotated[SpellPick, lists.DRUID.up_to(7)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class DruidLevel14(class_builder.BaseClassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        pass


@attr.dataclass
class DruidLevel15(class_builder.BaseClassLevel15):
    spell: Annotated[SpellPick, lists.DRUID.up_to(8)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        # Upgrades whichever Elemental Fury option level 7 granted.
        data.add_feature(
            druid_features.ImprovedPotentSpellcasting(),
            extends=druid_features.PotentSpellcasting,
            if_missing=IfParentMissing.DROP,
        )
        data.add_feature(
            druid_features.ImprovedPrimalStrike(),
            extends=druid_features.PrimalStrike,
            if_missing=IfParentMissing.DROP,
        )
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class DruidLevel16(class_builder.BaseClassLevel16):
    general_feat: general_feats.GeneralFeat

    def add_features(self, data: Grants) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class DruidLevel17(class_builder.BaseClassLevel17):
    spell: Annotated[SpellPick, lists.DRUID.up_to(9)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class DruidLevel18(class_builder.BaseClassLevel18):
    spell: Annotated[SpellPick, lists.DRUID.up_to(9)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(druid_features.BeastSpells(), extends=druid_features.WildShape)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class DruidLevel19(class_builder.BaseClassLevel19):
    epic_boon: epic_boons.EpicBoon
    spell: Annotated[SpellPick, lists.DRUID.up_to(9)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(self.epic_boon)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class DruidLevel20(class_builder.BaseClassLevel20):
    spell: Annotated[SpellPick, lists.DRUID.up_to(9)]

    def add_features(self, data: Grants) -> None:
        data.add_feature(druid_features.Archdruid(), extends=druid_features.WildShape)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


class DruidCustomStarterClassArgs(class_builder.CustomStarterClassArgs):
    def __init__(
        self,
        subclass: str,
        skills: list[Skill],
    ):
        super().__init__(
            base_class=CharacterClass.DRUID,
            subclass=subclass,
            default_equipment=[
                armor.LeatherArmor(),
                armor.ShieldArmor(),
                weapons.Sickle(),
                weapons.Quarterstaff(),
            ],
            skills=skills,
            armor_proficiencies=[
                ArmorType.LIGHT,
                ArmorType.SHIELD,
            ],
            weapon_proficiencies=[weapons.WeaponProficiency.SIMPLE],
            default_pack=packs.ExplorersPack(),
        )


class DruidMulticlassBuilder(class_builder.MulticlassBuilder):

    def __init__(
        self,
        druid_level_features: class_builder.BaseClassLevelFeatures,
        druid_level: int,
        subclass: str,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            base_class=CharacterClass.DRUID,
            base_class_level_features=druid_level_features,
            base_class_level=druid_level,
            subclass=subclass,
            replace_spells=replace_spells,
        )


CLASS = class_builder.ClassEntry(
    character_class=CharacterClass.DRUID,
    args_class=DruidCustomStarterClassArgs,
    levels={
        1: DruidLevel1,
        2: DruidLevel2,
        3: DruidLevel3,
        4: DruidLevel4,
        5: DruidLevel5,
        6: DruidLevel6,
        7: DruidLevel7,
        8: DruidLevel8,
        9: DruidLevel9,
        10: DruidLevel10,
        11: DruidLevel11,
        12: DruidLevel12,
        13: DruidLevel13,
        14: DruidLevel14,
        15: DruidLevel15,
        16: DruidLevel16,
        17: DruidLevel17,
        18: DruidLevel18,
        19: DruidLevel19,
        20: DruidLevel20,
    },
)
