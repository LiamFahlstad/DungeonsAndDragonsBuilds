from rules.abilities import Skill
from combat_effects.combat_effect import CombatEffect
from engine.features.feature import (
    Feature,
    FeatureActivation,
    ActionType,
    FeatureTarget,
    FeatureTrigger,
)
from engine.features.improvements import SkillProficiencyChoice
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph
from typing import Annotated, Optional
import attr
from content.classes import class_builder
from content.classes.bard.bard import BardMulticlassBuilder, BardCustomStarterClassArgs
from engine.character.grants import Grants
from rules.classes import BardSubclass, CharacterClass
from content.classes.bard import bard_features
from engine.character.character_sources import SpellSource
from content.spells import lists
from engine.spells.spell_list import SpellPick


class BonusProficiencies(Feature):
    def __init__(self, skill_1: Skill, skill_2: Skill, skill_3: Skill):
        super().__init__(
            name="Bonus Proficiencies",
            origin="College of Lore Bard Level 3",
            trigger=FeatureTrigger.PASSIVE,
        )
        self._proficiency = SkillProficiencyChoice(
            [skill_1, skill_2, skill_3], list(Skill), count=3
        )

    def apply(self, ledger_writer: LedgerWriter):
        self._proficiency.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        *first, last = [skill.value for skill in self._proficiency.skills]
        return [Facts((("Skill proficiency", f"{', '.join(first)} and {last}"),))]

    def get_description(self, character: CharacterView) -> str:
        description = "You gain proficiency with three skills of your choice."
        return description


class CuttingWords(Feature):
    def __init__(self):
        super().__init__(
            name="Cutting Words",
            origin="College of Lore Bard Level 3",
            activation=FeatureActivation(
                action_type=ActionType.REACTION, range="60 Feet"
            ),
            usage_tags=["control"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Sap a creature's confidence with your wit."),
            Facts(
                (
                    ("Action", "Reaction"),
                    (
                        "Trigger",
                        "A creature you can see within 60 feet makes a damage roll or succeeds on an ability check or attack roll",
                    ),
                    ("Cost", "One use of Bardic Inspiration"),
                    ("Effect", "Roll the die and subtract it from the creature's roll"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You learn to use your wit to supernaturally distract, confuse, and otherwise sap the confidence and competence of others. When a creature that you can see within 60 feet of yourself makes a damage roll or succeeds on an ability check or attack roll, you can take a Reaction to expend one use of your Bardic Inspiration; roll your Bardic Inspiration die, and subtract the number rolled from the creature's roll, reducing the damage or potentially turning the success into a failure."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class MagicalDiscoveries(Feature):
    def __init__(self):
        super().__init__(
            name="Magical Discoveries", origin="College of Lore Bard Level 6"
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Spells",
                        "Two of your choice from the Cleric, Druid or Wizard spell lists, in any combination",
                    ),
                    (
                        "Level",
                        "Each must be a cantrip or a spell for which you have spell slots",
                    ),
                    ("Prepared", "You always have them prepared"),
                    (
                        "Replacing",
                        "Whenever you gain a Bard level, replace one with another that meets these requirements",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You learn two spells of your choice. These spells can come from the Cleric, Druid, or Wizard spell list or any combination thereof (see a class's section for its spell list). A spell you choose must be a cantrip or a spell for which you have spell slots, as shown in the Bard Features table.\n"
            "You always have the chosen spells prepared, and whenever you gain a Bard level, you can replace one of the spells with another spell that meets these requirements."
        )
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Only grants spells, which are in the picker as spells.
        return []


class PeerlessSkill(Feature):
    def __init__(self):
        super().__init__(
            name="Peerless Skill",
            origin="College of Lore Bard Level 14",
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Trigger", "You fail an ability check or attack roll"),
                    ("Cost", "One use of Bardic Inspiration"),
                    ("Effect", "Roll the Bardic Inspiration die and add it to the d20"),
                    ("Still fails", "The Bardic Inspiration isn't expended"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "When you make an ability check or attack roll and fail, you can expend one use of Bardic Inspiration; roll the Bardic Inspiration die, and add the number rolled to the d20, potentially turning a failure into a success. On a failure, the Bardic Inspiration isn't expended."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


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
            BonusProficiencies(
                self.skill_proficiency_1,
                self.skill_proficiency_2,
                self.skill_proficiency_3,
            )
        )
        data.add_feature(CuttingWords(), extends=bard_features.BardicInspiration)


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
        data.add_feature(MagicalDiscoveries())


@attr.dataclass
class BardLoreLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(PeerlessSkill(), extends=bard_features.BardicInspiration)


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


SUBCLASS = class_builder.SubclassEntry(
    subclass=BardSubclass.LORE,
    character_class=CharacterClass.BARD,
    args_class=BardLoreCustomStarterClassArgs,
    levels={
        3: BardLoreLevel3,
        6: BardLoreLevel6,
        14: BardLoreLevel14,
    },
)
