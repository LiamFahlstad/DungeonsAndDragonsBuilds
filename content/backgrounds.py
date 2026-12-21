from rules.abilities import Ability, Skill
from engine.features.feature import Feature, FeatureTrigger
from engine.features.improvements import AbilityScoreBonus, SkillProficiencyChoice
from engine.ledger.ledger_writer import LedgerWriter
from rules.numbers import MAX_ABILITY_SCORE
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph


class FreeBackgroundAbilityBonus(Feature):
    """Also add either [+1, +1, +1] OR [+2, +1] to any abilities."""

    def __init__(self, bonuses: list[tuple[Ability, int]]):
        self._bonus = AbilityScoreBonus(
            bonuses,
            total=3,
            error_prefix="Free Background Ability Bonus",
            max_per_ability=2,
            max_score=MAX_ABILITY_SCORE,
        )
        super().__init__(
            name="Free Background Ability Bonus",
            origin="Background",
            trigger=FeatureTrigger.PASSIVE,
            usage_tags=["buff"],
        )

    def apply(self, ledger_writer: LedgerWriter):
        self._bonus.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Your background raises your ability scores by +3 in total: +1 to three abilities, or +2 to one and +1 to another."
            ),
            Facts(
                tuple(
                    (ability.value, f"+{bonus}")
                    for ability, bonus in self._bonus.bonuses
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        choices = ", ".join(
            f"{ability.value} +{bonus}" for ability, bonus in self._bonus.bonuses
        )
        return (
            "Your background grants an Ability Score bonus: either +1 to three different abilities "
            "or +2 to one ability and +1 to another, totaling +3.\n"
            f"Choices: {choices}"
        )


class FreeBackgroundSkillProficiency(Feature):
    """Also add proficiency in two skills of your choice."""

    def __init__(self, skills: list[Skill]):
        self._choice = SkillProficiencyChoice(
            skills,
            list(Skill),
            count=2,
            error_prefix="Free Background Skill Proficiency",
        )
        super().__init__(
            name="Free Background Skill Proficiency",
            origin="Background",
            trigger=FeatureTrigger.PASSIVE,
        )

    def apply(self, ledger_writer: LedgerWriter):
        self._choice.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Skill Proficiency", "Two skills of your choice"),
                    ("Chosen", ", ".join(skill.value for skill in self._choice.skills)),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        choices = ", ".join(skill.value for skill in self._choice.skills)
        return (
            "Your background grants proficiency in two skills of your choice.\n"
            f"Choices: {choices}"
        )
