from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.RangerBase import (
    RangerMulticlassBuilder,
    RangerCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import RangerSubclass, Skill
from CharacterContent.Features.ClassFeatures.Ranger import RangerFeatures
from CharacterContent.Features.SubClassFeatures.Ranger import RangerDemonHunterFeatures
from CharacterContent.Features.SubClassFeatures.Ranger.RangerDemonHunterFeatures import (
    DemonHunterSpecialization,
)
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellClass, SpellPick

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
class RangerDemonHunterLevel3(ClassBuilder.SubclassLevel3):
    specialization: DemonHunterSpecialization

    def add_features(
        self,
        data: Grants,
    ) -> None:
        # The source's Level 1 (Spellcasting) and Level 2 (Deft Explorer,
        # Fighting Style) notes are folded into the subclass's level 3 grant.
        data.add_feature(
            RangerDemonHunterFeatures.DemonHunterSpellcasting(),
            extends=RangerFeatures.Spellcasting,
        )
        data.add_feature(
            RangerDemonHunterFeatures.DemonHunterLanguages(),
            extends=RangerFeatures.DeftExplorerLanguages,
        )
        data.add_feature(RangerDemonHunterFeatures.VoidWarrior())
        data.add_feature(
            RangerDemonHunterFeatures.DemonHunterSpells(
                specialization=self.specialization
            )
        )
        data.add_feature(RangerDemonHunterFeatures.SoulFragments())
        data.add_feature(RangerDemonHunterFeatures.SpectralSight())
        data.add_spell(Spells.ThrowGlaive)
        _add_specialization_spell(data, self.specialization, 3)


@attr.dataclass
class RangerDemonHunterLevel5(ClassBuilder.SubclassLevel5):
    specialization: DemonHunterSpecialization

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.SigilOfFlame)
        _add_specialization_spell(data, self.specialization, 5)


@attr.dataclass
class RangerDemonHunterLevel7(ClassBuilder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            RangerDemonHunterFeatures.Torment(), extends=RangerFeatures.FavoredEnemy
        )


@attr.dataclass
class RangerDemonHunterLevel9(ClassBuilder.SubclassLevel9):
    specialization: DemonHunterSpecialization

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Metamorphosis)
        _add_specialization_spell(data, self.specialization, 9)


@attr.dataclass
class RangerDemonHunterLevel11(ClassBuilder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            RangerDemonHunterFeatures.IllidariKnowledge(),
            extends=RangerDemonHunterFeatures.SoulFragments,
        )


@attr.dataclass
class RangerDemonHunterLevel13(ClassBuilder.SubclassLevel13):
    specialization: DemonHunterSpecialization

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ChaosNova)
        _add_specialization_spell(data, self.specialization, 13)


@attr.dataclass
class RangerDemonHunterLevel15(ClassBuilder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            RangerDemonHunterFeatures.SoulShatter(),
            extends=RangerDemonHunterFeatures.SoulFragments,
        )


@attr.dataclass
class RangerDemonHunterLevel17(ClassBuilder.SubclassLevel17):
    specialization: DemonHunterSpecialization

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DestructiveWave)
        _add_specialization_spell(data, self.specialization, 17)


@attr.dataclass
class RangerDemonHunterLevel18(ClassBuilder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        # Replaces Feral Senses, which the base Ranger level 18 still grants:
        # a subclass can't remove a base-class feature yet.
        data.add_feature(RangerDemonHunterFeatures.ImprovedSpectralSight())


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
        ranger_level_features: ClassBuilder.BaseClassLevelFeatures,
        ranger_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            ranger_level_features=ranger_level_features,
            ranger_level=ranger_level,
            subclass=RangerSubclass.DEMON_HUNTER.value,
            replace_spells=replace_spells,
        )
