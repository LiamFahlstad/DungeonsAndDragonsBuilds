from typing import Annotated, Optional

import attr

from content.classes import class_builder
from engine.character.grants import Grants
from rules.classes import CharacterClass
from rules.abilities import Skill
from content.feats import epic_boons, general_feats
from content.items import weapons, packs
from content.classes.wizard import wizard_features
from engine.character.character_sources import SpellSource
from content.spells import lists
from engine.spells.spell_list import SpellPick


@attr.dataclass
class WizardLevel1(class_builder.BaseClassLevel1):
    cantrip_1: Annotated[SpellPick, lists.WIZARD[0]]
    cantrip_2: Annotated[SpellPick, lists.WIZARD[0]]
    cantrip_3: Annotated[SpellPick, lists.WIZARD[0]]
    spell_1: Annotated[SpellPick, lists.WIZARD[1]]
    spell_2: Annotated[SpellPick, lists.WIZARD[1]]
    spell_3: Annotated[SpellPick, lists.WIZARD[1]]
    spell_4: Annotated[SpellPick, lists.WIZARD[1]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(wizard_features.RitualAdept())
        data.add_feature(wizard_features.ArcaneRecovery())
        data.add_cantrip(self.cantrip_1, source=SpellSource.CHOSEN)
        data.add_cantrip(self.cantrip_2, source=SpellSource.CHOSEN)
        data.add_cantrip(self.cantrip_3, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_3, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_4, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel2(class_builder.BaseClassLevel2):
    skill_expertise: Skill
    spell: Annotated[SpellPick, lists.WIZARD[1]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(wizard_features.Scholar(self.skill_expertise))
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel3(class_builder.BaseClassLevel3):
    spell: Annotated[SpellPick, lists.WIZARD.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel4(class_builder.BaseClassLevel4):
    general_feat: general_feats.GeneralFeat
    cantrip: Annotated[SpellPick, lists.WIZARD[0]]
    spell: Annotated[SpellPick, lists.WIZARD.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)
        data.add_cantrip(self.cantrip, source=SpellSource.CHOSEN)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel5(class_builder.BaseClassLevel5):
    spell_1: Annotated[SpellPick, lists.WIZARD.up_to(3)]
    spell_2: Annotated[SpellPick, lists.WIZARD.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(wizard_features.MemorizeSpell())
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel6(class_builder.BaseClassLevel6):
    spell: Annotated[SpellPick, lists.WIZARD.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel7(class_builder.BaseClassLevel7):
    spell: Annotated[SpellPick, lists.WIZARD.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel8(class_builder.BaseClassLevel8):
    general_feat: general_feats.GeneralFeat
    spell: Annotated[SpellPick, lists.WIZARD.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel9(class_builder.BaseClassLevel9):
    spell_1: Annotated[SpellPick, lists.WIZARD.up_to(5)]
    spell_2: Annotated[SpellPick, lists.WIZARD.up_to(5)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel10(class_builder.BaseClassLevel10):
    cantrip: Annotated[SpellPick, lists.WIZARD[0]]
    spell: Annotated[SpellPick, lists.WIZARD.up_to(5)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_cantrip(self.cantrip, source=SpellSource.CHOSEN)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel11(class_builder.BaseClassLevel11):
    spell: Annotated[SpellPick, lists.WIZARD.up_to(6)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel12(class_builder.BaseClassLevel12):
    general_feat: general_feats.GeneralFeat

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class WizardLevel13(class_builder.BaseClassLevel13):
    spell: Annotated[SpellPick, lists.WIZARD.up_to(7)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel14(class_builder.BaseClassLevel14):
    spell: Annotated[SpellPick, lists.WIZARD.up_to(7)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel15(class_builder.BaseClassLevel15):
    spell: Annotated[SpellPick, lists.WIZARD.up_to(8)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel16(class_builder.BaseClassLevel16):
    general_feat: general_feats.GeneralFeat
    spell_1: Annotated[SpellPick, lists.WIZARD.up_to(8)]
    spell_2: Annotated[SpellPick, lists.WIZARD.up_to(8)]

    def add_features(self, data: Grants) -> None:
        self.general_feat.grant_to(data)
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel17(class_builder.BaseClassLevel17):
    spell: Annotated[SpellPick, lists.WIZARD.up_to(9)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel18(class_builder.BaseClassLevel18):
    spell: Annotated[SpellPick, lists.WIZARD.up_to(9)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(wizard_features.SpellMastery())
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel19(class_builder.BaseClassLevel19):
    epic_boon: epic_boons.EpicBoon
    spell: Annotated[SpellPick, lists.WIZARD.up_to(9)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(self.epic_boon)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardLevel20(class_builder.BaseClassLevel20):
    spell: Annotated[SpellPick, lists.WIZARD.up_to(9)]

    def add_features(self, data: Grants) -> None:
        data.add_feature(wizard_features.SignatureSpells())
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


class WizardCustomStarterClassArgs(class_builder.CustomStarterClassArgs):
    def __init__(
        self,
        subclass: str,
        skills: list[Skill],
    ):
        super().__init__(
            base_class=CharacterClass.WIZARD,
            subclass=subclass,
            default_equipment=[
                weapons.Dagger(),
                weapons.Quarterstaff(),
            ],
            skills=skills,
            armor_proficiencies=None,
            weapon_proficiencies=[weapons.WeaponProficiency.SIMPLE],
            default_pack=packs.ScholarsPack(),
        )


class WizardMulticlassBuilder(class_builder.MulticlassBuilder):

    def __init__(
        self,
        wizard_level_features: class_builder.BaseClassLevelFeatures,
        wizard_level: int,
        subclass: str,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            base_class=CharacterClass.WIZARD,
            base_class_level_features=wizard_level_features,
            base_class_level=wizard_level,
            subclass=subclass,
            replace_spells=replace_spells,
        )


CLASS = class_builder.ClassEntry(
    character_class=CharacterClass.WIZARD,
    args_class=WizardCustomStarterClassArgs,
    levels={
        1: WizardLevel1,
        2: WizardLevel2,
        3: WizardLevel3,
        4: WizardLevel4,
        5: WizardLevel5,
        6: WizardLevel6,
        7: WizardLevel7,
        8: WizardLevel8,
        9: WizardLevel9,
        10: WizardLevel10,
        11: WizardLevel11,
        12: WizardLevel12,
        13: WizardLevel13,
        14: WizardLevel14,
        15: WizardLevel15,
        16: WizardLevel16,
        17: WizardLevel17,
        18: WizardLevel18,
        19: WizardLevel19,
        20: WizardLevel20,
    },
)
