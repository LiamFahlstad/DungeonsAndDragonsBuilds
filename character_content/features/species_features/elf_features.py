from rules.conditions import Condition
from rules.creatures import CreatureSize, Sense
from rules.abilities import Skill
from combat_effects.modifiers import D20Mode, D20Test, Modifier, RollMode
from engine.features.feature import Feature
from engine.features.improvements import SkillProficiencyChoice, GrantSense
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts

SPEED = 30  # Given by your species
SIZE = CreatureSize.MEDIUM  # Given by your species


class Darkvision(Feature):
    def __init__(self, distance: int):
        self.distance = distance
        super().__init__(name="Darkvision", origin="Elf Trait", passive=True)
        self._sense = GrantSense(Sense.DARKVISION, self.distance)

    def apply(self, ledger_writer: LedgerWriter):
        self._sense.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Darkvision", f"{self.distance} feet"),))]

    def get_description(self, character: CharacterView) -> str:
        return f"You have Darkvision with a range of {self.distance} feet."


class FeyAncestry(Feature):
    def __init__(self):
        super().__init__(name="Fey Ancestry", origin="Elf Trait", usage_tags=["buff"])

    def combat_modifiers(self, character: CharacterView | None) -> tuple[Modifier, ...]:
        # "Advantage on saving throws you make to avoid or end the Charmed
        # condition."
        return (
            D20Mode(
                (D20Test.SAVING_THROW,),
                RollMode.ADVANTAGE,
                against_conditions=(Condition.CHARMED,),
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Advantage",
                        "On saving throws to avoid or end the Charmed condition",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        text = "You have Advantage on saving throws you make to avoid or end the Charmed condition."
        return text


class KeenSenses(Feature):
    def __init__(self, skill: Skill):
        super().__init__(name="Keen Senses", origin="Elf Trait", passive=True)
        self._choice = SkillProficiencyChoice(
            [skill],
            [Skill.SURVIVAL, Skill.PERCEPTION, Skill.INSIGHT],
            count=1,
            error_prefix="KeenSenses",
        )

    def apply(self, ledger_writer: LedgerWriter):
        self._choice.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Skill proficiency", self._choice.skills[0].value),))]

    def get_description(self, character: CharacterView) -> str:
        return f"You have proficiency in the {self._choice.skills[0].value} skill."


class Trance(Feature):
    def __init__(self):
        super().__init__(name="Trance", origin="Elf Trait")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Sleep",
                        "You don't need to sleep, and magic can't put you to sleep",
                    ),
                    (
                        "Long Rest",
                        "Finish one in 4 hours of trancelike meditation, during which you stay conscious",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        text = "You don't need to sleep, and magic can't put you to sleep. You can finish a Long Rest in 4 hours if you spend those hours in a trancelike meditation, during which you retain consciousness."
        return text
