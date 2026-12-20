from rules.creatures import Sense
from rules.abilities import Skill, Ability
from engine.features.feature import (
    Feature,
    FeatureUses,
    FeatureActivation,
    ActionType,
    RegainedOn,
    FeatureTarget,
)
from engine.features.improvements import SkillProficiencyChoice, GrantSense
from engine.ledger.ledger_writer import LedgerWriter
from rules.numbers import PROFICIENCY_BONUS_GAINED_AT, MAX_PROFICIENCY_BONUS, save_dc
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph, dc_formula
from engine.character.grants import Grants
from rules.creatures import CreatureSize
from rules.abilities import Skill
from rules.sourcebooks import Sourcebook
from content.species.species_builder import SpeciesBuilder


SPEED = 30  # Given by your species


class Darkvision(Feature):
    def __init__(self):
        super().__init__(name="Darkvision", origin="Lupin Trait")
        self._sense = GrantSense(Sense.DARKVISION, 60)

    def apply(self, ledger_writer: LedgerWriter):
        self._sense.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Darkvision", "60 feet"),))]

    def get_description(self, character: CharacterView) -> str:
        return "You have Darkvision with a range of 60 feet."


class FeralPounce(Feature):
    def __init__(self):
        super().__init__(
            name="Feral Pounce", origin="Lupin Trait", usage_tags=["damage", "control"]
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Claws",
                        "Your Unarmed Strikes deal Slashing damage instead of Bludgeoning",
                    ),
                    (
                        "Pounce",
                        "Once per turn, when an Unarmed Strike hits as part of the Attack action on your turn, use both its Damage and Shove options",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return (
            "Your Unarmed Strikes deal Slashing damage instead of Bludgeoning damage. "
            "In addition, when you hit a creature with an Unarmed Strike as part of the Attack action on your turn, "
            "you can use both the Damage and the Shove options. You can use this benefit only once per turn."
        )

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class Howl(Feature):
    def __init__(self):
        super().__init__(
            name="Howl",
            origin="Lupin Trait",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION,
                duration="Until Start of Next Turn",
                range="15 Feet",
                range_shape="Radius",
            ),
            usage_tags=["control"],
            uses=FeatureUses(
                max_uses=MAX_PROFICIENCY_BONUS,
                current_formula="Current amount: equal to your proficiency bonus.",
                gained_at=PROFICIENCY_BONUS_GAINED_AT,
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The uses panel doesn't name the recharge, so it's spelled out here.
        return [
            Paragraph("Let out an unearthly howl."),
            Facts(
                (
                    ("Action", "Bonus Action"),
                    ("Area", "Each creature of your choice within 15 feet of you"),
                    ("Save", f"Wisdom, DC {dc_formula(Ability.CONSTITUTION)}"),
                    (
                        "Failed",
                        "Disadvantage on attack rolls and saving throws until the start of your next turn",
                    ),
                    ("Uses", "Proficiency Bonus per Long Rest"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "As a Bonus Action, you let out an unearthly howl. "
            "Each creature of your choice within 15 feet of you must succeed on a Wisdom saving throw "
            "(DC 8 plus your Constitution modifier and Proficiency Bonus) or have Disadvantage on attack rolls "
            "and saving throws until the start of your next turn.\n"
            "You can use this trait a number of times equal to your Proficiency Bonus, and you regain all expended uses when you finish a Long Rest."
        )
        return description

    def calculate_dc(self, character: CharacterView) -> int:
        constitution_modifier = character.get_constitution_modifier()
        proficiency_bonus = character.get_proficiency_bonus()
        return save_dc(constitution_modifier, proficiency_bonus)

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.AREA

    def number_of_uses(self, character: CharacterView) -> int:
        return character.get_proficiency_bonus()


class WerewolfInstincts(Feature):
    VALID_SKILLS = [Skill.PERCEPTION, Skill.STEALTH, Skill.SURVIVAL]

    def __init__(self, skill: Skill):
        self.skill = skill
        super().__init__(name="Werewolf Instincts", origin="Lupin Trait")
        self._choice = SkillProficiencyChoice(
            [skill], self.VALID_SKILLS, count=1, error_prefix="Werewolf Instincts"
        )

    def apply(self, ledger_writer: LedgerWriter):
        self._choice.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Skill proficiency", self.skill.value),))]

    def get_description(self, character: CharacterView) -> str:
        return f"You gain proficiency in the {self.skill.value} skill."


class LupinSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
        size: CreatureSize,
        werewolf_instincts_skill: Skill,
    ):
        super().__init__(
            name="Lupin",
            source=Sourcebook.THE_HORRORS_WITHIN,
        )
        self.size = size
        self.werewolf_instincts_skill = werewolf_instincts_skill

    def _grant(self, data: Grants) -> None:
        data.base_speed = SPEED  # Given by your species
        data.size = self.size  # Given by your species

        data.add_feature(Darkvision())
        data.add_feature(FeralPounce())
        data.add_feature(Howl())
        data.add_feature(
            WerewolfInstincts(self.werewolf_instincts_skill)
        )
