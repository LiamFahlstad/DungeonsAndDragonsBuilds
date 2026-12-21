from rules.conditions import Condition
from rules.creatures import CreatureSize, Sense
from rules.abilities import Skill
from combat_effects.modifiers import D20Mode, D20Test, Modifier, RollMode
from engine.features.feature import Feature, FeatureTrigger
from combat_effects.combat_effect import CombatEffect
from engine.features.improvements import SkillProficiencyChoice, GrantSense
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts
from engine.character.grants import Grants
from rules.abilities import Ability, Skill
from rules.creatures import CreatureSize
from rules.sourcebooks import Sourcebook
from content.species.species_builder import SpeciesBuilder
from content.spells import spell_classes as Spells

SPEED = 30  # Given by your species
SIZE = CreatureSize.MEDIUM  # Given by your species


class Darkvision(Feature):
    def __init__(self, distance: int):
        self.distance = distance
        super().__init__(
            name="Darkvision", origin="Khoravar Trait", trigger=FeatureTrigger.PASSIVE
        )
        self._sense = GrantSense(Sense.DARKVISION, self.distance)

    def apply(self, ledger_writer: LedgerWriter):
        self._sense.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Darkvision", f"{self.distance} feet"),))]

    def get_description(self, character: CharacterView) -> str:
        return f"You have Darkvision with a range of {self.distance} feet."


class FeyAncestry(Feature):
    def __init__(self):
        super().__init__(
            name="Fey Ancestry",
            origin="Khoravar Trait",
            trigger=FeatureTrigger.PASSIVE,
            usage_tags=["buff"],
        )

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
        return "You have Advantage on saving throws you make to avoid or end the Charmed condition."


class FeyGift(Feature):
    def __init__(self):
        super().__init__(name="Fey Gift", origin="Khoravar Trait")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Cantrip",
                        "You know Friends. After each Long Rest, you can swap it for another Cleric, Druid or Wizard cantrip.",
                    ),
                    (
                        "Ability",
                        "Intelligence, Wisdom or Charisma (chosen with the species)",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return (
            "You know the Friends cantrip. Whenever you finish a Long Rest, you can replace that cantrip with a different cantrip "
            "from the Cleric, Druid, or Wizard spell list. Intelligence, Wisdom, or Charisma is your spellcasting ability for the "
            "spell you cast with this trait (chosen when you select this species)."
        )

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # A cantrip, in the picker as a spell.
        return []


class SkillVersatility(Feature):
    def __init__(self, skill: Skill):
        self.skill = skill
        super().__init__(
            name="Skill Versatility",
            origin="Khoravar Trait",
            trigger=FeatureTrigger.PASSIVE,
        )
        self._choice = SkillProficiencyChoice(
            [skill], list(Skill), count=1, error_prefix="SkillVersatility"
        )

    def apply(self, ledger_writer: LedgerWriter):
        self._choice.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Skill proficiency", self.skill.value),))]

    def get_description(self, character: CharacterView) -> str:
        return f"You gain proficiency in the {self.skill.value} skill."


class LethargyResilience(Feature):
    untriggered = "The saves against Unconscious (Sleep's second one) are the player's own end-of-turn saves, rolled at the table."

    def __init__(self):
        super().__init__(
            name="Lethargy Resilience", origin="Khoravar Trait", usage_tags=["buff"]
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Trigger",
                        "You fail a save to avoid or end the Unconscious condition",
                    ),
                    ("Effect", "You succeed instead"),
                    ("Recharge", "After you finish 1d4 Long Rests"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "When you fail a saving throw to avoid or end the Unconscious condition, you can succeed instead. Once you use this trait, you can’t do so again until you finish 1d4 Long Rests."

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # It turns its owner's own failed save into a success.
        return []


class KhoravarSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
        size: CreatureSize,
        skill_versatility: Skill,
        spell_casting_ability: Ability,
    ):
        super().__init__(
            name="Khoravar",
            source=Sourcebook.HEROES_OF_EBERRON,
        )
        assert size in [
            CreatureSize.SMALL,
            CreatureSize.MEDIUM,
        ], "Khoravar can only be Small or Medium size."
        self.size = size
        self.skill_versatility = skill_versatility
        assert spell_casting_ability in [
            Ability.INTELLIGENCE,
            Ability.WISDOM,
            Ability.CHARISMA,
        ], "Fey Gift uses Intelligence, Wisdom, or Charisma."
        self.spell_casting_ability = spell_casting_ability

    def _grant(self, data: Grants) -> None:
        data.base_speed = SPEED  # Given by your species
        data.size = self.size  # Given by your species

        data.add_feature(Darkvision(60))
        data.add_feature(FeyAncestry())
        data.add_feature(FeyGift())
        data.add_cantrip(Spells.Friends, self.spell_casting_ability)
        data.add_feature(LethargyResilience())
        data.add_feature(SkillVersatility(self.skill_versatility))
