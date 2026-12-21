from typing import Annotated, Optional, TypeAlias

import attr

from rules.armor import ArmorType
from content.classes import class_builder
from engine.character.grants import Grants
from rules.classes import CharacterClass
from rules.abilities import Skill
from content.feats import epic_boons, general_feats
from content.items import armor, weapons, packs
from content.classes.warlock import warlock_features
from content.classes.warlock.invocations.invocation_names import (
    InvocationsLevel0,
    InvocationsLevel2,
    InvocationsLevel5,
    InvocationsLevel7,
    InvocationsLevel9,
    InvocationsLevel12,
    InvocationsLevel15,
)
from engine.character.character_sources import SpellSource
from content.spells import lists, spell_classes as Spells
from engine.spells.spell_list import SpellPick

EldritchInvocationsLevel0: TypeAlias = InvocationsLevel0
EldritchInvocationsUpto2: TypeAlias = EldritchInvocationsLevel0 | InvocationsLevel2
EldritchInvocationsUpto5: TypeAlias = EldritchInvocationsUpto2 | InvocationsLevel5
EldritchInvocationsUpto7: TypeAlias = EldritchInvocationsUpto5 | InvocationsLevel7
EldritchInvocationsUpto9: TypeAlias = EldritchInvocationsUpto7 | InvocationsLevel9
EldritchInvocationsUpto12: TypeAlias = EldritchInvocationsUpto9 | InvocationsLevel12
EldritchInvocationsUpto15: TypeAlias = EldritchInvocationsUpto12 | InvocationsLevel15
EldritchInvocationsUpto18: TypeAlias = EldritchInvocationsUpto15


@attr.dataclass
class WarlockLevel1(class_builder.BaseClassLevel1):
    cantrip_1: Annotated[SpellPick, lists.WARLOCK[0]]
    cantrip_2: Annotated[SpellPick, lists.WARLOCK[0]]
    spell_1: Annotated[SpellPick, lists.WARLOCK[1]]
    spell_2: Annotated[SpellPick, lists.WARLOCK[1]]
    eldritch_invocation: InvocationsLevel0

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(warlock_features.ReplacingEldritchInvocations())
        data.add_feature(warlock_features.ReplacingCantripsAndSpells())
        data.add_feature(warlock_features.RegainingSpellSlots())
        data.add_cantrip(self.cantrip_1, source=SpellSource.CHOSEN)
        data.add_cantrip(self.cantrip_2, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)
        data.add_invocation(self.eldritch_invocation)


@attr.dataclass
class WarlockLevel2(class_builder.BaseClassLevel2):
    spell: Annotated[SpellPick, lists.WARLOCK[1]]
    eldritch_invocation_1: EldritchInvocationsUpto2
    eldritch_invocation_2: EldritchInvocationsUpto2

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(warlock_features.MagicalCunning())
        data.add_spell(self.spell, source=SpellSource.CHOSEN)
        data.add_invocation(self.eldritch_invocation_1)
        data.add_invocation(self.eldritch_invocation_2)


@attr.dataclass
class WarlockLevel3(class_builder.BaseClassLevel3):
    spell: Annotated[SpellPick, lists.WARLOCK.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WarlockLevel4(class_builder.BaseClassLevel4):
    general_feat: general_feats.GeneralFeat
    cantrip: Annotated[SpellPick, lists.WARLOCK[0]]
    spell: Annotated[SpellPick, lists.WARLOCK.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)
        data.add_cantrip(self.cantrip, source=SpellSource.CHOSEN)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WarlockLevel5(class_builder.BaseClassLevel5):
    spell: Annotated[SpellPick, lists.WARLOCK.up_to(3)]
    eldritch_invocation_1: EldritchInvocationsUpto5
    eldritch_invocation_2: EldritchInvocationsUpto5

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)
        data.add_invocation(self.eldritch_invocation_1)
        data.add_invocation(self.eldritch_invocation_2)


@attr.dataclass
class WarlockLevel6(class_builder.BaseClassLevel6):
    spell: Annotated[SpellPick, lists.WARLOCK.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WarlockLevel7(class_builder.BaseClassLevel7):
    spell: Annotated[SpellPick, lists.WARLOCK.up_to(4)]
    eldritch_invocation: EldritchInvocationsUpto7

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)
        data.add_invocation(self.eldritch_invocation)


@attr.dataclass
class WarlockLevel8(class_builder.BaseClassLevel8):
    general_feat: general_feats.GeneralFeat
    spell: Annotated[SpellPick, lists.WARLOCK.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WarlockLevel9(class_builder.BaseClassLevel9):
    spell: Annotated[SpellPick, lists.WARLOCK.up_to(5)]
    eldritch_invocation: EldritchInvocationsUpto9

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(warlock_features.ContactPatron())
        data.add_spell(Spells.ContactOtherPlane)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)
        data.add_invocation(self.eldritch_invocation)


