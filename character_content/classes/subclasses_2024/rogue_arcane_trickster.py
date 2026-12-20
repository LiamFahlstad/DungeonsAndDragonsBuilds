from typing import Annotated, Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.rogue_base import (
    RogueMulticlassBuilder,
    RogueCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import RogueSubclass
from rules.abilities import Skill
from character_content.features.class_features import spell_slots
from character_content.features.class_features.rogue import rogue_features
from character_content.features.subclass_features.rogue import (
    rogue_arcane_trickster_features,
)
from engine.character.character_sources import SpellSource
from character_content.spells import lists
from engine.spells.spell_list import SpellPick
from character_content.spells import spell_classes as Spells

# 2024 rules dropped the 2014 Enchantment/Illusion school restriction: prepared
# spells can be any Wizard spell of a level for which the Arcane Trickster has
# spell slots (see SourceTexts/SubclassTexts2024/arcane_trickster.txt).


@attr.dataclass
class RogueArcaneTricksterLevel3(class_builder.SubclassLevel3):
    cantrip_2: Annotated[SpellPick, lists.WIZARD[0]]
    cantrip_3: Annotated[SpellPick, lists.WIZARD[0]]
    spell_1: Annotated[SpellPick, lists.WIZARD[1]]
    spell_2: Annotated[SpellPick, lists.WIZARD[1]]
    spell_3: Annotated[SpellPick, lists.WIZARD[1]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(rogue_arcane_trickster_features.Spellcasting())
        data.add_feature(rogue_arcane_trickster_features.MageHandLegerdemain())
        data.add_cantrip(Spells.MageHand)
        data.add_cantrip(self.cantrip_2, source=SpellSource.CHOSEN)
        data.add_cantrip(self.cantrip_3, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_3, source=SpellSource.CHOSEN)


@attr.dataclass
class RogueArcaneTricksterLevel4(class_builder.SubclassLevel4):
    spell: Annotated[SpellPick, lists.WIZARD[1]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RogueArcaneTricksterLevel7(class_builder.SubclassLevel7):
    spell: Annotated[SpellPick, lists.WIZARD.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RogueArcaneTricksterLevel8(class_builder.SubclassLevel8):
    spell: Annotated[SpellPick, lists.WIZARD.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RogueArcaneTricksterLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(rogue_arcane_trickster_features.MagicalAmbush())


@attr.dataclass
class RogueArcaneTricksterLevel10(class_builder.SubclassLevel10):
    cantrip: Annotated[SpellPick, lists.WIZARD[0]]
    spell: Annotated[SpellPick, lists.WIZARD.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_cantrip(self.cantrip, source=SpellSource.CHOSEN)
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RogueArcaneTricksterLevel11(class_builder.SubclassLevel11):
    spell: Annotated[SpellPick, lists.WIZARD.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RogueArcaneTricksterLevel13(class_builder.SubclassLevel13):
    spell: Annotated[SpellPick, lists.WIZARD.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            rogue_arcane_trickster_features.VersatileTrickster(),
            extends=rogue_features.SneakAttack,
        )
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RogueArcaneTricksterLevel14(class_builder.SubclassLevel14):
    spell: Annotated[SpellPick, lists.WIZARD.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RogueArcaneTricksterLevel16(class_builder.SubclassLevel16):
    spell: Annotated[SpellPick, lists.WIZARD.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RogueArcaneTricksterLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(rogue_arcane_trickster_features.SpellThief())


@attr.dataclass
class RogueArcaneTricksterLevel19(class_builder.SubclassLevel19):
    spell: Annotated[SpellPick, lists.WIZARD.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class RogueArcaneTricksterLevel20(class_builder.SubclassLevel20):
    spell: Annotated[SpellPick, lists.WIZARD.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


class RogueArcaneTricksterCustomStarterClassArgs(RogueCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=RogueSubclass.ARCANE_TRICKSTER.value,
            skills=skills,
            caster_type=spell_slots.CasterType.THIRD_CASTER,
        )


class RogueArcaneTricksterMulticlassBuilder(RogueMulticlassBuilder):

    def __init__(
        self,
        rogue_level_features: class_builder.BaseClassLevelFeatures,
        rogue_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            rogue_level_features=rogue_level_features,
            rogue_level=rogue_level,
            subclass=RogueSubclass.ARCANE_TRICKSTER.value,
            replace_spells=replace_spells,
            caster_type=spell_slots.CasterType.THIRD_CASTER,
        )
