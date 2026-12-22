from typing import Annotated, Optional

import attr

from rules.armor import ArmorType
from engine.character.grants import Grants
from content.classes import class_builder
from content.feats import epic_boons, general_feats
from content.classes.cleric import cleric_features
from content.items import armor, packs, weapons
from rules.classes import CharacterClass
from rules.abilities import Skill
from engine.character.feature_grants import IfParentMissing
from engine.character.character_sources import SpellSource
from content.spells import lists
from engine.spells.spell_list import SpellChoices, SpellPick


@attr.dataclass
class DivineOrderProtectorChoice:
    pass


@attr.dataclass
class DivineOrderThaumaturgeChoice(SpellChoices):
    extra_cantrip: Annotated[SpellPick, lists.CLERIC[0]]


@attr.dataclass
class DivineStrikeChoice:
    pass


@attr.dataclass
class ClericPotentSpellcastingChoice:
    pass


@attr.dataclass
class ClericLevel1(class_builder.BaseClassLevel1):
    cantrip_1: Annotated[SpellPick, lists.CLERIC[0]]
    cantrip_2: Annotated[SpellPick, lists.CLERIC[0]]
    cantrip_3: Annotated[SpellPick, lists.CLERIC[0]]
    spell_1: Annotated[SpellPick, lists.CLERIC[1]]
    spell_2: Annotated[SpellPick, lists.CLERIC[1]]
    spell_3: Annotated[SpellPick, lists.CLERIC[1]]
    spell_4: Annotated[SpellPick, lists.CLERIC[1]]
    divine_order: DivineOrderProtectorChoice | DivineOrderThaumaturgeChoice

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(cleric_features.Spellcasting())
        if isinstance(self.divine_order, DivineOrderThaumaturgeChoice):
            data.add_feature(
                cleric_features.DivineOrderThaumaturge(
                    extra_cantrip=self.divine_order.extra_cantrip
                )
            )
        else:
            data.add_feature(cleric_features.DivineOrderProtector())
        data.add_cantrip(self.cantrip_1, source=SpellSource.CHOSEN)
        data.add_cantrip(self.cantrip_2, source=SpellSource.CHOSEN)
        data.add_cantrip(self.cantrip_3, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_3, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_4, source=SpellSource.CHOSEN)


