from rules.abilities import Skill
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
from combat_effects.gates import CreatureType
from engine.character.grants import Grants
from rules.creatures import CreatureSize
from rules.sourcebooks import Sourcebook
from content.species.species_builder import SpeciesBuilder

SPEED = 30  # Given by your species


class ChangelingInstincts(Feature):
    VALID_SKILLS = [
        Skill.DECEPTION,
        Skill.INSIGHT,
        Skill.INTIMIDATION,
        Skill.PERFORMANCE,
        Skill.PERSUASION,
    ]

    def __init__(self, skills: list[Skill]):
        super().__init__(
            name="Changeling Instincts",
            origin="Changeling Trait",
            trigger=FeatureTrigger.PASSIVE,
        )
        self._choice = SkillProficiencyChoice(
            skills, self.VALID_SKILLS, count=2, error_prefix="Changeling Instincts"
        )

    def apply(self, ledger_writer: LedgerWriter):
        self._choice.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        skill_names = " and ".join(skill.value for skill in self._choice.skills)
        return [Facts((("Skill proficiency", skill_names),))]

    def get_description(self, character: CharacterView) -> str:
        if len(self._choice.skills) == 2:
            skill_text = (
                f"{self._choice.skills[0].value} and {self._choice.skills[1].value}"
            )
        else:
            skill_text = self._choice.skills[0].value
        return f"You have proficiency in the {skill_text} skills."


class ShapeShifter(Feature):
    # "Changeling Traits: Creature Type: Fey" in species.txt (combat/fight/gates.py reads it; DI-163).
    creature_type = CreatureType.FEY

    def __init__(self):
        super().__init__(
            name="Shape-Shifter",
            origin="Changeling Trait",
            activation=FeatureActivation(
                action_type=ActionType.ACTION, duration="Until Reverted As an Action"
            ),
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Change your appearance and voice at will."),
            Facts(
                (
                    (
                        "Action",
                        "Action to shift; an action to revert to your true form",
                    ),
                    (
                        "Change",
                        "Coloration, hair length, sex, height and weight, and size between Medium and Small. You can look like another playable species; your game statistics don't change.",
                    ),
                    (
                        "Limits",
                        "You can't copy someone you've never seen, must keep your basic arrangement of limbs, and your clothing and equipment don't change",
                    ),
                    ("While shifted", "Advantage on Charisma checks"),
                    ("Duration", "Until you revert"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return (
            "As an action, you can shape-shift to change your appearance and your voice. "
            "You determine the specifics of the changes, including your coloration, hair length, and sex. "
            "You can also adjust your height and weight and can change your size between Medium and Small. "
            "You can make yourself appear as a member of another playable species, though none of your game statistics change. "
            "You can't duplicate the appearance of an individual you've never seen, and you must adopt a form that has the same basic arrangement of limbs that you have. "
            "This trait doesn't change your clothing and equipment.\n"
            "While shape-shifted with this trait, you have Advantage on Charisma checks.\n"
            "You stay in the new form until you take an action to revert to your true form."
        )

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class ChangelingSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
        size: CreatureSize,
        instinct_skills: list[Skill],
    ):
        super().__init__(
            name="Changeling",
            source=Sourcebook.HEROES_OF_EBERRON,
        )
        self.size = size
        self.instinct_skills = instinct_skills

    def _grant(self, data: Grants) -> None:
        data.base_speed = SPEED  # Given by your species
        data.size = self.size  # Given by your species

        data.add_feature(ChangelingInstincts(self.instinct_skills))
        data.add_feature(ShapeShifter())
