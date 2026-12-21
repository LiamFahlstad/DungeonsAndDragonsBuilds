from typing import Annotated, Optional

import attr

from rules.armor import ArmorType
from content.classes import class_builder
from engine.character.grants import Grants
from rules.classes import CharacterClass
from rules.abilities import Skill
from content.feats import epic_boons, general_feats
from content.items import armor, weapons, packs
from content.classes.bard import bard_features
from engine.character.character_sources import SpellSource
from content.spells import lists, spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class BardLevel1(class_builder.BaseClassLevel1):
    cantrip_1: Annotated[SpellPick, lists.BARD[0]]
    cantrip_2: Annotated[SpellPick, lists.BARD[0]]
    spell_1: Annotated[SpellPick, lists.BARD[1]]
    spell_2: Annotated[SpellPick, lists.BARD[1]]
    spell_3: Annotated[SpellPick, lists.BARD[1]]
    spell_4: Annotated[SpellPick, lists.BARD[1]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(bard_features.Spellcasting())
        data.add_feature(bard_features.BardicInspiration())
        data.add_cantrip(self.cantrip_1, source=SpellSource.CHOSEN)
        data.add_cantrip(self.cantrip_2, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_3, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_4, source=SpellSource.CHOSEN)


@attr.dataclass
class BardLevel2(class_builder.BaseClassLevel2):
    spell: Annotated[SpellPick, lists.BARD[1]]
    skill_expertise_1: Skill
    skill_expertise_2: Skill

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(bard_features.JackOfAllTrades())
        data.add_spell(self.spell, source=SpellSource.CHOSEN)
        data.add_feature(
            bard_features.ExpertiseLevel1(
                skill_1=self.skill_expertise_1, skill_2=self.skill_expertise_2
            )
        )


@attr.dataclass
class BardLevel3(class_builder.BaseClassLevel3):
    spell: Annotated[SpellPick, lists.BARD.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class BardLevel4(class_builder.BaseClassLevel4):
    general_feat: general_feats.GeneralFeat
    cantrip: Annotated[SpellPick, lists.BARD[0]]
    spell: Annotated[SpellPick, lists.BARD.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)
        data.add_cantrip(self.cantrip, source=SpellSource.CHOSEN)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class BardLevel5(class_builder.BaseClassLevel5):
    spell_1: Annotated[SpellPick, lists.BARD.up_to(3)]
    spell_2: Annotated[SpellPick, lists.BARD.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            bard_features.FontOfInspiration(), extends=bard_features.BardicInspiration
        )
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class BardLevel6(class_builder.BaseClassLevel6):
    spell: Annotated[SpellPick, lists.BARD.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class BardLevel7(class_builder.BaseClassLevel7):
    spell: Annotated[SpellPick, lists.BARD.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(bard_features.Countercharm())
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class BardLevel8(class_builder.BaseClassLevel8):
    general_feat: general_feats.GeneralFeat
    spell: Annotated[SpellPick, lists.BARD.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class BardLevel9(class_builder.BaseClassLevel9):
    spell_1: Annotated[SpellPick, lists.BARD.up_to(5)]
    spell_2: Annotated[SpellPick, lists.BARD.up_to(5)]
    skill_expertise_1: Skill
    skill_expertise_2: Skill

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)
        data.add_feature(
            bard_features.ExpertiseLevel1(
                skill_1=self.skill_expertise_1, skill_2=self.skill_expertise_2
            )
        )


@attr.dataclass
class BardLevel10(class_builder.BaseClassLevel10):
    cantrip: Annotated[SpellPick, lists.BARD[0]]
    spell: Annotated[SpellPick, lists.BARD.up_to(5)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_cantrip(self.cantrip, source=SpellSource.CHOSEN)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)
        data.add_feature(bard_features.MagicalSecrets())


@attr.dataclass
class BardLevel11(class_builder.BaseClassLevel11):
    spell: Annotated[SpellPick, lists.BARD.up_to(6)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class BardLevel12(class_builder.BaseClassLevel12):
    general_feat: general_feats.GeneralFeat

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class BardLevel13(class_builder.BaseClassLevel13):
    spell: Annotated[SpellPick, lists.BARD.up_to(7)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class BardLevel14(class_builder.BaseClassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        pass


@attr.dataclass
class BardLevel15(class_builder.BaseClassLevel15):
    spell: Annotated[SpellPick, lists.BARD.up_to(8)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class BardLevel16(class_builder.BaseClassLevel16):
    general_feat: general_feats.GeneralFeat

    def add_features(self, data: Grants) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class BardLevel17(class_builder.BaseClassLevel17):
    spell: Annotated[SpellPick, lists.BARD.up_to(9)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class BardLevel18(class_builder.BaseClassLevel18):
    spell: Annotated[SpellPick, lists.BARD.up_to(9)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            bard_features.SuperiorInspiration(), extends=bard_features.BardicInspiration
        )

        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class BardLevel19(class_builder.BaseClassLevel19):
    epic_boon: epic_boons.EpicBoon
    spell: Annotated[SpellPick, lists.BARD.up_to(9)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(self.epic_boon)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class BardLevel20(class_builder.BaseClassLevel20):
    spell: Annotated[SpellPick, lists.BARD.up_to(9)]

    def add_features(self, data: Grants) -> None:
        data.add_feature(bard_features.WordsOfCreation())
        data.add_spell(self.spell, source=SpellSource.CHOSEN)
        data.add_spell(Spells.PowerWordHeal)
        data.add_spell(Spells.PowerWordKill)


class BardCustomStarterClassArgs(class_builder.CustomStarterClassArgs):
    def __init__(
        self,
        subclass: str,
        skills: list[Skill],
    ):
        super().__init__(
            base_class=CharacterClass.BARD,
            subclass=subclass,
            default_equipment=[
                armor.LeatherArmor(),
                weapons.Dagger(),
            ],
            skills=skills,
            armor_proficiencies=[ArmorType.LIGHT],
            weapon_proficiencies=[weapons.WeaponProficiency.SIMPLE],
            default_pack=packs.EntertainersPack(),
        )


class BardMulticlassBuilder(class_builder.MulticlassBuilder):

    def __init__(
        self,
        bard_level_features: class_builder.BaseClassLevelFeatures,
        bard_level: int,
        subclass: str,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            base_class=CharacterClass.BARD,
            base_class_level_features=bard_level_features,
            base_class_level=bard_level,
            subclass=subclass,
            replace_spells=replace_spells,
        )


CLASS = class_builder.ClassEntry(
    character_class=CharacterClass.BARD,
    args_class=BardCustomStarterClassArgs,
    levels={
        1: BardLevel1,
        2: BardLevel2,
        3: BardLevel3,
        4: BardLevel4,
        5: BardLevel5,
        6: BardLevel6,
        7: BardLevel7,
        8: BardLevel8,
        9: BardLevel9,
        10: BardLevel10,
        11: BardLevel11,
        12: BardLevel12,
        13: BardLevel13,
        14: BardLevel14,
        15: BardLevel15,
        16: BardLevel16,
        17: BardLevel17,
        18: BardLevel18,
        19: BardLevel19,
        20: BardLevel20,
    },
)
