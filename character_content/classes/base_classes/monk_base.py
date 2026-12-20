from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from engine.character.grants import Grants
from rules.abilities import Ability, Skill
from rules.classes import CharacterClass
from character_content.features.character_feats import (
    epic_boon as epic_boons,
    general_feats,
)
from character_content.items import weapons
from character_content.items import packs
from character_content.features.class_features import spell_slots
from character_content.features.class_features.monk import monk_features
from engine.spells.spell_list import SpellPick


@attr.dataclass
class MonkLevel1(class_builder.BaseClassLevel1):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(monk_features.MartialArts())
        data.add_feature(monk_features.UnarmoredDefense())


@attr.dataclass
class MonkLevel2(class_builder.BaseClassLevel2):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        monks_focus = monk_features.MonksFocus()
        data.add_feature(monk_features.FlurryOfBlows(), extends=monks_focus)
        data.add_feature(monk_features.PatientDefense(), extends=monks_focus)
        data.add_feature(monk_features.StepOfTheWind(), extends=monks_focus)
        data.add_feature(monks_focus)
        data.add_feature(monk_features.UnarmoredMovement())
        data.add_feature(monk_features.UncannyMetabolism())


@attr.dataclass
class MonkLevel3(class_builder.BaseClassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            monk_features.DeflectAttacks(), extends=monk_features.MonksFocus
        )


@attr.dataclass
class MonkLevel4(class_builder.BaseClassLevel4):
    general_feat: general_feats.GeneralFeat

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)
        data.add_feature(monk_features.SlowFall())


@attr.dataclass
class MonkLevel5(class_builder.BaseClassLevel5):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            monk_features.StunningStrike(), extends=monk_features.MonksFocus
        )
        data.add_feature(monk_features.ExtraAttack())


@attr.dataclass
class MonkLevel6(class_builder.BaseClassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(monk_features.EmpoweredStrikes())


@attr.dataclass
class MonkLevel7(class_builder.BaseClassLevel7):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(monk_features.Evasion())


@attr.dataclass
class MonkLevel8(class_builder.BaseClassLevel8):
    general_feat: general_feats.GeneralFeat

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class MonkLevel9(class_builder.BaseClassLevel9):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(monk_features.AcrobaticMovement())


@attr.dataclass
class MonkLevel10(class_builder.BaseClassLevel10):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            monk_features.HeightenedFocus(), extends=monk_features.MonksFocus
        )
        data.add_feature(monk_features.SelfRestoration())


@attr.dataclass
class MonkLevel11(class_builder.BaseClassLevel11):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        pass


@attr.dataclass
class MonkLevel12(class_builder.BaseClassLevel12):
    general_feat: general_feats.GeneralFeat

    def add_features(
        self,
        data: Grants,
    ) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class MonkLevel13(class_builder.BaseClassLevel13):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            monk_features.DeflectEnergy(), extends=monk_features.MonksFocus
        )


@attr.dataclass
class MonkLevel14(class_builder.BaseClassLevel14):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(monk_features.DisciplinedSurvivorSavingThrows())
        data.add_feature(
            monk_features.DisciplinedSurvivorMartialFocus(),
            extends=monk_features.MonksFocus,
        )


@attr.dataclass
class MonkLevel15(class_builder.BaseClassLevel15):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(monk_features.PerfectFocus())


@attr.dataclass
class MonkLevel16(class_builder.BaseClassLevel16):
    general_feat: general_feats.GeneralFeat

    def add_features(self, data: Grants) -> None:
        self.general_feat.grant_to(data)


@attr.dataclass
class MonkLevel17(class_builder.BaseClassLevel17):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        pass


@attr.dataclass
class MonkLevel18(class_builder.BaseClassLevel18):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            monk_features.SuperiorDefense(), extends=monk_features.MonksFocus
        )


@attr.dataclass
class MonkLevel19(class_builder.BaseClassLevel19):
    epic_boon: epic_boons.EpicBoon

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(self.epic_boon)


@attr.dataclass
class MonkLevel20(class_builder.BaseClassLevel20):
    def add_features(self, data: Grants) -> None:
        data.add_feature(monk_features.BodyAndMind())


class MonkCustomStarterClassArgs(class_builder.CustomStarterClassArgs):
    def __init__(
        self,
        subclass: str,
        skills: list[Skill],
        monk_level: int,
        unarmed_strike: Ability,
        caster_type: Optional[spell_slots.CasterType] = None,
    ):

        martial_arts_die = monk_features.LEVEL_TO_MARTIAL_ARTS_DIE[monk_level]

        super().__init__(
            base_class=CharacterClass.MONK,
            subclass=subclass,
            default_equipment=[
                weapons.UnarmedStrike(
                    player_is_proficient=True,
                    ability=unarmed_strike,
                    damage_roll=martial_arts_die,
                ),
                weapons.Spear(),
                weapons.Dagger(),
            ],
            skills=skills,
            armor_proficiencies=None,
            weapon_proficiencies=[
                weapons.WeaponProficiency.SIMPLE,
                weapons.WeaponProficiency.MARTIAL_LIGHT,
            ],
            caster_type=caster_type,
            default_pack=packs.ExplorersPack(),
        )


class MonkMulticlassBuilder(class_builder.MulticlassBuilder):

    def __init__(
        self,
        monk_level_features: class_builder.BaseClassLevelFeatures,
        monk_level: int,
        subclass: str,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
        caster_type: Optional[spell_slots.CasterType] = None,
    ):
        super().__init__(
            base_class=CharacterClass.MONK,
            base_class_level_features=monk_level_features,
            base_class_level=monk_level,
            subclass=subclass,
            replace_spells=replace_spells,
            caster_type=caster_type,
        )
