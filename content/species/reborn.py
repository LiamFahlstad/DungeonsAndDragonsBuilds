from rules.damage import DamageType
from rules.abilities import Skill
from rules.numbers import MAX_PROFICIENCY_BONUS, PROFICIENCY_BONUS_GAINED_AT
from engine.features.feature import Feature, FeatureUses, RegainedOn, FeatureTrigger
from engine.features.improvements import DamageResistance, SkillProficiencyChoice
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts
from engine.character.grants import Grants
from rules.creatures import CreatureSize
from rules.sourcebooks import Sourcebook
from content.species.species_builder import SpeciesBuilder

SPEED = 30  # Given by your species


class EscapedDeath(Feature):
    def __init__(self):
        super().__init__(
            name="Escaped Death", origin="Reborn Trait", usage_tags=["buff"]
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Advantage", "On Death Saving Throws"),))]

    def get_description(self, character: CharacterView) -> str:
        return "You have Advantage on Death Saving Throws."


class Everlasting(Feature):
    def __init__(self):
        super().__init__(name="Everlasting", origin="Reborn Trait")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Exhaustion",
                        "None from dehydration, malnutrition or suffocation",
                    ),
                    (
                        "Sleep",
                        "You don't need to sleep, and magic can't put you to sleep",
                    ),
                    ("Long Rest", "4 hours, inactive and motionless but conscious"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You don’t gain Exhaustion levels from dehydration, malnutrition, or suffocation. You don’t need to sleep, and magic can’t put you to sleep. You can finish a Long Rest in 4 hours if you spend those hours in an inactive, motionless state, during which you retain consciousness."
        return description


class RebornKnowledge(Feature):
    def __init__(self):
        super().__init__(
            name="Reborn Knowledge",
            origin="Reborn Trait",
            usage_tags=["buff"],
            uses=FeatureUses(
                max_uses=MAX_PROFICIENCY_BONUS,
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: equal to your proficiency bonus.",
                gained_at=PROFICIENCY_BONUS_GAINED_AT,
            ),
        )

    def number_of_uses(self, character: CharacterView) -> int:
        return character.get_proficiency_bonus()

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Uses are in the panel below.
        return [
            Facts(
                (
                    ("Skill", "Proficiency in one skill of your choice"),
                    (
                        "Knowledge from a Past Life",
                        "When you fail an ability check, add 1d6 to the d20. Proficiency Bonus times per Long Rest.",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You gain proficiency in one skill of your choice.\n"
            "In addition, you can temporarily peer into the past to aid you in the present. When you fail an ability check, you can roll 1d6 and add the number rolled to the d20, potentially turning the failure into a success. You can do this a number of times equal to your Proficiency Bonus, and you regain all expended uses when you finish a Long Rest."
        )
        return description

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST


class RebornKnowledgeSkill(Feature):
    def __init__(self, skill: Skill):
        self.skill = skill
        super().__init__(
            name="Reborn Knowledge",
            origin="Reborn Trait",
            trigger=FeatureTrigger.PASSIVE,
        )
        self._choice = SkillProficiencyChoice(
            [skill], list(Skill), count=1, error_prefix="RebornKnowledgeSkill"
        )

    def apply(self, ledger_writer: LedgerWriter):
        self._choice.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Skill proficiency", self.skill.value),))]

    def get_description(self, character: CharacterView) -> str:
        return f"You gain proficiency in the {self.skill.value} skill."


STRANGE_ENDURANCE_OPTIONS = [DamageType.COLD, DamageType.NECROTIC, DamageType.POISON]


class StrangeEndurance(Feature):
    def __init__(self, damage_type: DamageType):
        if damage_type not in STRANGE_ENDURANCE_OPTIONS:
            raise ValueError(
                f"Strange Endurance must be Cold, Necrotic, or Poison, not {damage_type}."
            )
        self.damage_type = damage_type
        super().__init__(
            name="Strange Endurance", origin="Reborn Trait", usage_tags=["buff"]
        )
        self._resistance = DamageResistance(damage_type)

    def apply(self, ledger_writer: LedgerWriter):
        self._resistance.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Resistance", f"{self.damage_type.value} damage"),))]

    def get_description(self, character: CharacterView) -> str:
        return f"You have Resistance to {self.damage_type.value} damage."


class RebornSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
        size: CreatureSize,
        knowledge_skill: Skill,
        strange_endurance: DamageType,
    ):
        super().__init__(
            name="Reborn",
            source=Sourcebook.THE_HORRORS_WITHIN,
        )
        self.size = size
        self.knowledge_skill = knowledge_skill
        self.strange_endurance = strange_endurance

    def _grant(self, data: Grants) -> None:
        data.base_speed = SPEED  # Given by your species
        data.size = self.size  # Given by your species

        data.add_feature(EscapedDeath())
        data.add_feature(Everlasting())
        data.add_feature(RebornKnowledge())
        data.add_feature(RebornKnowledgeSkill(self.knowledge_skill))
        data.add_feature(StrangeEndurance(self.strange_endurance))
