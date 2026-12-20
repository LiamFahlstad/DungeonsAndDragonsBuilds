from typing import Annotated, Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.BardBase import (
    BardMulticlassBuilder,
    BardCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import BardSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Bard import BardLoreFeatures
from CharacterContent.Features.ClassFeatures.Bard import BardFeatures
from model.character_sources import SpellSource
from CharacterContent.Spells import Lists
from model.content.spell_list import SpellPick


@attr.dataclass
class BardLoreLevel3(ClassBuilder.SubclassLevel3):
    skill_proficiency_1: Skill
    skill_proficiency_2: Skill
    skill_proficiency_3: Skill

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            BardLoreFeatures.BonusProficiencies(
                self.skill_proficiency_1,
                self.skill_proficiency_2,
                self.skill_proficiency_3,
            )
        )
        data.add_feature(
            BardLoreFeatures.CuttingWords(), extends=BardFeatures.BardicInspiration
        )


# Magical Discoveries: "two spells of your choice ... from the Cleric, Druid, or
# Wizard spell list", each of a level you can cast (level 3 or lower at Bard 6).
MAGICAL_DISCOVERIES = (Lists.CLERIC | Lists.DRUID | Lists.WIZARD).up_to(3)


@attr.dataclass
class BardLoreLevel6(ClassBuilder.SubclassLevel6):
    spell_1: Annotated[SpellPick, MAGICAL_DISCOVERIES]
    spell_2: Annotated[SpellPick, MAGICAL_DISCOVERIES]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)
        data.add_feature(BardLoreFeatures.MagicalDiscoveries())


@attr.dataclass
class BardLoreLevel14(ClassBuilder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            BardLoreFeatures.PeerlessSkill(), extends=BardFeatures.BardicInspiration
        )


class BardLoreCustomStarterClassArgs(BardCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=BardSubclass.LORE.value,
            skills=skills,
        )


class BardLoreMulticlassBuilder(BardMulticlassBuilder):

    def __init__(
        self,
        bard_level_features: ClassBuilder.BaseClassLevelFeatures,
        bard_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            bard_level_features=bard_level_features,
            bard_level=bard_level,
            subclass=BardSubclass.LORE.value,
            replace_spells=replace_spells,
        )
