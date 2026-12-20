from typing import Annotated, Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.bard_base import (
    BardMulticlassBuilder,
    BardCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import BardSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.bard import bard_lore_features
from character_content.features.class_features.bard import bard_features
from engine.character.character_sources import SpellSource
from character_content.spells import lists
from engine.spells.spell_list import SpellPick


@attr.dataclass
class BardLoreLevel3(class_builder.SubclassLevel3):
    skill_proficiency_1: Skill
    skill_proficiency_2: Skill
    skill_proficiency_3: Skill

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            bard_lore_features.BonusProficiencies(
                self.skill_proficiency_1,
                self.skill_proficiency_2,
                self.skill_proficiency_3,
            )
        )
        data.add_feature(
            bard_lore_features.CuttingWords(), extends=bard_features.BardicInspiration
        )


# Magical Discoveries: "two spells of your choice ... from the Cleric, Druid, or
# Wizard spell list", each of a level you can cast (level 3 or lower at Bard 6).
MAGICAL_DISCOVERIES = (lists.CLERIC | lists.DRUID | lists.WIZARD).up_to(3)


@attr.dataclass
class BardLoreLevel6(class_builder.SubclassLevel6):
    spell_1: Annotated[SpellPick, MAGICAL_DISCOVERIES]
    spell_2: Annotated[SpellPick, MAGICAL_DISCOVERIES]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)
        data.add_feature(bard_lore_features.MagicalDiscoveries())


@attr.dataclass
class BardLoreLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            bard_lore_features.PeerlessSkill(), extends=bard_features.BardicInspiration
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
        bard_level_features: class_builder.BaseClassLevelFeatures,
        bard_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            bard_level_features=bard_level_features,
            bard_level=bard_level,
            subclass=BardSubclass.LORE.value,
            replace_spells=replace_spells,
        )