@attr.dataclass
class WarlockLevel10(class_builder.BaseClassLevel10):
    cantrip: Annotated[SpellPick, lists.WARLOCK[0]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_cantrip(self.cantrip, source=SpellSource.CHOSEN)


@attr.dataclass
class WarlockLevel11(class_builder.BaseClassLevel11):
    spell: Annotated[SpellPick, lists.WARLOCK.up_to(6)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(warlock_features.MysticArcanum())
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WarlockLevel12(class_builder.BaseClassLevel12):
    general_feat: general_feats.GeneralFeat
    eldritch_invocation: EldritchInvocationsUpto12

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)
        data.add_invocation(self.eldritch_invocation)


@attr.dataclass
class WarlockLevel13(class_builder.BaseClassLevel13):
    spell: Annotated[SpellPick, lists.WARLOCK.up_to(7)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            warlock_features.MysticArcanum(), extends=warlock_features.MysticArcanum
        )
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WarlockLevel14(class_builder.BaseClassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        pass


@attr.dataclass
class WarlockLevel15(class_builder.BaseClassLevel15):
    spell: Annotated[SpellPick, lists.WARLOCK.up_to(8)]
    eldritch_invocation: EldritchInvocationsUpto15

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            warlock_features.MysticArcanum(), extends=warlock_features.MysticArcanum
        )
        data.add_spell(self.spell, source=SpellSource.CHOSEN)
        data.add_invocation(self.eldritch_invocation)


@attr.dataclass
class WarlockLevel16(class_builder.BaseClassLevel16):
    general_feat: general_feats.GeneralFeat

    def add_features(self, data: Grants) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class WarlockLevel17(class_builder.BaseClassLevel17):
    spell: Annotated[SpellPick, lists.WARLOCK.up_to(9)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            warlock_features.MysticArcanum(), extends=warlock_features.MysticArcanum
        )
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WarlockLevel18(class_builder.BaseClassLevel18):
    eldritch_invocation: EldritchInvocationsUpto18

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_invocation(self.eldritch_invocation)


@attr.dataclass
class WarlockLevel19(class_builder.BaseClassLevel19):
    spell: Annotated[SpellPick, lists.WARLOCK.up_to(9)]
    epic_boon: epic_boons.EpicBoon

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(self.epic_boon)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WarlockLevel20(class_builder.BaseClassLevel20):

    def add_features(self, data: Grants) -> None:
        data.add_feature(
            warlock_features.EldritchMaster(), extends=warlock_features.MagicalCunning
        )


class WarlockCustomStarterClassArgs(class_builder.CustomStarterClassArgs):
    def __init__(
        self,
        subclass: str,
        skills: list[Skill],
    ):
        super().__init__(
            base_class=CharacterClass.WARLOCK,
            subclass=subclass,
            default_equipment=[
                weapons.Sickle(),
                weapons.Dagger(),
                armor.LeatherArmor(),
            ],
            skills=skills,
            armor_proficiencies=[ArmorType.LIGHT],
            weapon_proficiencies=[weapons.WeaponProficiency.SIMPLE],
            default_pack=packs.ScholarsPack(),
        )


class WarlockMulticlassBuilder(class_builder.MulticlassBuilder):

    def __init__(
        self,
        warlock_level_features: class_builder.BaseClassLevelFeatures,
        warlock_level: int,
        subclass: str,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            base_class=CharacterClass.WARLOCK,
            base_class_level_features=warlock_level_features,
            base_class_level=warlock_level,
            subclass=subclass,
            replace_spells=replace_spells,
        )


CLASS = class_builder.ClassEntry(
    character_class=CharacterClass.WARLOCK,
    args_class=WarlockCustomStarterClassArgs,
    levels={
        1: WarlockLevel1,
        2: WarlockLevel2,
        3: WarlockLevel3,
        4: WarlockLevel4,
        5: WarlockLevel5,
        6: WarlockLevel6,
        7: WarlockLevel7,
        8: WarlockLevel8,
        9: WarlockLevel9,
        10: WarlockLevel10,
        11: WarlockLevel11,
        12: WarlockLevel12,
        13: WarlockLevel13,
        14: WarlockLevel14,
        15: WarlockLevel15,
        16: WarlockLevel16,
        17: WarlockLevel17,
        18: WarlockLevel18,
        19: WarlockLevel19,
        20: WarlockLevel20,
    },
)
