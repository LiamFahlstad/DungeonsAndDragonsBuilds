from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.ranger_base import (
    RangerMulticlassBuilder,
    RangerCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import RangerSubclass
from rules.abilities import Skill
from character_content.features.class_features.ranger import ranger_features
from character_content.features.subclass_features.ranger import (
    ranger_demon_hunter_features,
)
from character_content.features.subclass_features.ranger.ranger_demon_hunter_features import (
    DemonHunterSpecialization,
)
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellClass, SpellPick

# Demon Hunter Spells table, the specialization columns: (column, Ranger
# level) -> spell.
_SPECIALIZATION_SPELLS: dict[DemonHunterSpecialization, dict[int, SpellClass]] = {
    DemonHunterSpecialization.DEVOURER: {
        3: Spells.ConsumeSoul,
        5: Spells.MistyStep,
        9: Spells.SoulReap,
        13: Spells.CollapsingStar,
        17: Spells.SteelWindStrike,
    },
    DemonHunterSpecialization.HAVOC: {
        3: Spells.FelRush,
        5: Spells.EyeBeam,
        9: Spells.Blink,
        13: Spells.FireShield,
        17: Spells.ConjureVolley,
    },
    DemonHunterSpecialization.VENGEANCE: {
        3: Spells.InfernalStrike,
        5: Spells.FieryBrand,
        9: Spells.DemonSpikes,
        13: Spells.Banishment,
        17: Spells.SigilOfChains,
    },
}


def _add_specialization_spell(
    data: Grants, specialization: DemonHunterSpecialization, ranger_level: int
) -> None:
    data.add_spell(_SPECIALIZATION_SPELLS[specialization][ranger_level])


@attr.dataclass
class RangerDemonHunterLevel3(class_builder.SubclassLevel3):
    specialization: DemonHunterSpecialization

    def add_features(
        self,
        data: Grants,
    ) -> None:
        # The source's Level 1 (Spellcasting) and Level 2 (Deft Explorer,
        # Fighting Style) notes are folded into the subclass's level 3 grant.
        data.add_feature(
            ranger_demon_hunter_features.DemonHunterSpellcasting(),
            extends=ranger_features.Spellcasting,
        )
        data.add_feature(
            ranger_demon_hunter_features.DemonHunterLanguages(),
            extends=ranger_features.DeftExplorerLanguages,
        )
        data.add_feature(ranger_demon_hunter_features.VoidWarrior())
        data.add_feature(
            ranger_demon_hunter_features.DemonHunterSpells(
                specialization=self.specialization
            )
        )
        data.add_feature(ranger_demon_hunter_features.SoulFragments())
        data.add_feature(ranger_demon_hunter_features.SpectralSight())
        data.add_spell(Spells.ThrowGlaive)
        _add_specialization_spell(data, self.specialization, 3)


@attr.dataclass
class RangerDemonHunterLevel5(class_builder.SubclassLevel5):
    specialization: DemonHunterSpecialization

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.SigilOfFlame)
        _add_specialization_spell(data, self.specialization, 5)


@attr.dataclass
class RangerDemonHunterLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ranger_demon_hunter_features.Torment(), extends=ranger_features.FavoredEnemy
        )


@attr.dataclass
class RangerDemonHunterLevel9(class_builder.SubclassLevel9):
    specialization: DemonHunterSpecialization

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Metamorphosis)
        _add_specialization_spell(data, self.specialization, 9)


@attr.dataclass
class RangerDemonHunterLevel11(class_builder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ranger_demon_hunter_features.IllidariKnowledge(),
            extends=ranger_demon_hunter_features.SoulFragments,
        )


@attr.dataclass
class RangerDemonHunterLevel13(class_builder.SubclassLevel13):
    specialization: DemonHunterSpecialization

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ChaosNova)
        _add_specialization_spell(data, self.specialization, 13)


@attr.dataclass
class RangerDemonHunterLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ranger_demon_hunter_features.SoulShatter(),
            extends=ranger_demon_hunter_features.SoulFragments,
        )


@attr.dataclass
class RangerDemonHunterLevel17(class_builder.SubclassLevel17):
    specialization: DemonHunterSpecialization

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DestructiveWave)
        _add_specialization_spell(data, self.specialization, 17)


@attr.dataclass
class RangerDemonHunterLevel18(class_builder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        # Replaces Feral Senses, which the base Ranger level 18 still grants:
        # a subclass can't remove a base-class feature yet.
        data.add_feature(ranger_demon_hunter_features.ImprovedSpectralSight())


class RangerDemonHunterCustomStarterClassArgs(RangerCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=RangerSubclass.DEMON_HUNTER.value,
            skills=skills,
        )


class RangerDemonHunterMulticlassBuilder(RangerMulticlassBuilder):

    def __init__(
        self,
        ranger_level_features: class_builder.BaseClassLevelFeatures,
        ranger_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            ranger_level_features=ranger_level_features,
            ranger_level=ranger_level,
            subclass=RangerSubclass.DEMON_HUNTER.value,
            replace_spells=replace_spells,
        )
