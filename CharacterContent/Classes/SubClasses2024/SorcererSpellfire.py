from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.SorcererBase import (
    SorcererMulticlassBuilder,
    SorcererCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import SorcererSubclass, Skill
from CharacterContent.Features.ClassFeatures.Sorcerer import SorcererFeatures
from CharacterContent.Features.SubClassFeatures.Sorcerer import (
    SorcererSpellfireFeatures,
)
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class SorcererSpellfireLevel3(ClassBuilder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SorcererSpellfireFeatures.SpellfireBurst())
        data.add_feature(SorcererSpellfireFeatures.SpellfireSpells())
        data.add_spell(Spells.CureWounds)
        data.add_spell(Spells.GuidingBolt)
        data.add_spell(Spells.LesserRestoration)
        data.add_spell(Spells.ScorchingRay)


@attr.dataclass
class SorcererSpellfireLevel5(ClassBuilder.SubclassLevel5):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.AuraOfVitality)
        data.add_spell(Spells.DispelMagic)


@attr.dataclass
class SorcererSpellfireLevel6(ClassBuilder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Counterspell)
        data.add_feature(SorcererSpellfireFeatures.AbsorbSpells())


@attr.dataclass
class SorcererSpellfireLevel7(ClassBuilder.SubclassLevel7):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.FireShield)
        data.add_spell(Spells.WallOfFire)


@attr.dataclass
class SorcererSpellfireLevel9(ClassBuilder.SubclassLevel9):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.GreaterRestoration)
        data.add_spell(Spells.FlameStrike)


@attr.dataclass
class SorcererSpellfireLevel14(ClassBuilder.SubclassLevel14):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            SorcererSpellfireFeatures.HonedSpellfire(),
            extends=SorcererSpellfireFeatures.SpellfireBurst,
        )


@attr.dataclass
class SorcererSpellfireLevel18(ClassBuilder.SubclassLevel18):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            SorcererSpellfireFeatures.CrownOfSpellfire(),
            extends=SorcererFeatures.InnateSorcery,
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
        sorcerer_level_features: ClassBuilder.BaseClassLevelFeatures,
        sorcerer_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            sorcerer_level_features=sorcerer_level_features,
            sorcerer_level=sorcerer_level,
            subclass=SorcererSubclass.SPELLFIRE.value,
            replace_spells=replace_spells,
        )
