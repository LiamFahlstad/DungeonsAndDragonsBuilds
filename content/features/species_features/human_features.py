from rules.creatures import CreatureSize
from rules.abilities import Skill
from engine.features.feature import Feature
from combat_effects.combat_effect import CombatEffect
from engine.features.improvements import SkillProficiencyChoice
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts

SPEED = 30  # Given by your species
SIZE = CreatureSize.MEDIUM  # Given by your species


class Resourceful(Feature):
    def __init__(self):
        super().__init__(name="Resourceful", origin="Human Trait")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Long Rest", "Gain Heroic Inspiration"),))]

    def get_description(self, character: CharacterView) -> str:
        return "You gain Heroic Inspiration whenever you finish a Long Rest.\n"

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Heroic Inspiration after a Long Rest: nothing to apply.
        return []


class Skillful(Feature):
    def __init__(self, skill: Skill):
        self.skill = skill
        super().__init__(name="Skillful", origin="Human Trait", passive=True)
        self._choice = SkillProficiencyChoice(
            [skill], list(Skill), count=1, error_prefix="Skillful"
        )

    def apply(self, ledger_writer: LedgerWriter):
        self._choice.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Skill proficiency", self.skill.value),))]

    def get_description(self, character: CharacterView) -> str:
        return f"You gain proficiency in the {self.skill.value} skill."


class Versatile(Feature):
    def __init__(self):
        super().__init__(name="Versatile", origin="Human Trait", passive=True)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Feat", "An Origin feat of your choice (see 'Feats')"),
                    ("Recommended", "Skilled"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "You gain an Origin feat of your choice (see 'Feats'). Skilled is recommended.\n"
