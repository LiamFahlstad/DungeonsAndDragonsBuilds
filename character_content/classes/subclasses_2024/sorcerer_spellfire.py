from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.sorcerer_base import (
    SorcererMulticlassBuilder,
    SorcererCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import SorcererSubclass
from rules.abilities import Skill
from character_content.features.class_features.sorcerer import sorcerer_features
from character_content.features.subclass_features.sorcerer import (
    sorcerer_spellfire_features,
)
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


@attr.dataclass
class SorcererSpellfireLevel3(class_builder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(sorcerer_spellfire_features.SpellfireBurst())
        data.add_feature(sorcerer_spellfire_features.SpellfireSpells())
        data.add_spell(Spells.CureWounds)
        data.add_spell(Spells.GuidingBolt)
        data.add_spell(Spells.LesserRestoration)
        data.add_spell(Spells.ScorchingRay)


@attr.dataclass
class SorcererSpellfireLevel5(class_builder.SubclassLevel5):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.AuraOfVitality)
        data.add_spell(Spells.DispelMagic)


@attr.dataclass
class SorcererSpellfireLevel6(class_builder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Counterspell)
        data.add_feature(sorcerer_spellfire_features.AbsorbSpells())


@attr.dataclass
class SorcererSpellfireLevel7(class_builder.SubclassLevel7):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.FireShield)
        data.add_spell(Spells.WallOfFire)


@attr.dataclass
class SorcererSpellfireLevel9(class_builder.SubclassLevel9):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.GreaterRestoration)
        data.add_spell(Spells.FlameStrike)


@attr.dataclass
class SorcererSpellfireLevel14(class_builder.SubclassLevel14):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            sorcerer_spellfire_features.HonedSpellfire(),
            extends=sorcerer_spellfire_features.SpellfireBurst,
        )


@attr.dataclass
class SorcererSpellfireLevel18(class_builder.SubclassLevel18):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            sorcerer_spellfire_features.CrownOfSpellfire(),
            extends=sorcerer_features.InnateSorcery,
        )


class SorcererSpellfireCustomStarterClassArgs(SorcererCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=SorcererSubclass.SPELLFIRE.value,
            skills=skills,
        )


class SorcererSpellfireMulticlassBuilder(SorcererMulticlassBuilder):

    def __init__(
        self,
        sorcerer_level_features: class_builder.BaseClassLevelFeatures,
        sorcerer_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            sorcerer_level_features=sorcerer_level_features,
            sorcerer_level=sorcerer_level,
            subclass=SorcererSubclass.SPELLFIRE.value,
            replace_spells=replace_spells,
        )