@attr.dataclass
class ClericLevel2(class_builder.BaseClassLevel2):
    spell: Annotated[SpellPick, lists.CLERIC[1]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(cleric_features.ChannelDivinity())
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ClericLevel3(class_builder.BaseClassLevel3):
    spell: Annotated[SpellPick, lists.CLERIC.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ClericLevel4(class_builder.BaseClassLevel4):
    general_feat: general_feats.GeneralFeat
    cantrip: Annotated[SpellPick, lists.CLERIC[0]]
    spell: Annotated[SpellPick, lists.CLERIC.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)
        data.add_cantrip(self.cantrip, source=SpellSource.CHOSEN)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ClericLevel5(class_builder.BaseClassLevel5):
    spell_1: Annotated[SpellPick, lists.CLERIC.up_to(3)]
    spell_2: Annotated[SpellPick, lists.CLERIC.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            cleric_features.SearUndead(), extends=cleric_features.ChannelDivinity
        )
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class ClericLevel6(class_builder.BaseClassLevel6):
    spell: Annotated[SpellPick, lists.CLERIC.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ClericLevel7(class_builder.BaseClassLevel7):
    spell: Annotated[SpellPick, lists.CLERIC.up_to(4)]
    blessed_strikes: DivineStrikeChoice | ClericPotentSpellcastingChoice

    def add_features(
        self,
        data: Grants,
    ) -> None:
        if isinstance(self.blessed_strikes, ClericPotentSpellcastingChoice):
            data.add_feature(cleric_features.PotentSpellcasting())
        else:
            data.add_feature(cleric_features.DivineStrike())
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ClericLevel8(class_builder.BaseClassLevel8):
    general_feat: general_feats.GeneralFeat
    spell: Annotated[SpellPick, lists.CLERIC.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ClericLevel9(class_builder.BaseClassLevel9):
    spell_1: Annotated[SpellPick, lists.CLERIC.up_to(5)]
    spell_2: Annotated[SpellPick, lists.CLERIC.up_to(5)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class ClericLevel10(class_builder.BaseClassLevel10):
    cantrip: Annotated[SpellPick, lists.CLERIC[0]]
    spell: Annotated[SpellPick, lists.CLERIC.up_to(5)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_cantrip(self.cantrip, source=SpellSource.CHOSEN)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)
        data.add_feature(cleric_features.DivineIntervention())


@attr.dataclass
class ClericLevel11(class_builder.BaseClassLevel11):
    spell: Annotated[SpellPick, lists.CLERIC.up_to(6)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ClericLevel12(class_builder.BaseClassLevel12):
    general_feat: general_feats.GeneralFeat

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class ClericLevel13(class_builder.BaseClassLevel13):
    spell: Annotated[SpellPick, lists.CLERIC.up_to(7)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ClericLevel14(class_builder.BaseClassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        # Upgrades whichever Blessed Strikes option level 7 granted.
        data.add_feature(
            cleric_features.ImprovedDivineStrike(),
            extends=cleric_features.DivineStrike,
            if_missing=IfParentMissing.DROP,
        )
        data.add_feature(
            cleric_features.ImprovedPotentSpellcasting(),
            extends=cleric_features.PotentSpellcasting,
            if_missing=IfParentMissing.DROP,
        )


@attr.dataclass
class ClericLevel15(class_builder.BaseClassLevel15):
    spell: Annotated[SpellPick, lists.CLERIC.up_to(8)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ClericLevel16(class_builder.BaseClassLevel16):
    general_feat: general_feats.GeneralFeat

    def add_features(self, data: Grants) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class ClericLevel17(class_builder.BaseClassLevel17):
    spell: Annotated[SpellPick, lists.CLERIC.up_to(9)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ClericLevel18(class_builder.BaseClassLevel18):
    spell: Annotated[SpellPick, lists.CLERIC.up_to(9)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ClericLevel19(class_builder.BaseClassLevel19):
    epic_boon: epic_boons.EpicBoon
    spell: Annotated[SpellPick, lists.CLERIC.up_to(9)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(self.epic_boon)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class ClericLevel20(class_builder.BaseClassLevel20):
    spell: Annotated[SpellPick, lists.CLERIC.up_to(9)]

    def add_features(self, data: Grants) -> None:
        data.add_feature(
            cleric_features.GreaterDivineIntervention(),
            extends=cleric_features.DivineIntervention,
        )
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


class ClericCustomStarterClassArgs(class_builder.CustomStarterClassArgs):
    def __init__(
        self,
        subclass: str,
        skills: list[Skill],
    ):
        super().__init__(
            base_class=CharacterClass.CLERIC,
            subclass=subclass,
            default_equipment=[
                armor.ChainShirtArmor(),
                armor.ShieldArmor(),
                weapons.Mace(),
            ],
            skills=skills,
            armor_proficiencies=[
                ArmorType.LIGHT,
                ArmorType.MEDIUM,
                ArmorType.SHIELD,
            ],
            weapon_proficiencies=[weapons.WeaponProficiency.SIMPLE],
            default_pack=packs.PriestsPack(),
        )


class ClericMulticlassBuilder(class_builder.MulticlassBuilder):

    def __init__(
        self,
        cleric_level_features: class_builder.BaseClassLevelFeatures,
        cleric_level: int,
        subclass: str,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            base_class=CharacterClass.CLERIC,
            base_class_level_features=cleric_level_features,
            base_class_level=cleric_level,
            subclass=subclass,
            replace_spells=replace_spells,
        )


CLASS = class_builder.ClassEntry(
    character_class=CharacterClass.CLERIC,
    args_class=ClericCustomStarterClassArgs,
    levels={
        1: ClericLevel1,
        2: ClericLevel2,
        3: ClericLevel3,
        4: ClericLevel4,
        5: ClericLevel5,
        6: ClericLevel6,
        7: ClericLevel7,
        8: ClericLevel8,
        9: ClericLevel9,
        10: ClericLevel10,
        11: ClericLevel11,
        12: ClericLevel12,
        13: ClericLevel13,
        14: ClericLevel14,
        15: ClericLevel15,
        16: ClericLevel16,
        17: ClericLevel17,
        18: ClericLevel18,
        19: ClericLevel19,
        20: ClericLevel20,
    },
)
