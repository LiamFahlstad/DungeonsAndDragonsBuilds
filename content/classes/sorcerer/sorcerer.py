from typing import Annotated, Optional

import attr

from content.classes import class_builder
from engine.character.grants import Grants
from rules.classes import CharacterClass
from rules.abilities import Skill
from content.feats import epic_boons, general_feats
from content.items import weapons, packs
from content.classes.sorcerer import sorcerer_features
from engine.character.character_sources import SpellSource
from content.spells import lists
from engine.spells.spell_list import SpellPick


@attr.dataclass
class SorcererLevel1(class_builder.BaseClassLevel1):
    cantrip_1: Annotated[SpellPick, lists.SORCERER[0]]
    cantrip_2: Annotated[SpellPick, lists.SORCERER[0]]
    cantrip_3: Annotated[SpellPick, lists.SORCERER[0]]
    cantrip_4: Annotated[SpellPick, lists.SORCERER[0]]
    spell_1: Annotated[SpellPick, lists.SORCERER[1]]
    spell_2: Annotated[SpellPick, lists.SORCERER[1]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(sorcerer_features.Spellcasting())
        data.add_feature(sorcerer_features.InnateSorcery())
        data.add_cantrip(self.cantrip_1, source=SpellSource.CHOSEN)
        data.add_cantrip(self.cantrip_2, source=SpellSource.CHOSEN)
        data.add_cantrip(self.cantrip_3, source=SpellSource.CHOSEN)
        data.add_cantrip(self.cantrip_4, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class SorcererLevel2(class_builder.BaseClassLevel2):
    spell_1: Annotated[SpellPick, lists.SORCERER[1]]
    spell_2: Annotated[SpellPick, lists.SORCERER[1]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(sorcerer_features.FontOfMagic())
        data.add_feature(sorcerer_features.Metamagic())
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class SorcererLevel3(class_builder.BaseClassLevel3):
    spell_1: Annotated[SpellPick, lists.SORCERER.up_to(2)]
    spell_2: Annotated[SpellPick, lists.SORCERER.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class SorcererLevel4(class_builder.BaseClassLevel4):
    general_feat: general_feats.GeneralFeat
    cantrip: Annotated[SpellPick, lists.SORCERER[0]]
    spell: Annotated[SpellPick, lists.SORCERER.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)
        data.add_cantrip(self.cantrip, source=SpellSource.CHOSEN)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class SorcererLevel5(class_builder.BaseClassLevel5):
    spell_1: Annotated[SpellPick, lists.SORCERER.up_to(3)]
    spell_2: Annotated[SpellPick, lists.SORCERER.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            sorcerer_features.SorcerousRestoration(),
            extends=sorcerer_features.FontOfMagic,
        )
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class SorcererLevel6(class_builder.BaseClassLevel6):
    spell: Annotated[SpellPick, lists.SORCERER.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class SorcererLevel7(class_builder.BaseClassLevel7):
    spell: Annotated[SpellPick, lists.SORCERER.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            sorcerer_features.SorceryIncarnate(),
            extends=sorcerer_features.InnateSorcery,
        )
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class SorcererLevel8(class_builder.BaseClassLevel8):
    general_feat: general_feats.GeneralFeat
    spell: Annotated[SpellPick, lists.SORCERER.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class SorcererLevel9(class_builder.BaseClassLevel9):
    spell_1: Annotated[SpellPick, lists.SORCERER.up_to(5)]
    spell_2: Annotated[SpellPick, lists.SORCERER.up_to(5)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class SorcererLevel10(class_builder.BaseClassLevel10):
    cantrip: Annotated[SpellPick, lists.SORCERER[0]]
    spell: Annotated[SpellPick, lists.SORCERER.up_to(5)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_cantrip(self.cantrip, source=SpellSource.CHOSEN)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class SorcererLevel11(class_builder.BaseClassLevel11):
    spell: Annotated[SpellPick, lists.SORCERER.up_to(6)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class SorcererLevel12(class_builder.BaseClassLevel12):
    general_feat: general_feats.GeneralFeat

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class SorcererLevel13(class_builder.BaseClassLevel13):
    spell: Annotated[SpellPick, lists.SORCERER.up_to(7)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class SorcererLevel14(class_builder.BaseClassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        pass


@attr.dataclass
class SorcererLevel15(class_builder.BaseClassLevel15):
    spell: Annotated[SpellPick, lists.SORCERER.up_to(8)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class SorcererLevel16(class_builder.BaseClassLevel16):
    general_feat: general_feats.GeneralFeat

    def add_features(self, data: Grants) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class SorcererLevel17(class_builder.BaseClassLevel17):
    spell: Annotated[SpellPick, lists.SORCERER.up_to(9)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class SorcererLevel18(class_builder.BaseClassLevel18):
    spell: Annotated[SpellPick, lists.SORCERER.up_to(9)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class SorcererLevel19(class_builder.BaseClassLevel19):
    epic_boon: epic_boons.EpicBoon
    spell: Annotated[SpellPick, lists.SORCERER.up_to(9)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(self.epic_boon)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class SorcererLevel20(class_builder.BaseClassLevel20):
    spell: Annotated[SpellPick, lists.SORCERER.up_to(9)]

    def add_features(self, data: Grants) -> None:
        data.add_feature(
            sorcerer_features.ArcaneApotheosis(),
            extends=sorcerer_features.InnateSorcery,
        )
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


class SorcererCustomStarterClassArgs(class_builder.CustomStarterClassArgs):
    def __init__(
        self,
        subclass: str,
        skills: list[Skill],
    ):
        super().__init__(
            base_class=CharacterClass.SORCERER,
            subclass=subclass,
            default_equipment=[
                weapons.Dagger(),
                weapons.Quarterstaff(),
            ],
            skills=skills,
            armor_proficiencies=None,
            weapon_proficiencies=[weapons.WeaponProficiency.SIMPLE],
            default_pack=packs.DungeoneersPack(),
        )


class SorcererMulticlassBuilder(class_builder.MulticlassBuilder):

    def __init__(
        self,
        sorcerer_level_features: class_builder.BaseClassLevelFeatures,
        sorcerer_level: int,
        subclass: str,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            base_class=CharacterClass.SORCERER,
            base_class_level_features=sorcerer_level_features,
            base_class_level=sorcerer_level,
            subclass=subclass,
            replace_spells=replace_spells,
        )


CLASS = class_builder.ClassEntry(
    character_class=CharacterClass.SORCERER,
    args_class=SorcererCustomStarterClassArgs,
    levels={
        1: SorcererLevel1,
        2: SorcererLevel2,
        3: SorcererLevel3,
        4: SorcererLevel4,
        5: SorcererLevel5,
        6: SorcererLevel6,
        7: SorcererLevel7,
        8: SorcererLevel8,
        9: SorcererLevel9,
        10: SorcererLevel10,
        11: SorcererLevel11,
        12: SorcererLevel12,
        13: SorcererLevel13,
        14: SorcererLevel14,
        15: SorcererLevel15,
        16: SorcererLevel16,
        17: SorcererLevel17,
        18: SorcererLevel18,
        19: SorcererLevel19,
        20: SorcererLevel20,
    },
)
